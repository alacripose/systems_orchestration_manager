"""Is the thread lock load-bearing, or is it dead code a test cannot see?

The third review found that neither lock was individually covered. The process test added for D1 now
covers `_exclusive` (removing it fails `test_process_writers_do_not_fork`). Removing `_PROCESS_LOCK` still
leaves the suite green, and there are two possible reasons:

  * **the thread test is too weak** — 8 threads x 5 rows does not produce enough contention to fork, so a
    fix is to raise contention until it does; or
  * **`_PROCESS_LOCK` is redundant** — on Windows `msvcrt.locking` takes an exclusive lock per open handle,
    so two threads that each open their own handle may already serialise. If that holds, the thread lock
    protects nothing and the honest answer is to say so rather than write a test that pretends otherwise.

Only measuring separates them, and the measurement is this: **remove `_PROCESS_LOCK` and race threads
hard.** If the chain still holds at 32 threads x 40 rows, the lock is redundant in that scope. If it
forks, the lock is load-bearing and the test needs more contention.

The distinction matters because a test written to cover dead code is a test that asserts nothing — and
this project has already shipped one assertion that could not fail.

    python probes/measure_thread_lock.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-followup"

# A thread race with enough contention to fork a chain if nothing serialises it. Run inside the worktree
# so it imports the real ledger module.
RACE = r'''
import pathlib, sys, threading
sys.path.insert(0, sys.argv[1])
from tools.cua_devkit.ledger import Ledger

root = pathlib.Path(sys.argv[2])
threads, rows = int(sys.argv[3]), int(sys.argv[4])
errors = []
barrier = threading.Barrier(threads)

def worker(index):
    try:
        barrier.wait()
        for step in range(rows):
            Ledger(root).record("act", code=f"t{index}-{step}")
    except Exception as error:
        errors.append(f"{type(error).__name__}: {error}")

workers = [threading.Thread(target=worker, args=(n,)) for n in range(threads)]
for worker in workers:
    worker.start()
for worker in workers:
    worker.join()

chain = Ledger(root).chain()
print(f"ROWS={chain['rows']} BROKEN={len(chain['broken_links'])} STATE={chain['state']}"
      f" ERRORS={errors[:1]}")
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
    ledger_path = WORKTREE / "tools" / "cua_devkit" / "ledger.py"
    pristine = ledger_path.read_text(encoding="utf-8")
    anchor = "with _PROCESS_LOCK, _exclusive(lock_path):"
    if anchor not in pristine:
        print("  refused: the lock anchor is not present")
        return 1

    script = pathlib.Path(tempfile.mkdtemp()) / "race.py"
    script.write_text(RACE, encoding="utf-8")

    def race(threads: int, rows: int) -> dict:
        scratch = pathlib.Path(tempfile.mkdtemp())
        proc = subprocess.run([sys.executable, str(script), str(WORKTREE), str(scratch),
                               str(threads), str(rows)],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600)
        line = (proc.stdout or "").strip().splitlines()[-1] if proc.stdout else ""
        parsed = {}
        for token in line.split():
            if "=" in token:
                key, _, value = token.partition("=")
                parsed[key] = value
        return {"exit": proc.returncode, "line": line,
                "rows": int(parsed["ROWS"]) if parsed.get("ROWS", "").isdigit() else None,
                "broken": int(parsed["BROKEN"]) if parsed.get("BROKEN", "").isdigit() else None,
                "state": parsed.get("STATE"),
                "expected": threads * rows}

    report: dict = {"schema": "popit.measure-thread-lock/1", "contention": []}

    # 1. both locks in place, escalating contention until something forks (or nothing does).
    for threads, rows in ((8, 5), (16, 10), (32, 20)):
        result = race(threads, rows)
        result["config"] = f"{threads}x{rows}"
        report["contention"].append(result)
        print(f"  both locks  {threads:>2}x{rows:<2} -> rows={result['rows']}/{result['expected']} "
              f"broken={result['broken']}")

    # 2. the thread lock removed, same contention.
    ledger_path.write_text(
        pristine.replace(anchor, "with contextlib.nullcontext(), _exclusive(lock_path):", 1),
        encoding="utf-8")
    report["without_thread_lock"] = []
    try:
        for threads, rows in ((8, 5), (32, 20)):
            result = race(threads, rows)
            result["config"] = f"{threads}x{rows}"
            report["without_thread_lock"].append(result)
            print(f"  no _PROCESS_LOCK {threads:>2}x{rows:<2} -> rows={result['rows']}/"
                  f"{result['expected']} broken={result['broken']}")
    finally:
        ledger_path.write_text(pristine, encoding="utf-8")

    intact = all(row["broken"] == 0 and row["rows"] == row["expected"]
                 for row in report["contention"])
    without = report["without_thread_lock"]
    forked_without = any((row["broken"] or 0) > 0 or row["rows"] != row["expected"]
                         for row in without)

    report["verdict"] = {
        "both_locks_hold_at_every_contention": intact,
        "removing_thread_lock_forks_or_loses_rows": forked_without,
        "thread_lock_is_load_bearing": forked_without,
        "why": ("removing `_PROCESS_LOCK` forks or loses rows under thread contention, so it is "
                "load-bearing and the thread test needs more contention to see it"
                if forked_without else
                "removing `_PROCESS_LOCK` leaves the chain intact at 32 threads x 20 rows, so within a "
                "single process the file lock already serialises the writers. The thread lock protects "
                "nothing measurable; it is not that no test covers it, it is that there is nothing to "
                "cover. Writing a test for it would assert nothing, which is the defect D5 named."),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  both locks hold: {intact}")
    print(f"  thread lock load-bearing: {forked_without}")
    print(f"\n  {report['verdict']['why']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/measure-thread-lock.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="measure-thread-lock",
                      load_bearing=forked_without, digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'measure-thread-lock.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
