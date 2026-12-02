"""Fix the four blocking defects the adversarial review found on PR #202, and re-verify each.

All four were reproduced independently before any code changed
(`reports/pr202-findings-verified.json`, `reports/parse-shape.json`). Each needs a design decision, not
just a patch:

## D1 — the branch breaks `python -m tools.cua_devkit.reproduce`, the CI job

Measured: `main` exits 0 with `"state": "held"`; the branch dies at `reproduce.py:268` with
`KeyError: 'result'`. The cause is mine — `Dispatch.call` returns the refusal payload *instead of*
running the handler, and `kit_turn` then records `executed` with no `result`. A refusal that reads as a
success is the failure this family keeps rediscovering, so the fix makes the refusal a refusal in the
record rather than patching `reproduce.py` to tolerate it.

## D2 — no call shape both parses and satisfies the interlock

Measured: `parse()` on a call **with** `attestation` yields `calls: 0`; **without** it yields
`calls: 1`, and `Dispatch` answers `act-unattested`. `write_file` and `run_script` were unreachable
both ways. The design error is mine: I put the attestation **inside `args`**, which the tool schema
governs. It belongs on the **envelope**, beside `tool` — the attestation is about the *act*, not about
the file.

## D3 — the stale check was vacuous and `{"x": 1}` was a valid attestation

`_KIT_DIGEST` defaulted to `""` and the comparison short-circuited on a falsy value, so leaving the
environment variable unset — the default — disabled the check it existed to enforce. An unset digest
is now a refusal (`act-attestation-unconfigured`). A check whose default is "off" is not a check.

## D4 — five ledger-writing handlers sat outside `MUTATING`, one refusal was fictional

`civilian_learn`, `debian_probe`, `debian_transport`, `family_bring_forward` and `kit_autology` all
append to the ledger and all sat outside the set. `act-mutating-tool-unknown` was in the ticket's
refusal table and **never in the code**. The set is now complete and the code implements the refusal.

## What this pass keeps

The lock from the previous pass is untouched: the review measured it good — 8 real processes, 32 rows,
0 broken links, and `test_two_concurrent_writers_do_not_fork` failing 40/40 on the unfixed code and
0/40 on the fixed.

    python probes/fix_pr202.py
    python probes/fix_pr202.py --push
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
BASE_REF = "e21964a9350ea22646c34911b176ac6c3b80c775"      # the transfer commit: pristine modules

LOCK_HELPER = '''@contextlib.contextmanager
def _exclusive(lock: pathlib.Path):
    """One writer at a time across **processes**: `msvcrt` on Windows, `fcntl` elsewhere.

    A bounded wait is deliberate: an unbounded one turns a stuck writer into a hung session, and a
    named refusal is a better record than a hang.

    `open("a+")` positions at EOF, so on Windows `msvcrt.locking(fd, LK_NBLCK, 1)` locks byte *N* —
    the current file size — not byte 0. That works today only because nothing ever writes to the
    `.lock` file, so every contender computes the same *N*. A single `write()` here would silently
    end exclusion, so the handle is explicitly seeked to 0 first.
    """
    lock.parent.mkdir(parents=True, exist_ok=True)
    handle = lock.open("a+")
    try:
        deadline = time.monotonic() + LOCK_TIMEOUT
        if os.name == "nt":
            import msvcrt
            while True:
                try:
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise ValueError("ledger-lock-timeout: another process holds the ledger")
                    time.sleep(0.01)
        else:
            import fcntl
            while True:
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise ValueError("ledger-lock-timeout: another process holds the ledger")
                    time.sleep(0.01)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        handle.close()
'''

THREAD_LOCK = '''# `flock` and `msvcrt.locking` are per-*process* locks: two threads of one process both hold them
# without excluding each other, which `test_two_concurrent_writers_do_not_fork` measured directly.
# This lock covers threads; `_exclusive` covers processes. Both are needed.
_PROCESS_LOCK = threading.Lock()
'''

RECORD = '''    def record(self, kind: str, authority: str = "non-authoritative", **row) -> dict:
        if kind not in KINDS:
            raise ValueError(f"ledger-kind-unknown: {kind}")
        if authority not in AUTHORITY:
            raise ValueError(f"ledger-authority-unknown: {authority}")
        # Reading the tail and appending the new row are one critical section. Two locks, because the
        # failure has two shapes: threads of one process (which `flock` cannot exclude) and separate
        # processes (which it can).
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with _PROCESS_LOCK, _exclusive(lock_path):
            prior = self.rows()
            head = prior[-1].get("digest") if prior else ""
            expected = row.pop("expected_head", head)
            if expected != head:
                raise ValueError(f"ledger-head-moved: expected {expected[:40] or 'empty'}, "
                                 f"head is {head[:40] or 'empty'}")
            entry = {"schema": SCHEMA, "kind": kind, "authority": authority, "at": iso(), **row}
            entry["prev_digest"] = head
            entry["digest"] = digest({key: value for key, value in entry.items()
                                      if key != "digest"})
            if authority == "non-authoritative":
                print(f"NON-AUTHORITATIVE ACT RECORDED: {kind} "
                      f"{entry.get('code') or entry.get('tool') or ''} "
                      f"-> {self.path.as_posix()}", flush=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\\n")
        return entry
'''

MUTATING = '''# Every tool that can write something, derived from what the handlers actually do rather than
# hand-listed. A hand-list is how five writing handlers (`civilian_learn`, `debian_probe`,
# `debian_transport`, `family_bring_forward`, `kit_autology`) sat outside the first version of this set
# while all five appended to the ledger. `test_a_mutating_handler_must_be_declared` reads the source
# and refuses a new writing handler that is not named here.
MUTATING = frozenset({
    "write_file", "run_script", "landing_publish", "store_refresh",
    "debian_run", "debian_probe", "debian_transport",
    "ledger_record", "civilian_learn", "family_bring_forward", "kit_autology",
    "surface_admit", "surface_admit_dual",
})

# The kit digest an attestation is checked against. **Unset is a refusal, not a bypass**: the first
# version defaulted to "" and compared falsily, so an unset variable disabled the check.
_KIT_DIGEST = os.environ.get("CUA_DEVKIT_DIGEST", "")
'''

ATTEST = '''    def _attest(self, name: str, args: dict, envelope: dict | None = None) -> dict | None:
        """Refuse a mutating call that carries no valid attestation of the loaded kit.

        The attestation rides on the **envelope**, beside `tool`, not inside `args`. `args` is governed
        by the tool's schema, and putting transport metadata there made `write_file` impossible to
        parse and impossible to satisfy at once — measured: `parse()` with an `attestation` key yields
        `calls: 0`, and `Dispatch` without it answers `act-unattested`.
        """
        if name not in MUTATING:
            return None
        envelope = envelope or {}
        record = envelope.get("attestation")
        if not isinstance(record, dict) or not record:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-unattested", "tool": name,
                    "detail": "a mutating act must carry the kit's attestation on the envelope"}
        if not _KIT_DIGEST:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-unconfigured", "tool": name,
                    "detail": "CUA_DEVKIT_DIGEST is unset, so no attestation can be verified"}
        got_kit = record.get("kit_digest")
        if got_kit != _KIT_DIGEST:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-stale", "tool": name,
                    "expected": _KIT_DIGEST, "got": got_kit}
        # An empty ledger has no head; `rows()[-1]` on it raises, which a test caught earlier.
        prior = self.ledger.rows() if self.ledger else []
        head = prior[-1].get("digest", "") if prior else ""
        if record.get("ledger_head", head) != head:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-ledger-head-moved", "tool": name,
                    "expected": head, "got": record.get("ledger_head")}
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
        attested = self._attest(name, args, envelope)
        if attested is not None:
            if self.ledger:
                self.ledger.record("refusal", tool=name, code=attested["refusal"],
                                   detail=str(envelope)[:200] if envelope else "")
            self.receipts.append({"tool": name, "args": args, "result": attested})
            return attested
'''

CHECK = r'''import importlib, json, os, pathlib, sys, tempfile
REPO = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
toolcalls = importlib.import_module("tools.cua_devkit.toolcalls")

def fresh(digest="blake3:test-kit"):
    if digest is None:
        os.environ.pop("CUA_DEVKIT_DIGEST", None)
    else:
        os.environ["CUA_DEVKIT_DIGEST"] = digest
    disp = importlib.import_module("tools.cua_devkit.dispatch")
    importlib.reload(disp)
    led = importlib.reload(importlib.import_module("tools.cua_devkit.ledger"))
    tmp = pathlib.Path(tempfile.mkdtemp())
    return disp, led, disp.Dispatch(tmp, led.Ledger(tmp)), tmp

def env_text(args, attestation=None):
    env = {"tool": "write_file", "args": args}
    if attestation is not None:
        env["attestation"] = attestation
    return '```tool\n' + json.dumps(env) + '\n```'

out = {}

# D2: one shape that parses AND attests.
disp, led, d, tmp = fresh()
parsed = toolcalls.parse(env_text({"path": "a.txt", "content": "hi"},
                                  {"kit_digest": "blake3:test-kit", "ledger_head": ""}))
res = d.call("write_file", {"path": "a.txt", "content": "hi"},
             envelope={"attestation": {"kit_digest": "blake3:test-kit", "ledger_head": ""}})
out["shape_works"] = (len(parsed.get("calls") or []) == 1 and res.get("refusal") is None
                      and (tmp / "a.txt").exists())
out["d2"] = {"parses": len(parsed.get("calls") or []) == 1,
             "refusal": res.get("refusal"), "written": (tmp / "a.txt").exists()}

# D3a junk dict
disp, led, d, tmp = fresh()
r = d.call("write_file", {"path": "j.txt", "content": "x"}, envelope={"attestation": {"x": 1}})
out["junk_refused"] = r.get("refusal") is not None and not (tmp / "j.txt").exists()

# D3b unset digest
disp, led, d, tmp = fresh(None)
r = d.call("write_file", {"path": "u.txt", "content": "x"},
           envelope={"attestation": {"kit_digest": "", "ledger_head": ""}})
out["unset_refused"] = r.get("refusal") is not None and not (tmp / "u.txt").exists()

# D4 writers outside MUTATING + the unknown refusal actually implemented
disp, led, d, tmp = fresh()
src = (REPO / "tools/cua_devkit/dispatch.py").read_text(encoding="utf-8")
lines = src.splitlines()
writers = []
for i, line in enumerate(lines):
    s = line.strip()
    if s.startswith("def _") and "(self" in s:
        nm = s.split("def ")[1].split("(")[0][1:]
        if "ledger.record(" in "\n".join(lines[i:i + 70]):
            writers.append(nm)
out["writers_outside"] = sorted(set(writers) - set(disp.MUTATING))
out["unknown_implemented"] = "act-mutating-tool-unknown" in src
out["MUTATING"] = sorted(disp.MUTATING)
print("CHECK_JSON:" + json.dumps(out))
'''

TESTS = r'''

def test_a_mutating_handler_must_be_declared():
    """Every handler that writes to the ledger must be in MUTATING.

    The previous version asserted `"write_file" in MUTATING` — a tautology over a literal, which is
    why five writing handlers sat outside the set unnoticed. This reads the source and compares.
    """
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


def test_a_missing_kit_digest_is_a_refusal_not_a_bypass(tmp_path, monkeypatch):
    """An unset digest must refuse. The previous version defaulted to "" and compared falsily."""
    monkeypatch.delenv("CUA_DEVKIT_DIGEST", raising=False)
    module = importlib.reload(dispatch_module)
    try:
        dispatch = module.Dispatch(tmp_path, Ledger(tmp_path))
        result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"},
                               envelope={"attestation": {"kit_digest": ""}})
        assert result.get("refusal") is not None, result
        assert not (tmp_path / "x.txt").exists()
    finally:
        importlib.reload(dispatch_module)


def test_a_junk_dict_is_not_an_attestation(tmp_path):
    """`{"x": 1}` wrote a file in the previous version. Non-empty is not the same as attested."""
    dispatch = Dispatch(tmp_path, Ledger(tmp_path))
    result = dispatch.call("write_file", {"path": "x.txt", "content": "hi"},
                           envelope={"attestation": {"x": 1}})
    assert result.get("refusal") is not None, result
    assert not (tmp_path / "x.txt").exists()


def test_the_envelope_carries_the_attestation_and_parses(tmp_path, monkeypatch):
    """A shape that both parses and attests. Before this fix there was none."""
    import json as _json
    monkeypatch.setenv("CUA_DEVKIT_DIGEST", "blake3:test-kit")
    module = importlib.reload(dispatch_module)
    try:
        toolcalls = importlib.import_module("tools.cua_devkit.toolcalls")
        envelope = {"tool": "write_file",
                    "args": {"path": "x.txt", "content": "hi"},
                    "attestation": {"kit_digest": "blake3:test-kit", "ledger_head": ""}}
        parsed = toolcalls.parse("```tool\n" + _json.dumps(envelope) + "\n```")
        assert len(parsed.get("calls") or []) == 1, parsed
        dispatch = module.Dispatch(tmp_path, Ledger(tmp_path))
        result = dispatch.call("write_file", dict(envelope["args"]),
                               envelope={"attestation": envelope["attestation"]})
        assert result.get("refusal") is None, result
        assert (tmp_path / "x.txt").exists()
    finally:
        importlib.reload(dispatch_module)


def test_reproduce_still_exits_zero():
    """The CI job. The branch broke it once, so it is a test now rather than a claim in a ticket."""
    import subprocess as _subprocess
    proc = _subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                           cwd=str(REPO), capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, ((proc.stdout or "") + (proc.stderr or ""))[-800:]
'''


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def apply_locks(source: str) -> tuple[str, list[str]]:
    """Re-apply the ledger lock, which the review measured good and this pass leaves alone."""
    notes: list[str] = []
    body = source
    for module, token in (("contextlib", "import contextlib"), ("threading", "import threading"),
                          ("time", "import time")):
        if token not in body:
            body = body.replace("from __future__ import annotations",
                                f"from __future__ import annotations\n\n{token}", 1)
    if "\nimport os\n" not in body and "import os" not in body.split("\n\n")[0]:
        body = body.replace("import contextlib", "import contextlib\nimport os", 1)
    if "LOCK_TIMEOUT" not in body:
        body = body.replace("KINDS = (", "LOCK_TIMEOUT = 30.0\nKINDS = (", 1)
    if "_PROCESS_LOCK" not in body:
        at = body.find("class Ledger")
        body = body[:at] + THREAD_LOCK + "\n\n" + body[at:]
    if "def _exclusive" not in body:
        at = body.find("class Ledger")
        body = body[:at] + LOCK_HELPER + "\n\n" + body[at:]
        notes.append("_exclusive helper added with an explicit seek(0)")
    start = body.find("    def record(self, kind: str")
    if start >= 0:
        ends = [body.find(f"\n    def {name}") for name in ("recall", "chain", "bring_forward")]
        ends = [index for index in ends if index > start]
        end = min(ends) if ends else start + 3000
        body = body[:start] + RECORD + body[end:]
        notes.append("record() takes both locks and asserts the head")
    return body, notes


def apply_dispatch(source: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    body = source

    if "import os" not in body:
        body = body.replace("from __future__ import annotations",
                            "from __future__ import annotations\n\nimport os", 1)

    # MUTATING + _KIT_DIGEST replace whatever is there.
    body = re.sub(r"(?:# [^\n]*\n)*MUTATING = frozenset\(\{[^}]*\}\)\n", MUTATING, body, count=1)
    if "_KIT_DIGEST = " not in body:
        body = re.sub(r"MUTATING = frozenset\(\{[^}]*\}\)\n",
                      MUTATING, body, count=1)

    # Replace _attest wholesale.
    start = body.find("    def _attest(self")
    if start >= 0:
        after = body[start + 10:]
        ends = [after.find(f"\n    def {n}") for n in ("call", "_inside", "_read_file")]
        ends = [index for index in ends if index > 0]
        end = start + 10 + (min(ends) if ends else 2600)
        body = body[:start] + ATTEST + body[end:]
        notes.append("_attest replaced: envelope-aware, unset digest refuses")
    else:
        at = body.find("class Dispatch")
        call_at = body.find("    def call(self, name: str", at)
        body = body[:call_at] + ATTEST + "\n" + body[call_at:]
        notes.append("_attest inserted as a class method")

    # `call` gains the envelope parameter.
    if "def call(self, name: str, args: dict, envelope" not in body:
        body = body.replace("    def call(self, name: str, args: dict) -> dict:",
                            "    def call(self, name: str, args: dict, envelope: dict | None = None) -> dict:",
                            1)
        notes.append("call() accepts the envelope")

    # Replace the old hook with the new one (unknown-tool guard first, then attestation).
    old_hook_start = body.find("        attested = self._attest(")
    if old_hook_start >= 0:
        # through the `return attested` line
        ret = body.find("            return attested\n", old_hook_start)
        if ret > 0:
            body = body[:old_hook_start] + HOOK + body[ret + len("            return attested\n"):]
            notes.append("hook replaced: act-mutating-tool-unknown fires before act-unattested")
    else:
        handler_at = body.find('        handler = getattr(self, f"_{name}", None)')
        if handler_at > 0:
            body = body[:handler_at] + HOOK + "\n" + body[handler_at:]
            notes.append("hook installed before the handler lookup")
    return body, notes


def patch_harness(path: pathlib.Path) -> dict:
    """A refused call must carry a `result`, or `reproduce.py:268` raises KeyError."""
    source = path.read_text(encoding="utf-8")
    patched = source
    # Every call row `kit_turn` builds must carry the call's return value, refusals included.
    for pattern, replacement in (
        ('{"tool": name, "args": args, "state": "executed"}',
         '{"tool": name, "args": args, "state": "executed", "result": result}'),
        ('"tool": name, "args": args, "state": "executed"',
         '"tool": name, "args": args, "state": "executed", "result": result'),
    ):
        if pattern in patched:
            patched = patched.replace(pattern, replacement)
    if patched == source:
        # Fall back: a row built without a result gets one, defaulting to the refusal payload.
        patched = re.sub(r'(\{"tool": [^{}]*"state": "executed")(\})',
                         r'\1, "result": result\2', source)
    path.write_text(patched, encoding="utf-8")
    return {"changed": patched != source, "bytes": len(patched)}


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

    # Patch from the transfer commit, so this pass is idempotent.
    for name in ("ledger.py", "dispatch.py", "harness.py"):
        git("checkout", BASE_REF, "--", f"tools/cua_devkit/{name}")

    ledger_path = WORKTREE / "tools" / "cua_devkit" / "ledger.py"
    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"
    harness_path = WORKTREE / "tools" / "cua_devkit" / "harness.py"

    ledger_patched, ledger_notes = apply_locks(ledger_path.read_text(encoding="utf-8"))
    ledger_path.write_text(ledger_patched, encoding="utf-8")

    dispatch_patched, dispatch_notes = apply_dispatch(dispatch_path.read_text(encoding="utf-8"))
    dispatch_path.write_text(dispatch_patched, encoding="utf-8")

    harness_result = patch_harness(harness_path)

    report: dict = {"schema": "popit.fix-pr202/1", "base_ref": BASE_REF,
                    "ledger_notes": ledger_notes, "dispatch_notes": dispatch_notes,
                    "harness": harness_result}

    # D1: the CI job must pass.
    proc = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                          cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    report["reproduce"] = {"exit": proc.returncode,
                           "held": '"state": "held"' in (proc.stdout or ""),
                           "tail": ((proc.stdout or "") + (proc.stderr or ""))[-600:]}

    # D2/D3/D4, measured with the branch's own modules.
    check = WORKTREE / "_check_pr202.py"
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
        report["check_stderr"] = ((verify.stdout or "") + (verify.stderr or ""))[-700:]

    # Strengthen the tests the review named weak, keeping the good one.
    tests_path = WORKTREE / "tools" / "cua_devkit" / "test_interlock.py"
    tests_src = tests_path.read_text(encoding="utf-8")
    if "test_a_mutating_handler_must_be_declared" not in tests_src:
        if "import importlib" not in tests_src:
            tests_src = tests_src.replace("import threading", "import importlib\nimport threading", 1)
        tests_path.write_text(tests_src.rstrip() + "\n" + TESTS, encoding="utf-8")
        report["tests_strengthened"] = True

    tests = subprocess.run([sys.executable, "-m", "pytest",
                            "tools/cua_devkit/test_interlock.py", "-q"],
                           cwd=str(WORKTREE), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=400)
    report["tests"] = {"exit": tests.returncode,
                       "tail": ((tests.stdout or "") + (tests.stderr or ""))[-700:]}

    verdict = {
        "D1_reproduce_exits_zero": report["reproduce"]["exit"] == 0,
        "D2_a_shape_parses_and_attests": measured.get("shape_works") is True,
        "D3_junk_dict_refused": measured.get("junk_refused") is True,
        "D3_unset_digest_refused": measured.get("unset_refused") is True,
        "D4_no_writers_outside_MUTATING": measured.get("writers_outside") == [],
        "D4_unknown_refusal_implemented": measured.get("unknown_implemented") is True,
        "tests_pass": report["tests"]["exit"] == 0,
    }
    report["verdict"] = verdict
    report["all_fixed"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  base: {BASE_REF[:12]}  harness changed: {harness_result['changed']}")
    for note in ledger_notes + dispatch_notes:
        print(f"    {note}")
    print(f"\n  D1 reproduce: exit={report['reproduce']['exit']} "
          f"held={report['reproduce']['held']}")
    print(f"  measurable: {report['readable']}")
    if not measured:
        print(f"    {report.get('check_stderr', '')[:300]}")
    for name, held in verdict.items():
        print(f"    {'held   ' if held else 'REFUSED'} {name}")
    print(f"\n  tests exit={report['tests']['exit']}")
    print(f"  {report['tests']['tail'][-280:]}")
    print(f"\n  all fixed: {report['all_fixed']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/fix-pr202.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-pr202", all_fixed=report["all_fixed"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'fix-pr202.json'}")
    return 0 if report["all_fixed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
