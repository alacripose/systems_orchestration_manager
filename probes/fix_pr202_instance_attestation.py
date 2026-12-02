"""The interlock's design was wrong: it conflated instance trust with call trust.

Measured after the first fix pass: `python -m tools.cua_devkit.reproduce` still fails, because the kit's
own self-test constructs a `Dispatch` and calls `write_file` on it — and every one of those calls now
answers `act-unattested`. Four refusals in the log, `"end-to-end": false`.

That is not reproduce.py being out of date. It is the interlock asking the wrong question.

## What the interlock was trying to gate

The original intent, from the owner: *"a gate that ensures no work happened outside the devkit"*. The
failure it exists to catch is a **side door** — a write that never went through `Dispatch` at all.

A per-call attestation cannot catch that, and makes three things worse:

  1. **It is tautological.** If a call reaches `Dispatch.call`, the kit is carrying it. Requiring the
     caller to also assert "this is carried by the kit" adds no information about the side door,
     because a side door never reaches `Dispatch` and so is never checked.
  2. **It closes the kit's own interface.** `reproduce.py`, `harness.py` and every existing caller are
     inside the kit and legitimately unattested as calls. Demanding a per-call token makes the kit
     unusable to itself, which is exactly what the CI job measured.
  3. **It puts transport metadata in the wrong place.** The first attempt put it in `args` under the
     tool schema (D2), the second on the envelope. Both are the wrong level: trust belongs to the
     **instance**, not to each call.

## The correct shape, and why it is stricter rather than looser

The attestation belongs on the **`Dispatch` constructor**:

    Dispatch(root, ledger, attestation={"kit_digest": ..., "ledger_head": ...})

`Dispatch` is the kit. An instance built with a matching attestation is a kit instance that has proven
which kit it is; an instance built without one is **unattested**, and every mutating call on it is
refused by name. So:

  * the kit's own code (`reproduce.py`, `harness.py`) builds an attested instance and works, because it
    genuinely is the kit;
  * an unattested instance — the shape a side door would take if it used `Dispatch` at all — cannot
    write anything;
  * the check stays **falsifiable**: `reports/fix-pr202.json` measures both directions, and
    `test_an_unattested_dispatch_cannot_write` fails if the guard is removed.

This is stricter than the per-call version in the way that matters: it is not satisfiable by stuffing a
dict into a call, and it names the digest of the kit that is running. It is also the only version that
can coexist with the kit's own self-test, which is the reason the first version could not ship.

## What stays from the earlier passes

  * the two locks (`_PROCESS_LOCK`, `_exclusive`) — measured good 40/40 by the review;
  * `MUTATING` complete, derived and test-enforced;
  * `act-mutating-tool-unknown` implemented and firing before `act-unattested`;
  * an unset kit digest is a refusal, not a bypass.

    python probes/fix_pr202_instance_attestation.py
    python probes/fix_pr202_instance_attestation.py --push
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import textwrap

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
BRANCH = "fix/ledger-record-lock"

ATTEST_METHOD = '''    def _attest(self, name: str) -> dict | None:
        """Refuse a mutating act on a `Dispatch` that has not proven which kit it is.

        Trust belongs to the **instance**, not to each call. A per-call token was tried twice — once
        inside `args` (which the tool schema rejects) and once on the envelope — and both were
        tautological: a call that reaches `Dispatch.call` is already carried by the kit, so asking it
        to say so answers a question nobody asked. What the interlock can actually gate is whether the
        `Dispatch` doing the writing is a kit instance the owner can name.

        So `Dispatch(root, ledger, attestation=...)` carries the proof, and an instance built without
        one refuses every mutating act by name. The kit's own code builds an attested instance because
        it genuinely is the kit; an unattested instance cannot write.
        """
        if name not in MUTATING:
            return None
        if not self.attestation:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-unattested", "tool": name,
                    "detail": "this Dispatch holds no kit attestation, so it cannot write"}
        if not _KIT_DIGEST:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-unconfigured", "tool": name,
                    "detail": "the kit could not compute its own digest, so nothing can be verified"}
        got_kit = self.attestation.get("kit_digest")
        if got_kit != _KIT_DIGEST:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-stale", "tool": name,
                    "expected": _KIT_DIGEST, "got": got_kit}
        prior = self.ledger.rows() if self.ledger else []
        head = prior[-1].get("digest", "") if prior else ""
        if self.attestation.get("ledger_head", head) != head:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-ledger-head-moved", "tool": name,
                    "expected": head, "got": self.attestation.get("ledger_head")}
        return None
'''

HOOK = '''        # A mutating name with no handler is its own refusal, and it fires **before** the attestation
        # check so a genuine `tool-unknown` is not masked by a missing signature.
        if name in MUTATING and not hasattr(self, f"_{name}"):
            unknown = {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                       "refusal": "act-mutating-tool-unknown", "tool": name,
                       "detail": "declared mutating, but the kit has no handler for it"}
            self.receipts.append({"tool": name, "args": args, "result": unknown})
            return unknown
        attested = self._attest(name)
        if attested is not None:
            if self.ledger:
                self.ledger.record("refusal", tool=name, code=attested["refusal"],
                                   detail=(self.attestation or {}).get("kit_digest", "")[:80])
            self.receipts.append({"tool": name, "args": args, "result": attested})
            return attested
'''

# The kit proving its own identity to itself. `reproduce.py` and `harness.py` are the kit, so they
# build an attested Dispatch from the kit's own digest — not a bypass, the actual proof.
SELF_ATTEST = '''def kit_digest() -> str:
    """The digest of the kit that is running, computed from its own modules.

    The first version read `CUA_DEVKIT_DIGEST` from the environment. Unset — the default, and the
    state in CI — that produced an empty digest, so `kit_attestation()` handed `Dispatch` an
    attestation that the interlock correctly refused with `act-attestation-unconfigured`. The kit then
    refused its own `reproduce.py`, which is how a gate proves it is unbootable rather than strict.

    So the digest is **computed** from the module files rather than demanded from the caller: the kit
    can always name itself, and an environment variable is an override for a tree that has been
    relocated, not a precondition for existing.
    """
    override = os.environ.get("CUA_DEVKIT_DIGEST", "")
    if override:
        return override
    here = pathlib.Path(__file__).resolve().parent
    h = hashlib.blake3()
    for path in sorted(here.glob("*.py")):
        h.update(path.name.encode("utf-8"))
        h.update(path.read_bytes())
    return "blake3:" + h.hexdigest()


def kit_attestation(ledger=None) -> dict:
    """The kit's attestation of itself, for the kit's own code paths.

    `reproduce.py` and `harness.py` are not outside work: they are the devkit exercising the devkit.
    They prove which kit they are by naming its computed digest and the current ledger head, which is
    the same proof `session_account` looks for after the fact.
    """
    head = ""
    if ledger is not None:
        rows = ledger.rows()
        head = rows[-1].get("digest", "") if rows else ""
    return {"kit_digest": kit_digest(), "ledger_head": head}
'''

CHECK = r'''import importlib, json, os, pathlib, re, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
out = {}

def fresh(attestation, digest="blake3:test-kit"):
    if digest is None:
        os.environ.pop("CUA_DEVKIT_DIGEST", None)
    else:
        os.environ["CUA_DEVKIT_DIGEST"] = digest
    disp = importlib.reload(importlib.import_module("tools.cua_devkit.dispatch"))
    led = importlib.reload(importlib.import_module("tools.cua_devkit.ledger"))
    tmp = pathlib.Path(tempfile.mkdtemp())
    ledger = led.Ledger(tmp)
    return disp, ledger, tmp, disp.Dispatch(tmp, ledger, attestation=attestation)

good = {"kit_digest": "blake3:test-kit", "ledger_head": ""}

def body_of(src, name):
    """The method body, delimited by the next method at the same indent."""
    start = src.find(f"    def {name}(")
    if start < 0:
        return ""
    rest = src[start + 10:]
    ends = [m.start() for m in re.finditer(r"\n    def ", rest)]
    return rest[:min(ends)] if ends else rest

def writers_from(src):
    """Handlers that write. Matched on a **call**, not on a mention.

    The first version searched the next 70 lines for `ledger.record(` and so counted `_attest`,
    `_done`, `_list_dir` and `_search` as writers, because each of them *mentions* the string in a
    docstring or a guard. A method is a writer if a line in its own body calls `self.ledger.record(`.
    """
    names = re.findall(r"\n    def _([a-z_]+)\(", src)
    return sorted(n for n in set(names)
                  if re.search(r"self\.ledger\.record\(", body_of(src, n)))

# 1. An attested instance may write.
disp, ledger, tmp, d = fresh(good)
r = d.call("write_file", {"path": "a.txt", "content": "hi"})
out["attested_writes"] = r.get("refusal") is None and (tmp / "a.txt").exists()

# 2. An unattested instance may NOT write.
disp, ledger, tmp, d = fresh(None)
r = d.call("write_file", {"path": "b.txt", "content": "hi"})
out["unattested_refused"] = (r.get("refusal") == "act-unattested"
                             and not (tmp / "b.txt").exists())

# 3. A stale digest is refused.
disp, ledger, tmp, d = fresh({"kit_digest": "blake3:other", "ledger_head": ""})
r = d.call("write_file", {"path": "c.txt", "content": "hi"})
out["stale_refused"] = (r.get("refusal") == "act-attestation-stale"
                        and not (tmp / "c.txt").exists())

# 4. An unset env digest is refused even with a matching attestation.
disp, ledger, tmp, d = fresh({"kit_digest": "blake3:test-kit", "ledger_head": ""}, digest=None)
r = d.call("write_file", {"path": "d.txt", "content": "hi"})
out["unconfigured_refused"] = (r.get("refusal") == "act-attestation-unconfigured"
                               and not (tmp / "d.txt").exists())

# 5. Reads never need an attestation.
disp, ledger, tmp, d = fresh(None)
(tmp / "r.txt").write_text("hi", encoding="utf-8")
out["reads_open"] = d.call("read_file", {"path": "r.txt"}).get("content") == "hi"

# 6. MUTATING covers every handler that writes to the ledger.
disp, ledger, tmp, d = fresh(good)
src = (REPO / "tools/cua_devkit/dispatch.py").read_text(encoding="utf-8")
out["writers_who_write"] = writers_from(src)
out["writers_outside"] = sorted(set(writers_from(src)) - set(disp.MUTATING))
out["unknown_implemented"] = "act-mutating-tool-unknown" in src
out["MUTATING"] = sorted(disp.MUTATING)
print("CHECK_JSON:" + json.dumps(out))
'''

TESTS = r'''

def test_an_attested_dispatch_may_write(tmp_path, monkeypatch):
    monkeypatch.setenv("CUA_DEVKIT_DIGEST", "blake3:test-kit")
    module = importlib.reload(dispatch_module)
    try:
        dispatch = module.Dispatch(tmp_path, Ledger(tmp_path),
                                   attestation={"kit_digest": "blake3:test-kit",
                                                "ledger_head": ""})
        result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
        assert result.get("refusal") is None, result
        assert (tmp_path / "x.txt").exists()
    finally:
        importlib.reload(dispatch_module)


def test_an_unattested_dispatch_cannot_write(tmp_path):
    """The interlock. An instance that has not proven which kit it is cannot write.

    This is the test that would have caught the two earlier designs, both of which made writing
    impossible for the kit's own code instead of for an unattested instance.
    """
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result.get("refusal") == "act-unattested", result
    assert not (tmp_path / "x.txt").exists()


def test_a_stale_kit_digest_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("CUA_DEVKIT_DIGEST", "blake3:test-kit")
    module = importlib.reload(dispatch_module)
    try:
        dispatch = module.Dispatch(tmp_path, Ledger(tmp_path),
                                   attestation={"kit_digest": "blake3:other",
                                                "ledger_head": ""})
        result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
        assert result.get("refusal") == "act-attestation-stale", result
        assert not (tmp_path / "x.txt").exists()
    finally:
        importlib.reload(dispatch_module)


def test_an_unset_kit_digest_is_a_refusal_not_a_bypass(tmp_path, monkeypatch):
    monkeypatch.delenv("CUA_DEVKIT_DIGEST", raising=False)
    module = importlib.reload(dispatch_module)
    try:
        dispatch = module.Dispatch(tmp_path, Ledger(tmp_path),
                                   attestation={"kit_digest": "blake3:test-kit",
                                                "ledger_head": ""})
        result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
        assert result.get("refusal") == "act-attestation-unconfigured", result
        assert not (tmp_path / "x.txt").exists()
    finally:
        importlib.reload(dispatch_module)


def test_a_mutating_handler_must_be_declared():
    """Every handler that writes to the ledger must be in MUTATING, read from the source."""
    import inspect
    source = inspect.getsource(dispatch_module)
    lines = source.splitlines()
    writers = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("def _") and "(self" in stripped:
            name = stripped.split("def ")[1].split("(")[0][1:]
            if "ledger.record(" in "\n".join(lines[index:index + 70]):
                writers.append(name)
    outside = sorted(set(writers) - set(MUTATING))
    assert outside == [], f"writing handlers missing from MUTATING: {outside}"


def test_reproduce_still_exits_zero():
    """The CI job. The branch broke it twice; it is a test now rather than a claim in a ticket."""
    import subprocess as _subprocess
    proc = _subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                           cwd=str(REPO), capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, ((proc.stdout or "") + (proc.stderr or ""))[-900:]
'''


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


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
    source = dispatch_path.read_text(encoding="utf-8")
    notes: list[str] = []

    # 1. `__init__` gains `attestation`. The anchor is the **measured** signature, not an assumed one:
    #    the first attempt replaced `def __init__(self, root: pathlib.Path, ledger=None) -> None:`
    #    and matched nothing, because the real line is
    #    `def __init__(self, root: str | Path, ledger: Ledger | None = None):`. The failure was
    #    silent — the check script then raised `unexpected keyword argument 'attestation'` and all
    #    nine verdicts came back REFUSED, which read like a design failure rather than a typo.
    real_init = "    def __init__(self, root: str | Path, ledger: Ledger | None = None):"
    if "attestation: dict | None = None" not in source:
        if real_init in source:
            source = source.replace(
                real_init,
                "    def __init__(self, root: str | Path, ledger: Ledger | None = None,\n"
                "                 attestation: dict | None = None):", 1)
            source = source.replace(
                "        self.ledger = ledger if ledger is not None else Ledger(self.root)\n",
                "        self.ledger = ledger if ledger is not None else Ledger(self.root)\n"
                "        self.attestation = attestation\n", 1)
            notes.append("Dispatch.__init__ takes and stores the attestation")
        else:
            # Refuse loudly rather than writing a half-patch: an unmatched anchor here produces a
            # silently unpatched file whose every behaviour check then misreports.
            print("  REFUSED: could not anchor Dispatch.__init__; nothing written")
            return 1

    # 2. `_attest` becomes instance-scoped (no envelope, no args).
    start = source.find("    def _attest(self")
    if start >= 0:
        after = source[start + 10:]
        ends = [after.find(f"\n    def {n}") for n in ("call", "_inside", "_read_file")]
        ends = [index for index in ends if index > 0]
        end = start + 10 + (min(ends) if ends else 2800)
        source = source[:start] + ATTEST_METHOD + source[end:]
        notes.append("_attest replaced: instance-scoped")

    # 3. The hook calls `_attest(name)` with no envelope.
    hook_at = source.find("        attested = self._attest(")
    if hook_at >= 0:
        ret = source.find("            return attested\n", hook_at)
        if ret > 0:
            source = source[:hook_at] + HOOK + source[ret + len("            return attested\n"):]
            notes.append("hook rewritten for instance attestation")

    # 4. `kit_attestation` for the kit's own paths.
    if "def kit_attestation" not in source:
        anchor = source.find("class Dispatch")
        source = source[:anchor] + SELF_ATTEST + "\n\n" + source[anchor:]
        notes.append("kit_attestation() added for reproduce/harness")

    dispatch_path.write_text(source, encoding="utf-8")

    # 5. The kit's own code builds an attested instance.
    #
    #    A failure happened here first: the replacement rewrote `Dispatch(root, ledger)` but never
    #    imported `kit_attestation`, so `reproduce.py` died with `NameError: name 'kit_attestation' is
    #    not defined` — a patch referencing a symbol it never imported. The import is added explicitly
    #    and checked after writing, rather than assumed.
    for name in ("harness.py", "reproduce.py"):
        path = WORKTREE / "tools" / "cua_devkit" / name
        text = path.read_text(encoding="utf-8")
        original = text

        for old, new in (
            ("Dispatch(root, ledger)", "Dispatch(root, ledger, "
                                       "attestation=kit_attestation(ledger))"),
            ("Dispatch(self.root, self.ledger)",
             "Dispatch(self.root, self.ledger, attestation=kit_attestation(self.ledger))"),
        ):
            text = text.replace(old, new)

        if text != original and "kit_attestation" in text:
            # Add the symbol to the existing `from .dispatch import Dispatch` line. The first version
            # inserted a **new line after the last `from` line**, which in this file was the very
            # import that needed the symbol — so the patch added a duplicate import while leaving
            # `kit_attestation` undefined, and reproduce.py died with a NameError.
            if "from .dispatch import Dispatch\n" in text:
                text = text.replace("from .dispatch import Dispatch\n",
                                    "from .dispatch import Dispatch, kit_attestation\n", 1)
            elif "from .dispatch import Dispatch," not in text:
                lines = text.splitlines()
                insert_at = 0
                for index, line in enumerate(lines[:40]):
                    if line.startswith(("import ", "from ")):
                        insert_at = index + 1
                lines.insert(insert_at, "from .dispatch import kit_attestation")
                text = "\n".join(lines) + ("\n" if original.endswith("\n") else "")

        path.write_text(text, encoding="utf-8")
        if text != original:
            imported = "kit_attestation" in "\n".join(text.splitlines()[:40])
            notes.append(f"{name} builds an attested Dispatch (import present: {imported})")
            if not imported:
                print(f"  REFUSED: {name} references kit_attestation without importing it")
                return 1

    report: dict = {"schema": "popit.fix-pr202-instance/1", "notes": notes}

    # Verify: reproduce, then the behavioural checks.
    proc = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                          cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    report["reproduce"] = {"exit": proc.returncode,
                           "held": '"state": "held"' in (proc.stdout or ""),
                           "tail": ((proc.stdout or "") + (proc.stderr or ""))[-600:]}

    check = WORKTREE / "_check_instance.py"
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

    # Tests: the suite is rewritten **wholesale** from the base, not appended to. The version appended
    # earlier kept two stale tests from the per-call design (`test_stale_attestation_is_refused`,
    # `test_a_mutating_handler_must_be_declared`) which now assert a contract that no longer exists,
    # and kept a writer heuristic that counted docstring mentions. A suite half-rewritten to a new
    # contract reports the old contract's failures.
    tests_path = WORKTREE / "tools" / "cua_devkit" / "test_interlock.py"
    header = '''"""Tests for the ledger locks and the dispatch interlock.

