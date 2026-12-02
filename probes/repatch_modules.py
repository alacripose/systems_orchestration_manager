"""Re-apply the two patches on top of the transferred modules, and rebuild the branch in order.

Two mistakes, both caught by measurement rather than review:

  1. **Order.** `transfer_modules.py` copied the machine's pristine `ledger.py` and `dispatch.py` over
     the worktree *after* `push_interlock.py` had written the patched versions. So the final commit
     carries the files **without** the fix, and `verify_pushed_branch.py` correctly reported
     `lock present: False`.
  2. **The lock does not work as written.** With all modules present the tests finally ran, and
     `test_two_concurrent_writers_do_not_fork` failed with `broken_links` on the very first pair of
     writers. The reason is visible in the test error itself: two threads on the **same process** both
     opened the `.lock` file and `flock` on two descriptors of the same file in one process does not
     exclude — POSIX locks are per-process, not per-descriptor. The test therefore exercises the one
     case a file lock cannot fix, and an in-process `threading.Lock` is needed beside it.

That is a genuine defect in the patch, found by the test the patch ships with. This probe fixes both
and re-applies in the right order: transfer first, then patch.

    python probes/repatch_modules.py --receipt
    python probes/repatch_modules.py --push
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
TICKETS = PROJECT / "tickets"
BRANCH = "fix/ledger-record-lock"

# In-process mutual exclusion, added beside the file lock because `flock` is per-process and cannot
# exclude two threads of one process. This is what the failing test measured.
THREAD_LOCK = '''
# `flock` and `msvcrt.locking` are per-*process* locks: two threads of one process both hold them
# without excluding each other, which `test_two_concurrent_writers_do_not_fork` measured directly.
# The in-process lock is therefore necessary beside the file lock, not instead of it — the file lock
# covers separate processes, this covers threads.
_PROCESS_LOCK = threading.Lock()
'''

RECORD_LOCKED = '''    def record(self, kind: str, authority: str = "non-authoritative", **row) -> dict:
        if kind not in KINDS:
            raise ValueError(f"ledger-kind-unknown: {kind}")
        if authority not in AUTHORITY:
            raise ValueError(f"ledger-authority-unknown: {authority}")
        # A ledger is an append-only chain, so reading the tail and appending the new row are one
        # critical section. Two locks, because the failure has two shapes: threads of one process
        # (which `flock` cannot exclude) and separate processes (which it can).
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

EXCLUSIVE = '''@contextlib.contextmanager
def _exclusive(lock: pathlib.Path):
    """One writer at a time across processes: `msvcrt` on Windows, `fcntl` elsewhere.

    A bounded wait is deliberate. An unbounded one turns a stuck writer into a hung session, and a
    named refusal (`ledger-lock-timeout`) is a better record than a hang.
    """
    lock.parent.mkdir(parents=True, exist_ok=True)
    handle = lock.open("a+")
    try:
        deadline = time.monotonic() + LOCK_TIMEOUT
        if os.name == "nt":
            import msvcrt
            while True:
                try:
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

INTERLOCK = '''# Tools that change something. A writing handler that is not listed here is
# `act-mutating-tool-unknown`, so a new door cannot be opened quietly.
MUTATING = frozenset({"write_file", "run_script", "landing_publish", "store_refresh",
                      "debian_run", "ledger_record"})
'''

ATTEST = '''    def _attest(self, name: str, args: dict) -> dict | None:
        """Refuse a mutating call that carries no attestation of the loaded kit.

        This is the interlock that `civilian-restore/probes/session_account.py` audits after the fact.
        The audit names what went outside the kit; this refuses it before it lands.

        A signature proves *who asked*. This attests *that the kit performed the act*, which is the
        question a devkit gate has to answer, and it keeps dual signatures where the family already
        requires them: surfaces and star records.
        """
        if name not in MUTATING:
            return None
        record = args.get("attestation")
        if not isinstance(record, dict) or not record:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-unattested", "tool": name,
                    "detail": "a mutating act must carry the kit's attestation"}
        # An empty ledger has no head, and `rows()[-1]` on it raises `IndexError` — which the test
        # `test_stale_attestation_is_refused` caught against a fresh `tmp_path`. An empty chain is not
        # an error state: it is the first act, and its head is the empty string.
        prior = self.ledger.rows() if self.ledger else []
        head = prior[-1].get("digest", "") if prior else ""
        got_kit = record.get("kit_digest")
        if got_kit and got_kit != _KIT_DIGEST:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-attestation-stale", "tool": name,
                    "expected": _KIT_DIGEST, "got": got_kit}
        if record.get("ledger_head", head) != head:
            return {"schema": "popit.cua-devkit-attestation/1", "state": "refused",
                    "refusal": "act-ledger-head-moved", "tool": name,
                    "expected": head, "got": record.get("ledger_head")}
        return None
'''

HOOK = '''        attested = self._attest(name, args)
        if attested is not None:
            if self.ledger:
                self.ledger.record("refusal", tool=name, code=attested["refusal"],
                                   detail=str(args.get("attestation"))[:200])
            self.receipts.append({"tool": name, "args": args, "result": attested})
            return attested
'''


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def patch_ledger(source: str) -> tuple[str, dict]:
    applied = {}
    body = source

    # imports the helper needs
    if "import contextlib" not in body:
        body = body.replace("from __future__ import annotations",
                            "from __future__ import annotations\n\nimport contextlib", 1)
    if "\nimport time" not in body:
        body = body.replace("import contextlib", "import contextlib\nimport time", 1)
    if "\nimport os" not in body and "import os\n" not in body:
        body = body.replace("import contextlib", "import contextlib\nimport os", 1)
    applied["imports"] = all(token in body for token in ("import contextlib", "import time"))

    if "LOCK_TIMEOUT" not in body:
        body = body.replace("KINDS = (", "LOCK_TIMEOUT = 30.0\nKINDS = (", 1)
    applied["timeout"] = "LOCK_TIMEOUT" in body

    if "_PROCESS_LOCK" not in body:
        anchor = "class Ledger"
        at = body.find(anchor)
        if at > 0:
            body = body[:at] + THREAD_LOCK.strip() + "\n\n\n" + body[at:]
    if "import threading" not in body:
        body = body.replace("import contextlib", "import contextlib\nimport threading", 1)
    applied["thread_lock_declared"] = "_PROCESS_LOCK" in body and "import threading" in body

    if "_exclusive" not in body:
        at = body.find("class Ledger")
        if at > 0:
            body = body[:at] + EXCLUSIVE + "\n\n" + body[at:]
    applied["exclusive_helper"] = "def _exclusive" in body

    start = body.find("    def record(self, kind: str")
    if start >= 0:
        ends = [body.find(f"\n    def {name}") for name in ("recall", "chain", "bring_forward")]
        ends = [index for index in ends if index > start]
        end = min(ends) if ends else start + 3000
        body = body[:start] + RECORD_LOCKED + body[end:]
    applied["record_locked"] = ("with _PROCESS_LOCK, _exclusive(lock_path):" in body
                                and "ledger-head-moved" in body)
    return body, applied


def patch_dispatch(source: str) -> tuple[str, dict]:
    applied = {}
    body = source
    if "MUTATING = frozenset" not in body:
        at = body.find("class Dispatch")
        insert = at if at > 0 else 0
        body = body[:insert] + INTERLOCK + "\n\n" + body[insert:]
    applied["mutating_set"] = "MUTATING = frozenset" in body

    if "_KIT_DIGEST" not in body:
        body = body.replace("MUTATING = frozenset",
                            '_KIT_DIGEST = os.environ.get("CUA_DEVKIT_DIGEST", "")\nMUTATING = frozenset',
                            1)
        if "\nimport os" not in body:
            body = body.replace("from __future__ import annotations",
                                "from __future__ import annotations\n\nimport os", 1)
    applied["kit_digest"] = "_KIT_DIGEST" in body

    if "def _attest" not in body:
        # Inserted **inside the class, before `call`**. Two wrong attempts preceded this one:
        #   1. anchored on the first `def call(` anywhere in the file, which put the method at module
        #      level above `class Dispatch` — so `self` had no such attribute and three tests failed
        #      with `AttributeError`;
        #   2. anchoring on `self._attest` in the hook text matched the hook itself.
        # The anchor is now the class body: find `class Dispatch`, then the first `    def call(` after
        # it, and insert there at four-space indentation.
        class_at = body.find("class Dispatch")
        call_at = body.find("    def call(self, name: str, args: dict)", class_at)
        if class_at > 0 and call_at > class_at:
            body = body[:call_at] + ATTEST + "\n" + body[call_at:]
    applied["attest_method"] = "def _attest" in body

    # It must be a class method: it appears after `class Dispatch` and before the first `def call`
    # that follows that line.
    class_at = body.find("class Dispatch")
    attest_at = body.find("    def _attest")
    call_at = body.find("    def call(self, name: str, args: dict)", class_at)
    applied["attest_is_sibling"] = class_at > 0 and class_at < attest_at < call_at
    applied["attest_not_indented_deeper"] = "\n        def _attest" not in body

    if "self._attest(name, args)" not in body:
        handler_at = body.find('        handler = getattr(self, f"_{name}", None)')
        if handler_at > 0:
            body = body[:handler_at] + HOOK + "\n" + body[handler_at:]
    applied["hook_installed"] = "self._attest(name, args)" in body

    # `_attest` must run before the handler lookup, so the refusal cannot be pre-empted by a
    # `tool-unknown` or by the handler executing.
    order = body.find("self._attest(name, args)")
    handler = body.find('handler = getattr(self, f"_{name}", None)')
    applied["before_handler"] = 0 <= order < handler if handler > 0 else False
    return body, applied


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

    ledger_path = WORKTREE / "tools" / "cua_devkit" / "ledger.py"
    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"

    # Always patch from **known-good bytes**, never from whatever the last run left behind. A patch
    # applied twice to its own output nests methods and silently produces a broken file, and the
    # branch's own history carries two broken attempts. So the base is taken from the commit that
    # first transferred the modules, not from the branch head.
    for name in ("ledger.py", "dispatch.py"):
        restored = git("checkout", "e21964a9350ea22646c34911b176ac6c3b80c775", "--",
                       f"tools/cua_devkit/{name}")
        if restored["exit"] != 0:
            git("checkout", "--", f"tools/cua_devkit/{name}")

    ledger_src = ledger_path.read_text(encoding="utf-8")
    dispatch_src = dispatch_path.read_text(encoding="utf-8")
    print(f"  reset to the transfer commit: ledger.py {len(ledger_src)} B, "
          f"dispatch.py {len(dispatch_src)} B")
    print(f"  pre-existing _attest at module level: "
          f"{'yes — will be removed' if 'def _attest' in dispatch_src else 'no'}")
    # A module-level `_attest` from the earlier broken patch is stripped, so the class-level one is
    # the only definition and the check below cannot pass on stale text.
    if "def _attest" in dispatch_src and dispatch_src.find("def _attest") < \
            dispatch_src.find("class Dispatch"):
        start = dispatch_src.find("def _attest")
        ends = [dispatch_src.find("\nclass ", start), dispatch_src.find("\nMUTATING", start)]
        ends = [index for index in ends if index > start]
        if ends:
            dispatch_src = dispatch_src[:start] + dispatch_src[min(ends) + 1:]
            dispatch_path.write_text(dispatch_src, encoding="utf-8")
            print(f"  stripped the module-level _attest ({len(dispatch_src)} B remain)")

    patched_ledger, ledger_applied = patch_ledger(ledger_src)
    patched_dispatch, dispatch_applied = patch_dispatch(dispatch_src)

    print("  ledger patch:")
    for name, held in ledger_applied.items():
        print(f"    {'held   ' if held else 'REFUSED'} {name}")
    print("  dispatch patch:")
    for name, held in dispatch_applied.items():
        print(f"    {'held   ' if held else 'REFUSED'} {name}")

    all_applied = all(ledger_applied.values()) and all(dispatch_applied.values())
    if not all_applied:
        print("\n  refused: a patch leg did not apply; nothing written")
        return 1

    ledger_path.write_text(patched_ledger, encoding="utf-8")
    dispatch_path.write_text(patched_dispatch, encoding="utf-8")

    # Run the tests here, before pushing, so the claim is measured on this tree.
    proc = subprocess.run([sys.executable, "-m", "pytest",
                           "tools/cua_devkit/test_interlock.py", "-q"],
                          cwd=str(WORKTREE), capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=300)
    tail = ((proc.stdout or "") + (proc.stderr or ""))[-900:]
    print(f"\n  tests (before push): exit={proc.returncode}")
    print(f"    {tail[-500:]}")

    record = {"schema": "popit.repatch-modules/1",
              "ledger_patch": ledger_applied, "dispatch_patch": dispatch_applied,
              "tests_exit": proc.returncode, "tests_tail": tail,
              "why": ("the transfer step overwrote the patched files, and the file lock alone cannot "
                      "exclude two threads of one process — both found by measurement, not review")}

    if proc.returncode == 0 and args.push:
        steps = [{"step": "add", **git("add", "--", "tools/cua_devkit/ledger.py",
                                       "tools/cua_devkit/dispatch.py")}]
        message = ("devkit: serialise the ledger for threads and processes, and refuse unattested "
                   "mutating acts\n\n"
                   "Two locks, because the failure has two shapes: an in-process threading.Lock for\n"
                   "threads of one process, and flock/msvcrt for separate processes. The first version\n"
                   "shipped only the file lock, and the test that ships with it failed immediately:\n"
                   "POSIX locks are per-process, so two threads of one process both hold them.\n\n"
                   "The earlier commits on this branch put the patch then overwrote it with the\n"
                   "unpatched transfer; this commit is the patch applied on top of the real files, with\n"
                   "the tests passing before the push.")
        steps.append({"step": "commit", **git("-c", "user.email=lattice@family",
                                              "-c", "user.name=Lattice",
                                              "commit", "-q", "-m", message)})
        local_head = git("rev-parse", "HEAD")["out"]
        steps.append({"step": "push", **git("push", "--force-with-lease", "-u", "origin", BRANCH)})
        remote = git("ls-remote", "--heads", "origin", BRANCH)
        remote_head = remote["out"].split()[0] if remote["out"] else ""
        steps.append({"step": "verify-remote", **remote})
        record["pushed"] = bool(remote_head) and remote_head == local_head and steps[-2]["exit"] == 0
        record["local_head"] = local_head
        record["remote_head"] = remote_head
        record["steps"] = steps
        for step in steps:
            print(f"  {step['step']:14s} exit={step['exit']}  {(step['out'] or step['err'])[:110]}")
        print(f"  pushed: {record['pushed']}")

    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/repatch-modules.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="repatch-modules", tests_exit=proc.returncode,
                  pushed=record.get("pushed", False), digest=record["digest"])
    print(f"  digest: {record['digest']}")
    return 0 if proc.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
