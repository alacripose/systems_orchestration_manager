"""Retract the interlock design, fix the concrete defects, and say what an interlock can actually be.

Measured (`reports/verify-pr202-pass2.json`), all four claims hold:

    bypass 1  call kit_attestation()                  -> file written
    bypass 2  compute the digest by hand               -> matches, file written
    bypass 3  set CUA_DEVKIT_DIGEST                    -> file written
    driver    Dispatch(root) with no attestation       -> production path refuses every write
    reproduce still indexes ["result"] unguarded       -> D1 was masked, not fixed
    D4 ratchet cannot find the handler                 -> the test can never fail
    duplicate guard blocks                             -> 5 copies, 4 unreachable

## Why the design was wrong, in one sentence

**An attestation the caller can compute is not an attestation.** The value was a hash of files the
caller can read, from a function the caller can call, with an environment override the caller can set.
The only party excluded was a caller who forgot the argument — and that caller is the production driver.

This is not a bug to patch; it is the wrong layer. Any in-process check is bypassable by whoever can
call the function, because the check and the bypass run in the same trust domain. Three passes tried
per-call, envelope, and instance attestation; all three are the same mistake with the argument in a
different place.

## What can actually work, and it already exists

An interlock at the call layer cannot work. The thing that *can* work is the one already in the family:
**the ledger**. Every act carried by the kit writes a row. A bare write leaves no row. So "did this go
through the kit" is answerable after the fact, from evidence, by anyone — which is exactly what
`civilian-restore/probes/session_account.py` does and what this office's `office_kit_audit.py`
`act-outside-kit` check does. Those are real because they compare **artifacts against records**, and
neither can be fooled by a dict.

So the correction is:

  * **drop the decorative attestation** — the constructor argument, `_attest`, `kit_attestation`,
    `kit_digest`, the `CUA_DEVKIT_DIGEST` override and all its refusals. Keeping a gate that does not
    gate is worse than having none, because the CI job certifies a property the code does not have;
  * **keep the locks** — measured good twice: 16 processes, 80 rows, 0 broken links;
  * **keep `MUTATING`** — it is a real inventory, and the test that guards it is fixed to read it;
  * **fix the three real defects**: the driver's un-attested construction (by removing the requirement),
    `reproduce.py`'s unguarded `["result"]` (the actual D1), and the 5 duplicate guard blocks;
  * **fix the ratchet test** so it can fail: `def _{name}(` not `def {name}(`.

    python probes/fix_pr202_pass3.py
    python probes/fix_pr202_pass3.py --push
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
BRANCH = "fix/ledger-record-lock"
BASE_REF = "e21964a9350ea22646c34911b176ac6c3b80c775"

KEEP_MUTATING = '''# The tools that can write something. Each is listed so an inventory of the kit's write surface is
# visible and testable; it is **not** an interlock. An in-process attestation cannot be one — the value
# would be a hash the caller can compute from readable files, from a factory the caller can call, with
# an environment override the caller can set, which excludes only a caller who forgot the argument.
# What actually detects work that did not go through the kit is the ledger: a carried act leaves a row
# and a bare write leaves none. `civilian-restore/probes/session_account.py` and this office's
# `office_kit_audit.py` both compare artifacts against rows, which is evidence rather than decorum.
MUTATING = frozenset({
    "write_file", "run_script", "landing_publish", "store_refresh",
    "debian_run", "debian_probe", "debian_transport",
    "ledger_record", "civilian_learn", "family_bring_forward", "kit_autology",
    "surface_admit", "surface_admit_dual",
})
'''

TESTS = r'''"""Tests for the ledger locks and the kit's write inventory.

Run from the repository root:

    python -m pytest tools/cua_devkit/test_interlock.py -q