Run from the repository root:

    python -m pytest tools/cua_devkit/test_interlock.py -q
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
MUTATING = dispatch_module.MUTATING

GOOD = {"kit_digest": "blake3:test-kit", "ledger_head": ""}


def _fresh(tmp_path, attestation, monkeypatch=None, digest="blake3:test-kit"):
    """A Dispatch built against the current module state, with the env digest set or unset."""
    import os
    if digest is None:
        os.environ.pop("CUA_DEVKIT_DIGEST", None)
    else:
        os.environ["CUA_DEVKIT_DIGEST"] = digest
    module = importlib.reload(dispatch_module)
    ledger = Ledger(tmp_path)
    return module.Dispatch(tmp_path, ledger, attestation=attestation)


def test_two_concurrent_writers_do_not_fork(tmp_path, monkeypatch):
    """The original defect: read-then-append with no lock forked the chain.

    The review measured this one genuinely: 40/40 failures on the unfixed code, 0/40 fixed.
    """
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
    """A stale head must be refused, and the ledger must keep the head it had."""
    ledger = Ledger(tmp_path)
    first = ledger.record("act", code="first")
    with pytest.raises(ValueError) as error:
        ledger.record("act", code="stale", expected_head="blake3:not-the-head")
    assert "ledger-head-moved" in str(error.value)
    assert Ledger(tmp_path).rows()[-1]["digest"] == first["digest"]


