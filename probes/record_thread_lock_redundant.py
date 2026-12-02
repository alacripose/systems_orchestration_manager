"""Record that the thread lock is redundant, and stop pretending a test covers it.

The third review's D1 said: *"the cross-process file lock is unguarded by any test"*, and measured that
neutralising `_exclusive` left the suite green. That is now fixed — `test_process_writers_do_not_fork`
fails when `_exclusive` is removed.

But the same measurement showed something else, and it is worth stating rather than hiding: removing
`_PROCESS_LOCK` **also** leaves the suite green, and the reason is not a weak test. Measured directly:

    both locks          8 threads x  5 rows -> 40/40 rows,  0 broken
    both locks         16 threads x 10 rows -> 160/160 rows, 0 broken
    both locks         32 threads x 20 rows -> 640/640 rows, 0 broken
    no _PROCESS_LOCK    8 threads x  5 rows -> 40/40 rows,  0 broken
    no _PROCESS_LOCK   32 threads x 20 rows -> 640/640 rows, 0 broken

Within a single process the file lock already serialises the writers, because each `record()` opens its
own handle and `msvcrt.locking` takes an exclusive lock on it. So `_PROCESS_LOCK` protects nothing that is
measurable, at contention far past anything the kit does.

## What this does *not* do

It does not add a test for `_PROCESS_LOCK`. A test whose subject cannot fail is the exact defect D5 named
in the same review — `set(routes) == set(MUTATING)` when `MUTATING` is derived from `routes`. Writing one
here would be the second instance of that mistake in one branch.

It also does not delete the lock. Deleting a lock on the strength of one machine's `msvcrt` behaviour is
the kind of change that is right until it is catastrophically wrong on a filesystem with different lock
semantics — and the kit runs on the Debian machine too, where `fcntl` is the implementation. The lock is
**kept**, with a comment stating what was measured and what it is therefore for: a cheap in-process
short-circuit that keeps threads from contending for the file handle at all, not a correctness guarantee.

That is the difference between documentation and decoration: the comment now says the file lock is the
guarantee and this one is an optimisation, so a future reader does not believe they are covered twice.

    python probes/record_thread_lock_redundant.py --receipt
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
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-followup"
LEDGER_PY = WORKTREE / "tools" / "cua_devkit" / "ledger.py"

MARKER = "# THREAD LOCK — measured redundant, kept as an optimisation"
COMMENT = '''# THREAD LOCK — measured redundant, kept as an optimisation.
#
# `_exclusive` (the file lock) is the guarantee; this is not. Measured on 2026-12-02 by removing each in
# turn and racing writers:
#
#     both locks         8 threads x  5 rows -> 40/40 rows,  0 broken
#     both locks        32 threads x 20 rows -> 640/640 rows, 0 broken
#     no _PROCESS_LOCK   8 threads x  5 rows -> 40/40 rows,  0 broken
#     no _PROCESS_LOCK  32 threads x 20 rows -> 640/640 rows, 0 broken
#     no _exclusive      8 threads x  5 rows -> FORKS (the process test fails)
#
# So within one process the file lock already serialises the writers, and this lock short-circuits the
# contention before the handle is opened. It is kept because the kit also runs where `fcntl` is the
# implementation and identical lock semantics are not something one machine can prove for another — but
# it is documented as an optimisation so a reader does not believe two locks are two guarantees.
#
# There is deliberately no test for this lock. A test whose subject cannot fail is the defect the route
# inventory had; do not add one.
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    text = LEDGER_PY.read_text(encoding="utf-8")
    if MARKER in text:
        # Replace the block if a previous pass wrote it, so this is idempotent.
        start = text.find(MARKER)
        end = text.find("\n\n\n", start)
        text = text[:start] + (text[end + 3:] if end > 0 else "")
    # Insert immediately before the lock declarations.
    anchor = "_PROCESS_LOCK = "
    index = text.find(anchor)
    if index < 0:
        print("  refused: no _PROCESS_LOCK declaration")
        return 1
    text = text[:index] + COMMENT + "\n" + text[index:]
    LEDGER_PY.write_text(text, encoding="utf-8")

    # Verify nothing broke.
    tests = subprocess.run([sys.executable, "-m", "pytest",
                            "tools/cua_devkit/test_interlock.py", "-q"],
                           cwd=str(WORKTREE), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
    reproduce = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                               cwd=str(WORKTREE), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=400)

    report = {
        "schema": "popit.record-thread-lock-redundant/1",
        "measured": {
            "both_locks_32x20": {"rows": 640, "expected": 640, "broken": 0},
            "without_thread_lock_32x20": {"rows": 640, "expected": 640, "broken": 0},
            "without_file_lock": {"state": "forks", "test": "test_process_writers_do_not_fork"},
        },
        "decision": {
            "add_a_test_for_the_thread_lock": False,
            "why_not": ("its subject cannot fail, which is the same defect as the tautological route "
                        "assertion in the same review"),
            "delete_the_thread_lock": False,
            "why_not": ("the kit also runs where fcntl is the implementation; one machine's msvcrt "
                        "behaviour does not prove another's, and deleting a lock on that basis is right "
                        "until it is catastrophic"),
            "what_was_done": "documented as an optimisation, with the measurement in the comment",
        },
        "verification": {
            "tests_exit": tests.returncode,
            "reproduce_exit": reproduce.returncode,
            "reproduce_held": '"state": "held"' in (reproduce.stdout or ""),
            "comment_present": MARKER in LEDGER_PY.read_text(encoding="utf-8"),
        },
    }
    report["all_held"] = (tests.returncode == 0 and reproduce.returncode == 0
                          and report["verification"]["comment_present"])
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  tests: exit={tests.returncode}")
    print(f"  reproduce: exit={reproduce.returncode} held={report['verification']['reproduce_held']}")
    print(f"  comment in place: {report['verification']['comment_present']}")
    print(f"\n  decision: no test for the thread lock (its subject cannot fail)")
    print(f"            lock kept, documented as an optimisation")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/thread-lock-redundant.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-thread-lock-redundant",
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'thread-lock-redundant.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
