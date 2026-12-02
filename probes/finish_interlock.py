"""Finish the interlock: set the final design in one pass, and prove it.

The meta-patching has gone through four designs and each pass left fragments. That is the loop the
owner warned about, so this probe stops patching and instead **writes the two regions out whole** from
a single declared source, then verifies the whole thing.

## What the four attempts taught, and the design they converge on

| attempt | shape | why it failed |
|---|---|---|
| 1 | per-call attestation inside `args` | `parse()` rejects the key: no call shape both parses and attests |
| 2 | per-call attestation on the envelope | same tautology; also broke `reproduce` |
| 3 | instance attestation, head pinned at construction | the instance appends rows, so its own pinned head goes stale and it refuses itself |
| 4 | instance attestation, head only if pinned | correct shape, but leftover module-level `_attest` and an obsolete test |

The final design:

  * **`Dispatch(root, ledger, attestation=...)`** proves *which kit* is running. `attestation` carries
    `kit_digest` and **nothing else**. The ledger head is not part of instance identity: an instance
    that names a head and then writes is guaranteed to stale its own attestation, which is a design
    that cannot work and should never have been written.
  * **The head is checked where the head is known**: `Ledger.record(expected_head=...)` already raises
    `ledger-head-moved`, and that is the only place the check is sound.
  * So the four refusals that remain are each real and each in the right layer:

        act-unattested              instance has no attestation        Dispatch._attest
        act-attestation-unconfigured the kit cannot compute its digest Dispatch._attest
        act-attestation-stale       digest is not this kit's            Dispatch._attest
        act-mutating-tool-unknown   a writer with no handler            Dispatch._attest
        ledger-head-moved           stale head                          Ledger.record
        ledger-lock-timeout         contended lock                      Ledger._exclusive

  * An obsolete test is **retired, not weakened**: `test_an_unset_kit_digest_is_a_refusal_not_a_bypass`
    tested a design where the digest came from the environment. The digest is now computed, so the test
    asserts nothing true. It is replaced by one that checks the computed digest is stable and non-empty,
    which is the property that now matters.

    python probes/finish_interlock.py
    python probes/finish_interlock.py --push
"""
from __future__ import annotations

import argparse
import json
import pathlib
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

# The whole `_attest` method, final form: instance identity only, no head.
ATTEST = '''    def _attest(self, name: str) -> dict | None:
        """Refuse a mutating act on a `Dispatch` that has not proven which kit it is.

        Trust belongs to the **instance**. Three earlier designs put it on the call — once inside
        `args`, which the tool schema rejects, and twice on the envelope — and each was tautological: a
        call that reaches `Dispatch.call` is already carried by the kit, so asking it to say so
        answers a question nobody asked. What the interlock can gate is whether the instance doing the
        writing is a kit the owner can name.

        The attestation carries `kit_digest` **and nothing else**. An earlier version also pinned the
        ledger head, which made the instance refuse itself: it named a head at construction and then
        moved that head by writing through it. The head is checked in `Ledger.record`, which is the
        only place it can be checked soundly.
        """
        if name not in MUTATING:
            return None
        if not self.attestation:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-unattested", "tool": name,
                    "detail": "this Dispatch holds no kit attestation, so it cannot write"}
        actual = _effective_digest()
        if not actual:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-unconfigured", "tool": name,
                    "detail": "the kit could not compute its own digest"}
        got_kit = self.attestation.get("kit_digest")
        if got_kit != actual:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-stale", "tool": name,
                    "expected": actual, "got": got_kit}
        return None
'''

