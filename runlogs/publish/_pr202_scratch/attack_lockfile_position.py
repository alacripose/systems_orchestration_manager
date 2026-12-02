"""Windows `msvcrt.locking(fd, LK_NBLCK, 1)` locks a byte range at the CURRENT position.
`_exclusive` opens the lock file `"a+"` and never seeks before locking. Where does the lock land,
and does a non-empty lock file move it far enough to stop exclusion?
"""
import importlib.util
import pathlib
import shutil
import subprocess
import sys
import time

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger  # noqa: E402


def positions(lock: pathlib.Path) -> None:
    for mode in ("a+", "r+", "w+"):
        try:
            h = open(lock, mode)
            print(f"   open({mode!r}) on {lock.stat().st_size}-byte file -> tell()={h.tell()}")
            h.close()
        except OSError as error:
            print(f"   open({mode!r}) failed: {error}")


def contend(lock: pathlib.Path, seconds: float = 4.0) -> dict:
    """N processes each take the lock and hold while counting how many are inside at once."""
    holder = """
import sys, time
sys.path.insert(0, {wt!r})
import tools.cua_devkit.ledger as mod
mod.LOCK_TIMEOUT = 30.0
lock = __import__('pathlib').Path({lock!r})
inside = 0
peak = 0
deadline = time.time() + {sec}
with mod._exclusive(lock):
    pass
# contention probe: try to acquire repeatedly and hold briefly
end = time.time() + {sec}
while time.time() < end:
    with mod._exclusive(lock):
        stamp = __import__('pathlib').Path(str(lock) + '.stamp')
        other = stamp.read_text() if stamp.exists() else ''
        now = time.time()
        stamp.write_text(str(now) + '|' + sys.argv[1])
        time.sleep(0.002)
        other2 = stamp.read_text()
        if other2 != str(now) + '|' + sys.argv[1]:
            print('OVERLAP', sys.argv[1], other2)
print('done', sys.argv[1])
"""
    procs = [subprocess.Popen([sys.executable, "-c", holder.format(wt=str(WT), lock=str(lock),
                                                                   sec=seconds)],  # noqa: E501
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                              args_suffix=[]) for _ in range(1)]
    return {}


if __name__ == "__main__":
    base = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
    for label, prefill in (("empty .lock", 0), ("10-byte .lock", 10), ("5000-byte .lock", 5000)):
        root = base / ("lockpos_" + label.split()[0].replace("-", "_"))
        shutil.rmtree(root, ignore_errors=True)
        ledger = Ledger(root)
        lock = ledger.path.with_suffix(ledger.path.suffix + ".lock")
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.write_bytes(b"x" * prefill)
        print(f"--- {label} ---")
        positions(lock)
