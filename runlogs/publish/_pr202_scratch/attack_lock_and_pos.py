"""Does exclusion survive a non-empty .lock file? (a+ opens at EOF, so the lock byte moves.)"""
import pathlib
import shutil
import subprocess
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
CHILD = r'''
import sys, time, pathlib
sys.path.insert(0, {wt!r})
import tools.cua_devkit.ledger as mod
mod.LOCK_TIMEOUT = 30.0
lock = pathlib.Path({lock!r})
stamp = lock.parent / "stamp.txt"
end = time.time() + {sec}
me = sys.argv[1]
overlaps = 0
tries = 0
while time.time() < end:
    try:
        with mod._exclusive(lock):
            tries += 1
            stamp.write_text(me)
            time.sleep(0.0015)
            if stamp.read_text() != me:
                overlaps += 1
    except ValueError as error:
        print("TIMEOUT", me, error, flush=True)
        sys.exit(2)
print("RESULT", me, "tries=%d overlaps=%d" % (tries, overlaps), flush=True)
'''


def run(label: str, prefill: int, holders: int = 3, sec: float = 3) -> None:
    base = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
    root = base / f"lockfile_{prefill}_{holders}"
    shutil.rmtree(root, ignore_errors=True)
    lock = root / "runlogs" / "cua-devkit" / "ledger.jsonl.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_bytes(b"x" * prefill)
    size_before = lock.stat().st_size

    procs = [subprocess.Popen(
        [sys.executable, "-c", CHILD.format(wt=str(WT), lock=str(lock), sec=sec), f"P{i}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        cwd=str(base)) for i in range(holders)]
    outs = [p.communicate(timeout=180)[0].strip() for p in procs]
    overlaps = tries = 0
    printout = []
    for out in outs:
        for line in out.splitlines():
            if line.startswith("RESULT"):
                parts = dict(p.split("=") for p in line.split()[2:])
                tries += int(parts["tries"])
                overlaps += int(parts["overlaps"])
            elif line.strip():
                printout.append(line[:150])
    for line in printout[:4]:
        print("   child:", line)
    print(f"{label}: .lock {size_before} -> {lock.stat().st_size} bytes, "
          f"{holders} procs, {tries} acquisitions, overlaps={overlaps} "
          f"-> {'EXCLUDES' if overlaps == 0 else 'BROKEN'}")


if __name__ == "__main__":
    run("empty .lock", 0)
    run("10-byte .lock", 10)
    run("5000-byte .lock", 5000)
    run("empty .lock, 6 procs", 0, holders=6)