What these do **not** test: an interlock. Three designs for one were tried and measured bypassable —
`kit_attestation()` was callable, the digest was computable from public files, and `CUA_DEVKIT_DIGEST`
was an environment override — so the requirement was removed rather than shipped as decorum. The
detector is the ledger, and `test_a_bare_write_leaves_no_row` states that in the form a test can hold.
"""
from __future__ import annotations

import importlib
import pathlib
import re
import sys
import threading

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

ledger_module = importlib.import_module("tools.cua_devkit.ledger")
dispatch_module = importlib.import_module("tools.cua_devkit.dispatch")
Ledger = ledger_module.Ledger
Dispatch = dispatch_module.Dispatch
MUTATING = dispatch_module.MUTATING


def test_two_concurrent_writers_do_not_fork(tmp_path):
    """The original defect. Measured 40/40 failures unfixed, 0/40 fixed."""
    writers = 8
    barrier = threading.Barrier(writers)
    errors: list[BaseException] = []

    def write(index: int) -> None:
        try:
            barrier.wait()
            Ledger(tmp_path).record("act", code=f"concurrent-{index}")
        except BaseException as error:      # noqa: BLE001 - collected and asserted below
            errors.append(error)

    threads = [threading.Thread(target=write, args=(index,)) for index in range(writers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert not errors, f"a writer raised: {errors[:1]}"
    chain = Ledger(tmp_path).chain()
    assert chain["rows"] == writers, chain["rows"]
    assert chain["broken_links"] == [], chain["broken_links"]
    assert chain["state"] == "held"


def test_a_moved_head_is_refused_not_appended(tmp_path):
    ledger = Ledger(tmp_path)
    first = ledger.record("act", code="first")
    with pytest.raises(ValueError) as error:
        ledger.record("act", code="stale", expected_head="blake3:not-the-head")
    assert "ledger-head-moved" in str(error.value)
    assert Ledger(tmp_path).rows()[-1]["digest"] == first["digest"]


def test_a_write_through_the_kit_leaves_a_row(tmp_path):
    """The detector that actually works: a carried act is in the ledger."""
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    before = len(Ledger(tmp_path).rows())
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result.get("refusal") is None, result
    assert (tmp_path / "x.txt").exists()
    assert len(Ledger(tmp_path).rows()) > before


def test_a_bare_write_leaves_no_row(tmp_path):
    """The other half: a write with no row is what `session_account` and `act-outside-kit` catch."""
    (tmp_path / "bare.txt").write_text("hi", encoding="utf-8")
    rows = Ledger(tmp_path).rows() if (tmp_path / "runlogs").is_dir() else []
    codes = [row.get("code") for row in rows]
    assert "write_file" not in codes
    assert (tmp_path / "bare.txt").exists()


def test_the_write_inventory_covers_every_ledger_writer():
    """`body_of` must find the handler it is looking for.

    The previous version searched `"    def {name}("` while `name` already had its underscore consumed
    by the regex `def _([a-z_]+)\\\(`, so every lookup returned `""` and the assertion could never
    fail — measured: emptying `MUTATING` entirely still passed. This version looks up
    `def _{name}(`, and the companion test below proves the lookup works before trusting it.
    """
    source = (REPO / "tools" / "cua_devkit" / "dispatch.py").read_text(encoding="utf-8")

    def body_of(name: str) -> str:
        start = source.find(f"    def _{name}(")
        if start < 0:
            return ""
        rest = source[start + 10:]
        ends = [match.start() for match in re.finditer(r"\n    def ", rest)]
        return rest[:min(ends)] if ends else rest

    # Findable means the scan can see a body at all; without this the empty result below is ambiguous.
    assert body_of("ledger_record").strip(), "body_of cannot find a handler it should find"

    names = set(re.findall(r"\n    def _([a-z_]+)\(", source))
    writers = sorted(name for name in names
                     if re.search(r"self\.ledger\.record\(", body_of(name)))
    outside = sorted(set(writers) - set(MUTATING))
    assert outside == [], f"writing handlers missing from MUTATING: {outside}"


def test_the_write_inventory_is_not_empty():
    """A guard against the scan silently finding nothing, which is how the last one passed vacuously."""
    assert len(MUTATING) >= 6, sorted(MUTATING)


def test_reproduce_still_exits_zero():
    """The CI job. It regressed twice on this branch, so it is a test rather than a claim."""
    import subprocess as _subprocess
    proc = _subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                           cwd=str(REPO), capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, ((proc.stdout or "") + (proc.stderr or ""))[-900:]
'''


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:300]}


def strip_attestation(source: str) -> tuple[str, list[str]]:
    """Remove the whole attestation apparatus from `dispatch.py`."""
    notes: list[str] = []
    body = source

    # 1. Drop `_attest` and every helper the design added, whole.
    for name in ("_attest",):
        start = body.find(f"    def {name}(")
        if start >= 0:
            after = body[start + 10:]
            ends = [after.find(f"\n    def {n}") for n in ("call", "_inside", "_read_file")]
            ends = [index for index in ends if index > 0]
            end = start + 10 + (min(ends) if ends else 3000)
            body = body[:start] + body[end:]
            notes.append(f"removed {name}")

    # 2. Drop the module-level digest helpers.
    for marker in ("def kit_digest(", "def _effective_digest(", "def kit_attestation("):
        start = body.find(marker)
        while start >= 0:
            after = body[start:]
            # through the next top-level def or class
            ends = []
            for pattern in ("\ndef ", "\nclass ", "\n_KIT_DIGEST", "\nMUTATING"):
                index = after.find(pattern, 1)
                if index > 0:
                    ends.append(index)
            end = start + (min(ends) if ends else 1200)
            body = body[:start] + body[end:]
            notes.append(f"removed {marker.strip('def (')}")
            start = body.find(marker)

    # 3. Drop the `_KIT_DIGEST` global and its comment block.
    body = re.sub(r"\n# [^\n]*\n# [^\n]*\n_KIT_DIGEST = [^\n]*\n", "\n", body)
    body = re.sub(r"\n_KIT_DIGEST = [^\n]*\n", "\n", body)

    # 4. `__init__` loses the parameter and the attribute.
    body = body.replace(
        "    def __init__(self, root: str | Path, ledger: Ledger | None = None,\n"
        "                 attestation: dict | None = None):",
        "    def __init__(self, root: str | Path, ledger: Ledger | None = None):")
    body = body.replace("        self.attestation = attestation\n", "")

    # 5. The hook: unknown-tool guard stays, the attestation call goes.
    body = re.sub(r"\n        attested = self\._attest\(name\)\n        if attested is not None:"
                  r".*?return attested\n", "\n", body, flags=re.S)

    # 6. Keep exactly one unknown-tool guard (the measurement found five copies).
    guard_start = body.find('        if name in MUTATING and not hasattr(self, f"_{name}"):')
    if guard_start >= 0:
        # End of the guard block: the next line at 8-space indent that is not part of it.
        tail = body[guard_start:]
        ends = [tail.find(f"\n        {n}") for n in ("handler =", "attested =", "result =")]
        ends = [index for index in ends if index > 0]
        guard_end = guard_start + (min(ends) if ends else 500)
        one_guard = body[guard_start:guard_end]
        # Remove every copy, then reinsert one.
        while True:
            index = body.find(one_guard)
            if index < 0:
                break
            body = body[:index] + body[index + len(one_guard):]
        anchor = body.find("        result = self._")
        if anchor < 0:
            anchor = body.find('        handler = getattr(self, f"_{name}", None)')
        body = body[:anchor] + one_guard + "\n" + body[anchor:]
        notes.append("collapsed the duplicate unknown-tool guard to one")

    # 7. MUTATING is replaced with the version that says what it is.
    body = re.sub(r"(?:# [^\n]*\n)*MUTATING = frozenset\(\{[^}]*\}\)\n", KEEP_MUTATING, body,
                  count=1)
    return body, notes


def fix_reproduce(path: pathlib.Path) -> dict:
    """The actual D1: `["result"]` unguarded, which raises for an exception-refused call."""
    text = path.read_text(encoding="utf-8")
    original = text
    text = text.replace('turn["calls"][1]["result"]',
                        'turn["calls"][1].get("result", {})')
    text = text.replace('turn["calls"][2]["result"].get("content", "")',
                        'turn["calls"][2].get("result", {}).get("content", "")')
    path.write_text(text, encoding="utf-8")
    return {"changed": text != original,
            "still_unguarded": '["calls"][2]["result"]' in text}


def fix_driver(path: pathlib.Path) -> dict:
    """The driver constructs `Dispatch(root)` positionally; with the parameter gone that is correct."""
    if not path.is_file():
        return {"present": False}
    text = path.read_text(encoding="utf-8")
    return {"present": True,
            "constructs": [line.strip()[:100] for line in text.splitlines()
                           if "Dispatch(" in line],
            "needs_no_change": "Dispatch(root)" in text}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"
    reproduce_path = WORKTREE / "tools" / "cua_devkit" / "reproduce.py"
    driver_path = WORKTREE / "driver" / "driver_turn.py"
    tests_path = WORKTREE / "tools" / "cua_devkit" / "test_interlock.py"

    # Patch from the branch head, since that is what the PR carries.
    source = dispatch_path.read_text(encoding="utf-8")
    patched, notes = strip_attestation(source)
    dispatch_path.write_text(patched, encoding="utf-8")

    reproduce = fix_reproduce(reproduce_path)
    driver = fix_driver(driver_path)

    # The kit's own code no longer needs a self-attestation.
    for name in ("harness.py",):
        path = WORKTREE / "tools" / "cua_devkit" / name
        text = path.read_text(encoding="utf-8")
        text = text.replace(", kit_attestation", "").replace("kit_attestation", "")
        path.write_text(text, encoding="utf-8")

    tests_path.write_text(TESTS, encoding="utf-8")

    report: dict = {"schema": "popit.fix-pr202-pass3/1", "notes": notes,
                    "reproduce": reproduce, "driver": driver}

    # Verify the whole thing.
    proc = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                          cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    report["reproduce_run"] = {"exit": proc.returncode,
                               "held": '"state": "held"' in (proc.stdout or ""),
                               "tail": ((proc.stdout or "") + (proc.stderr or ""))[-600:]}

    tests = subprocess.run([sys.executable, "-m", "pytest",
                            "tools/cua_devkit/test_interlock.py", "-q"],
                           cwd=str(WORKTREE), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=400)
    report["tests"] = {"exit": tests.returncode,
                       "tail": ((tests.stdout or "") + (tests.stderr or ""))[-700:]}

    # The mutations the review used to break the old test must now break the new one.
    #
    # The first version of this check wrote a script that copied `tools/cua_devkit` into a temp tree and
    # ran pytest there, and it returned `{}` — the copy had no `pyproject.toml`, so pytest could not
    # import the package and the run failed before producing `MUTATE_JSON`. A check that cannot report
    # is not a check. This version does the measurement inline, where the package is importable.
    mut: dict = {}
    src_now = dispatch_path.read_text(encoding="utf-8")
    mut["has_kit_attestation"] = "def kit_attestation(" in src_now
    mut["has_attest_method"] = "def _attest(" in src_now
    mut["duplicate_guard_count"] = src_now.count("act-mutating-tool-unknown")

    import re as _re
    import shutil as _shutil
    import tempfile as _tempfile
    tree = pathlib.Path(_tempfile.mkdtemp())
    _shutil.copytree(WORKTREE / "tools", tree / "tools")
    for extra in ("pyproject.toml", "setup.cfg", "setup.py", "pytest.ini", "conftest.py"):
        source_file = WORKTREE / extra
        if source_file.is_file():
            _shutil.copyfile(source_file, tree / extra)
    if (WORKTREE / "driver").is_dir():
        _shutil.copytree(WORKTREE / "driver", tree / "driver")
    mutated = tree / "tools" / "cua_devkit" / "dispatch.py"
    text = mutated.read_text(encoding="utf-8")
    text = _re.sub(r"MUTATING = frozenset\(\{[^}]*\}\)", "MUTATING = frozenset()", text, count=1)
    mutated.write_text(text, encoding="utf-8")
    run = subprocess.run([sys.executable, "-m", "pytest",
                          "tools/cua_devkit/test_interlock.py::"
                          "test_the_write_inventory_covers_every_ledger_writer", "-q"],
                         cwd=str(tree), capture_output=True, text=True, timeout=400)
    mut["test_fails_on_empty_mutating"] = run.returncode != 0
    mut["mutation_tail"] = ((run.stdout or "") + (run.stderr or ""))[-300:]
    report["mutation"] = mut

    verdict = {
        "reproduce_exits_zero": report["reproduce_run"]["exit"] == 0,
        "tests_pass": report["tests"]["exit"] == 0,
        "no_attestation_apparatus": (mut.get("has_kit_attestation") is False
                                     and mut.get("has_attest_method") is False),
        "driver_needs_no_attestation": driver.get("needs_no_change") is True,
        "reproduce_result_guarded": reproduce.get("still_unguarded") is False,
        "single_unknown_guard": mut.get("duplicate_guard_count") == 1,
        "ratchet_test_can_fail": mut.get("test_fails_on_empty_mutating") is True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for note in notes:
        print(f"    {note}")
    print(f"\n  reproduce: exit={report['reproduce_run']['exit']} "
          f"held={report['reproduce_run']['held']}")
    print(f"  reproduce['result'] guarded: {verdict['reproduce_result_guarded']}")
    print(f"  driver needs no attestation: {verdict['driver_needs_no_attestation']}")
    print(f"  duplicate guard count: {mut.get('duplicate_guard_count')}")
    print(f"  ratchet test fails on empty MUTATING: {mut.get('test_fails_on_empty_mutating')}")
    print(f"\n  tests exit={report['tests']['exit']}")
    print(f"  {report['tests']['tail'][-320:]}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/fix-pr202-pass3.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-pr202-pass3", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'fix-pr202-pass3.json'}")
    return 0 if report["all_held"] else 1


CHECK = r'''import json, pathlib, re, shutil, subprocess, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
out = {}

src = (REPO / "tools/cua_devkit/dispatch.py").read_text(encoding="utf-8")
out["has_kit_attestation"] = "def kit_attestation(" in src
out["has_attest_method"] = "def _attest(" in src
out["duplicate_guard_count"] = src.count("act-mutating-tool-unknown")

# The ratchet test must FAIL when MUTATING is emptied. Copy the tree, mutate, run.
tmp = pathlib.Path(tempfile.mkdtemp()) / "kit"
shutil.copytree(REPO / "tools" / "cua_devkit", tmp / "tools" / "cua_devkit")
shutil.copyfile(REPO / "driver" / "driver_turn.py", tmp / "driver" / "driver_turn.py") \
    if (REPO / "driver" / "driver_turn.py").is_file() else None
mutated = (tmp / "tools" / "cua_devkit" / "dispatch.py")
text = mutated.read_text(encoding="utf-8")
text = re.sub(r"MUTATING = frozenset\(\{[^}]*\}\)", "MUTATING = frozenset()", text, count=1)
mutated.write_text(text, encoding="utf-8")
proc = subprocess.run([sys.executable, "-m", "pytest",
                       "tools/cua_devkit/test_interlock.py::"
                       "test_the_write_inventory_covers_every_ledger_writer", "-q"],
                      cwd=str(tmp), capture_output=True, text=True, timeout=300)
out["test_fails_on_empty_mutating"] = proc.returncode != 0
out["mutation_tail"] = ((proc.stdout or "") + (proc.stderr or ""))[-300:]
print("MUTATE_JSON:" + json.dumps(out))
'''


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