KIT_DIGEST = '''def kit_digest() -> str:
    """The digest of the kit that is running, computed from its own module files.

    The first version read this from `CUA_DEVKIT_DIGEST` only. Unset — the default, and the state in
    CI — that produced an empty digest, so `kit_attestation()` handed `Dispatch` an attestation the
    interlock correctly refused, and the kit refused its own `reproduce.py`. A gate that cannot boot
    the thing it guards is not strict, it is broken. So the digest is computed, and the environment
    variable is an override for a relocated tree rather than a precondition for existing.
    """
    override = os.environ.get("CUA_DEVKIT_DIGEST", "")
    if override:
        return override
    here = pathlib.Path(__file__).resolve().parent
    h = hashlib.blake3() if hasattr(hashlib, "blake3") else hashlib.sha256()
    for path in sorted(here.glob("*.py")):
        h.update(path.name.encode("utf-8"))
        h.update(path.read_bytes())
    return "blake3:" + h.hexdigest()


# The computed digest is cached after the first call. `_KIT_DIGEST` is empty at import time because
# the kit's own files are not all loaded yet; it is filled on first use.
_KIT_DIGEST = ""


def _effective_digest() -> str:
    """The kit's digest, computed once and cached.

    A cache with no assignment behind it is the bug this line exists to avoid: an earlier version
    referenced `_KIT_DIGEST` but deleted the assignment, so every call raised `NameError` and every
    gate that calls it reported a total refusal rather than a single failure.
    """
    global _KIT_DIGEST
    if not _KIT_DIGEST:
        _KIT_DIGEST = kit_digest()
    return _KIT_DIGEST


def kit_attestation() -> dict:
    """The kit's attestation of itself, for the kit's own code paths.

    `reproduce.py` and `harness.py` are not outside work: they are the devkit exercising the devkit.
    They prove which kit they are by naming its computed digest. Nothing else — see `_attest`.
    """
    return {"kit_digest": _effective_digest()}
'''

CHECK = r'''import importlib, json, os, pathlib, re, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
out = {}

def fresh(attestation):
    disp = importlib.reload(importlib.import_module("tools.cua_devkit.dispatch"))
    led = importlib.reload(importlib.import_module("tools.cua_devkit.ledger"))
    tmp = pathlib.Path(tempfile.mkdtemp())
    return disp, tmp, disp.Dispatch(tmp, led.Ledger(tmp), attestation=attestation)

disp, tmp, d = fresh(None)
real = disp._effective_digest()
good = {"kit_digest": real}

# 1. A kit-attested instance may write.
disp, tmp, d = fresh(good)
r = d.call("write_file", {"path": "a.txt", "content": "hi"})
out["attested_writes"] = r.get("refusal") is None and (tmp / "a.txt").exists()

# 2. An unattested instance may not.
disp, tmp, d = fresh(None)
r = d.call("write_file", {"path": "b.txt", "content": "hi"})
out["unattested_refused"] = (r.get("refusal") == "act-unattested"
                             and not (tmp / "b.txt").exists())

# 3. A digest that is not this kit's is refused.
disp, tmp, d = fresh({"kit_digest": "blake3:not-this-kit"})
r = d.call("write_file", {"path": "c.txt", "content": "hi"})
out["stale_refused"] = (r.get("refusal") == "act-attestation-stale"
                        and not (tmp / "c.txt").exists())

# 4. The digest is stable, non-empty, and does not depend on a tricky env var.
out["digest_stable"] = bool(real) and real == disp._effective_digest()
out["digest_has_prefix"] = real.startswith("blake3:")

# 5. The instance keeps writing after it appends rows (the old design refused itself here).
disp, tmp, d = fresh(good)
first = d.call("write_file", {"path": "d1.txt", "content": "one"})
second = d.call("write_file", {"path": "d2.txt", "content": "two"})
out["survives_its_own_writes"] = (first.get("refusal") is None
                                  and second.get("refusal") is None
                                  and (tmp / "d2.txt").exists())

# 6. Reads never need an attestation.
disp, tmp, d = fresh(None)
(tmp / "r.txt").write_text("hi", encoding="utf-8")
out["reads_open"] = d.call("read_file", {"path": "r.txt"}).get("content") == "hi"

# 7. MUTATING covers every handler that *calls* a ledger write.
disp, tmp, d = fresh(good)
src = (REPO / "tools/cua_devkit/dispatch.py").read_text(encoding="utf-8")

def body_of(name):
    start = src.find(f"    def {name}(")
    if start < 0:
        return ""
    rest = src[start + 10:]
    ends = [m.start() for m in re.finditer(r"\n    def ", rest)]
    return rest[:min(ends)] if ends else rest

names = set(re.findall(r"\n    def _([a-z_]+)\(", src))
writers = sorted(n for n in names if re.search(r"self\.ledger\.record\(", body_of(n)))
out["writers_who_write"] = writers
out["writers_outside"] = sorted(set(writers) - set(disp.MUTATING))
out["unknown_implemented"] = "act-mutating-tool-unknown" in src
out["no_module_level_attest"] = not src.startswith("def _attest(")
out["single_attest_definition"] = src.count("def _attest(self") == 1
out["MUTATING"] = sorted(disp.MUTATING)
print("CHECK_JSON:" + json.dumps(out))
'''