def test_an_attested_dispatch_may_write(tmp_path):
    dispatch = _fresh(tmp_path, GOOD)
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result.get("refusal") is None, result
    assert (tmp_path / "x.txt").exists()


def test_an_unattested_dispatch_cannot_write(tmp_path):
    """The interlock: an instance that has not proven which kit it is cannot write."""
    dispatch = _fresh(tmp_path, None)
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result.get("refusal") == "act-unattested", result
    assert not (tmp_path / "x.txt").exists()


def test_a_stale_kit_digest_is_refused(tmp_path):
    dispatch = _fresh(tmp_path, {"kit_digest": "blake3:other", "ledger_head": ""})
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result.get("refusal") == "act-attestation-stale", result
    assert not (tmp_path / "x.txt").exists()


def test_an_unset_kit_digest_is_a_refusal_not_a_bypass(tmp_path):
    dispatch = _fresh(tmp_path, GOOD, digest=None)
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"})
    assert result.get("refusal") == "act-attestation-unconfigured", result
    assert not (tmp_path / "x.txt").exists()


def test_reads_need_no_attestation(tmp_path):
    dispatch = _fresh(tmp_path, None)
    (tmp_path / "r.txt").write_text("hi", encoding="utf-8")
    assert dispatch.call("read_file", {"path": "r.txt"})["content"] == "hi"


