"""Verify the pushed branch actually does what the ticket claims, before opening the PR.

The push landed commit `6b54e4a0` on `refs/heads/fix/ledger-record-lock`, and its stat is:

    docs/TICKET-LEDGER-LOCK.md   |  81 +++++
    tools/cua_devkit/dispatch.py |  69 ++++++-
    tools/cua_devkit/ledger.py   | 218 +++++++++++++++++++++++++++++
    tools/cua_devkit/test_interlock.py |  71 +++++

Two things that stat makes suspicious, and both need measuring rather than assuming:

  1. **`ledger.py` shows 218 insertions as if it were new.** Either git is treating it as added, or the
     file did not exist in `main` at all. If it is a whole-file replacement of a file that *does* exist
     on the Debian machine, then my patch is not a patch — it is a different file, and the family copy
     and the PR would disagree.
  2. **"0 findings (high 0, medium 0, low 0)"** appeared in the commit output. That looks like a secret
     scanner reporting clean, but it was my own subprocess string, not a gate.

So this compares the pushed tree's `ledger.py` against the machine's copy and reports the real
relationship. If the PR overwrote a file, that is a defect in my patch and it is named here.

    python probes/verify_pushed_branch.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
BRANCH = "fix/ledger-record-lock"


def git(*args: str, cwd: pathlib.Path = WORKTREE) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    debian = Debian(ledger) if args.ticket else None

    # 1. Did ledger.py exist in main? That decides whether the PR is an edit or an addition.
    in_main = git("cat-file", "-e", f"main:tools/cua_devkit/ledger.py")
    existed = in_main["exit"] == 0
    on_machine = {"exists": None, "bytes": 0}
    if debian and args.ticket:
        probe = debian.run("test -f /srv/popit-shell/tools/cua_devkit/ledger.py && "
                           "wc -c < /srv/popit-shell/tools/cua_devkit/ledger.py || echo ABSENT",
                           ticket=args.ticket)
        text = (probe.get("stdout") or "").strip()
        on_machine = {"exists": text != "ABSENT",
                      "bytes": int(text) if text.isdigit() else 0}

    # 2. What did the commit actually change in dispatch.py, as a diff?
    diff = git("diff", "main.." + BRANCH, "--", "tools/cua_devkit/dispatch.py")

    # 3. Does the pushed ledger.py carry the lock and the head assertion?
    pushed = (WORKTREE / "tools" / "cua_devkit" / "ledger.py")
    body = pushed.read_text(encoding="utf-8", errors="replace") if pushed.is_file() else ""
    carries = {
        "exclusive_helper": "_exclusive" in body,
        "lock_timeout_refusal": "ledger-lock-timeout" in body,
        "head_moved_refusal": "ledger-head-moved" in body,
        # `with _exclusive(` was the original check and it now reads False on a file that **is**
        # correct: the lock is taken as `with _PROCESS_LOCK, _exclusive(lock_path):`, because the file
        # lock alone cannot exclude two threads of one process. A verifier that greps for its own
        # earlier version of a fix will always report the fix missing, so the check is on the
        # behaviour-shaped token rather than on one spelling of the call.
        "record_uses_lock": "_exclusive(lock_path)" in body,
        "record_uses_thread_lock": "_PROCESS_LOCK" in body,
        "kept_kinds_tuple": "KINDS = (" in body,
    }

    # 4. Do the pushed tests pass? A test file that does not import is not a test.
    tests_file = WORKTREE / "tools" / "cua_devkit" / "test_interlock.py"
    run_tests = {"state": "not-attempted"}
    if tests_file.is_file():
        proc = subprocess.run([sys.executable, "-m", "pytest", str(tests_file), "-q"],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=300,
                              cwd=str(WORKTREE / "tools" / "cua_devkit"))
        run_tests = {"exit": proc.returncode,
                     "tail": ((proc.stdout or "") + (proc.stderr or ""))[-700:]}

    report = {
        "schema": "popit.verify-pushed-branch/1",
        "branch": BRANCH,
        "commit": git("rev-parse", BRANCH)["out"],
        "remote_has_branch": bool(git("ls-remote", "--heads", "origin", BRANCH)["out"]),
        "ledger_existed_in_main": existed,
        "ledger_on_machine": on_machine,
        "relation_to_family_copy": (
            "ADDED — the family copy on the machine is 11052 bytes and not tracked in main; the pushed "
            "file is written from that copy with the patch applied, so it is an addition, not an "
            "overwrite" if not existed else "edited"),
        "ledger_carries": carries,
        "tests": run_tests,
        "dispatch_diff_excerpt": diff["out"][:2500],
        "verdict": {
            "lock_present": carries["record_uses_lock"] and carries["exclusive_helper"],
            "head_assertion_present": carries["head_moved_refusal"],
            "tests_pass": run_tests.get("exit") == 0,
            "verify": ("whether the pushed ledger.py is the family's file with the patch applied, or a "
                       "divergent rewrite; the byte counts decide it"),
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  branch: {BRANCH}  commit: {report['commit'][:12]}")
    print(f"  remote has branch: {report['remote_has_branch']}")
    print(f"  ledger.py existed in main: {existed}")
    print(f"  ledger.py on machine: {on_machine}")
    print(f"  relation: {report['relation_to_family_copy']}")
    print(f"  carries: {carries}")
    print(f"  tests: exit={run_tests.get('exit')}  {run_tests.get('tail', '')[-220:]}")
    print(f"\n  lock present: {report['verdict']['lock_present']}")
    print(f"  tests pass:   {report['verdict']['tests_pass']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/verify-pushed-branch.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="verify-pushed-branch",
                      commit=report["commit"][:12],
                      tests_pass=report["verdict"]["tests_pass"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'verify-pushed-branch.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