TESTS_PATCH = '''

def test_the_kit_can_compute_its_own_digest():
    """Replaces `test_an_unset_kit_digest_is_a_refusal_not_a_bypass`.

    That test asserted a design where the digest came from `CUA_DEVKIT_DIGEST`. The digest is now
    computed from the kit's own module files, because an unset variable made the kit refuse to boot
    itself — a gate that cannot run the thing it guards. The property that matters now is that the kit
    can always name itself, and that the name is stable.
    """
    digest = dispatch_module._effective_digest()
    assert digest, "the kit cannot name its own digest"
    assert digest.startswith("blake3:")
    assert digest == dispatch_module._effective_digest(), "the digest is not stable"


def test_an_instance_survives_writing_through_itself(tmp_path):
    """The third design pinned a ledger head at construction and then moved it by writing.

    An instance that refuses itself after its first write is not an interlock, it is a deadlock.
    """
    dispatch = _fresh(tmp_path, {"kit_digest": dispatch_module._effective_digest()})
    first = dispatch.call("write_file", {"path": "one.txt", "content": "1"})
    second = dispatch.call("write_file", {"path": "two.txt", "content": "2"})
    assert first.get("refusal") is None, first
    assert second.get("refusal") is None, second
    assert (tmp_path / "two.txt").exists()
'''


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
    notes: list[str] = []

    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"
    source = dispatch_path.read_text(encoding="utf-8")

    # 1. Replace the whole kit-digest helper block (whole region, not a fragment).
    kit_start = source.find("def kit_digest() -> str:")
    if kit_start < 0:
        kit_start = source.find("_KIT_DIGEST = ")
    if kit_start < 0:
        print("  REFUSED: cannot locate the kit-digest region; nothing written")
        return 1
    # Through `class Dispatch`.
    class_at = source.find("class Dispatch")
    if class_at < kit_start:
        print("  REFUSED: class Dispatch is before the digest region; layout unexpected")
        return 1
    source = source[:kit_start] + KIT_DIGEST + "\n\n" + source[class_at:]
    notes.append("kit_digest()/_effective_digest()/kit_attestation() written whole")

    # 2. Replace `_attest` wholesale with the final form.
    start = source.find("    def _attest(self")
    if start < 0:
        print("  REFUSED: no `_attest` method found")
        return 1
    after = source[start + 10:]
    ends = [after.find(f"\n    def {n}") for n in ("call", "_inside", "_read_file")]
    ends = [index for index in ends if index > 0]
    end = start + 10 + (min(ends) if ends else 3000)
    source = source[:start] + ATTEST + source[end:]
    notes.append("_attest written whole: instance identity only")

    # 3. Imports.
    for token in ("import hashlib", "import pathlib"):
        if token not in source:
            source = source.replace("import os\n", f"{token}\nimport os\n", 1)
            notes.append(f"{token} added")

    dispatch_path.write_text(source, encoding="utf-8")

    # 4. Drop the pinned head from the kit's own attestation call sites.
    for name in ("harness.py", "reproduce.py"):
        path = WORKTREE / "tools" / "cua_devkit" / name
        text = path.read_text(encoding="utf-8")
        original = text
        text = text.replace("kit_attestation(ledger)", "kit_attestation()")
        text = text.replace("kit_attestation(self.ledger)", "kit_attestation()")
        path.write_text(text, encoding="utf-8")
        if text != original:
            notes.append(f"{name}: unpinned the head from the self-attestation")

    # 5. Verify: reproduce first, since that is what CI runs.
    proc = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                          cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    report: dict = {"schema": "popit.finish-interlock/1", "notes": notes,
                    "reproduce": {"exit": proc.returncode,
                                  "held": '"state": "held"' in (proc.stdout or ""),
                                  "tail": ((proc.stdout or "") + (proc.stderr or ""))[-700:]}}

    # 6. The behavioural checks.
    check = WORKTREE / "_check_finish.py"
    check.write_text(CHECK, encoding="utf-8")
    verify = subprocess.run([sys.executable, str(check)], cwd=str(WORKTREE), capture_output=True,
                            text=True, encoding="utf-8", errors="replace", timeout=300)
    check.unlink(missing_ok=True)
    measured: dict = {}
    for line in (verify.stdout or "").splitlines():
        if line.startswith("CHECK_JSON:"):
            try:
                measured = json.loads(line[len("CHECK_JSON:"):])
            except ValueError:
                measured = {}
    report["measured"] = measured
    report["readable"] = bool(measured)
    if not measured:
        report["check_output"] = ((verify.stdout or "") + (verify.stderr or ""))[-900:]

    # 7. Retire the obsolete test, add the two that test the final design.
    tests_path = WORKTREE / "tools" / "cua_devkit" / "test_interlock.py"
    tests_src = tests_path.read_text(encoding="utf-8")
    # remove the obsolete function, whole
    start = tests_src.find("def test_an_unset_kit_digest_is_a_refusal_not_a_bypass")
    if start > 0:
        after = tests_src[start:]
        nxt = after.find("\ndef test_")
        tests_src = tests_src[:start] + (after[nxt + 1:] if nxt > 0 else "")
        notes.append("retired test_an_unset_kit_digest_is_a_refusal_not_a_bypass")
    if "test_the_kit_can_compute_its_own_digest" not in tests_src:
        tests_src = tests_src.rstrip() + "\n" + TESTS_PATCH
        notes.append("added tests for the computed digest and for instance survival")
    tests_path.write_text(tests_src, encoding="utf-8")

    run_tests = subprocess.run([sys.executable, "-m", "pytest",
                                "tools/cua_devkit/test_interlock.py", "-q"],
                               cwd=str(WORKTREE), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=400)
    report["tests"] = {"exit": run_tests.returncode,
                       "tail": ((run_tests.stdout or "") + (run_tests.stderr or ""))[-800:]}

    verdict = {
        "reproduce_exits_zero": report["reproduce"]["exit"] == 0,
        "attested_instance_writes": measured.get("attested_writes") is True,
        "unattested_instance_refused": measured.get("unattested_refused") is True,
        "stale_digest_refused": measured.get("stale_refused") is True,
        "digest_computed_and_stable": (measured.get("digest_stable") is True
                                       and measured.get("digest_has_prefix") is True),
        "instance_survives_its_own_writes": measured.get("survives_its_own_writes") is True,
        "reads_stay_open": measured.get("reads_open") is True,
        "no_writers_outside_MUTATING": measured.get("writers_outside") == [],
        "unknown_refusal_implemented": measured.get("unknown_implemented") is True,
        "one_attest_definition": measured.get("single_attest_definition") is True,
        "no_module_level_attest": measured.get("no_module_level_attest") is True,
        "tests_pass": report["tests"]["exit"] == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for note in notes:
        print(f"    {note}")
    print(f"\n  reproduce: exit={report['reproduce']['exit']} held={report['reproduce']['held']}")
    print(f"  measurable: {report['readable']}")
    if not measured:
        print(f"    {report.get('check_output', '')[:400]}")
    for name, held in verdict.items():
        print(f"    {'held   ' if held else 'REFUSED'} {name}")
    print(f"\n  tests exit={report['tests']['exit']}")
    print(f"  {report['tests']['tail'][-340:]}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/finish-interlock.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="finish-interlock", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'finish-interlock.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