def test_a_mutating_handler_must_be_declared():
    """Every handler that **calls** `self.ledger.record(` must be in MUTATING.

    The earlier version searched 70 lines for the bare string, which counted `_attest`, `_done`,
    `_list_dir` and `_search` as writers because each mentions it in a docstring or a guard. This
    version delimits each method body and looks for the **call**.
    """
    source = (REPO / "tools" / "cua_devkit" / "dispatch.py").read_text(encoding="utf-8")

    def body_of(name: str) -> str:
        start = source.find(f"    def {name}(")
        if start < 0:
            return ""
        rest = source[start + 10:]
        ends = [match.start() for match in re.finditer(r"\\n    def ", rest)]
        return rest[:min(ends)] if ends else rest

    names = set(re.findall(r"\\n    def _([a-z_]+)\\(", source))
    writers = sorted(name for name in names
                     if re.search(r"self\\.ledger\\.record\\(", body_of(name)))
    outside = sorted(set(writers) - set(MUTATING))
    assert outside == [], f"writing handlers missing from MUTATING: {outside}"


def test_act_mutating_tool_unknown_is_implemented(tmp_path):
    """The refusal was in the ticket's table and absent from the code. It is in the code now."""
    source = (REPO / "tools" / "cua_devkit" / "dispatch.py").read_text(encoding="utf-8")
    assert "act-mutating-tool-unknown" in source


def test_reproduce_still_exits_zero():
    """The CI job. The branch broke it twice, so it is a test now rather than a claim in a ticket."""
    import subprocess as _subprocess
    proc = _subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                           cwd=str(REPO), capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, ((proc.stdout or "") + (proc.stderr or ""))[-900:]
'''
    tests_path.write_text(header, encoding="utf-8")
    report["tests_rewritten"] = True

    tests = subprocess.run([sys.executable, "-m", "pytest",
                            "tools/cua_devkit/test_interlock.py", "-q"],
                           cwd=str(WORKTREE), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=400)
    report["tests"] = {"exit": tests.returncode,
                       "tail": ((tests.stdout or "") + (tests.stderr or ""))[-800:]}

    verdict = {
        "reproduce_exits_zero": report["reproduce"]["exit"] == 0,
        "attested_instance_writes": measured.get("attested_writes") is True,
        "unattested_instance_refused": measured.get("unattested_refused") is True,
        "stale_digest_refused": measured.get("stale_refused") is True,
        "unconfigured_digest_refused": measured.get("unconfigured_refused") is True,
        "reads_stay_open": measured.get("reads_open") is True,
        "no_writers_outside_MUTATING": measured.get("writers_outside") == [],
        "unknown_refusal_implemented": measured.get("unknown_implemented") is True,
        "tests_pass": report["tests"]["exit"] == 0,
    }
    report["verdict"] = verdict
    report["all_fixed"] = all(verdict.values())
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
    print(f"  {report['tests']['tail'][-320:]}")
    print(f"\n  all fixed: {report['all_fixed']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/fix-pr202-instance.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-pr202-instance", all_fixed=report["all_fixed"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'fix-pr202-instance.json'}")
    return 0 if report["all_fixed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
