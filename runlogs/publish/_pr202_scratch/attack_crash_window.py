"""1. Does a process killed while holding the lock strand the next writer?
2. Does a long hold actually raise ledger-lock-timeout, or hang?"""
import pathlib
import subprocess
import sys
import textwrap
import time

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger  # noqa: E402


def child_hold(root: str, mode: str) -> None:
    """Hold the lock, then either hang forever or exit by signal."""
    sys.path.insert(0, str(WT))
    import tools.cua_devkit.ledger as mod
    mod.LOCK_TIMEOUT = 5.0
    ledger = mod.Ledger(root)
    lock = ledger.path.with_suffix(ledger.path.suffix + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    if mode == "kill":
        with mod._exclusive(lock):
            print("HELD", flush=True)
            time.sleep(120)  # parent kills us here
        return
    with mod._exclusive(lock):
        time.sleep(120)


def run(mode: str, root: pathlib.Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    script = textwrap.dedent(f"""
        import sys, time
        sys.path.insert(0, {str(WT)!r})
        import tools.cua_devkit.ledger as mod
        mod.LOCK_TIMEOUT = 5.0
        ledger = mod.Ledger({str(root)!r})
        lock = ledger.path.with_suffix(ledger.path.suffix + ".lock")
        lock.parent.mkdir(parents=True, exist_ok=True)
        with mod._exclusive(lock):
            print("HELD", flush=True)
            time.sleep(120)
    """)
    holder = subprocess.Popen([sys.executable, "-c", script], stdout=subprocess.PIPE, text=True)
    assert holder.stdout is not None
    line = holder.stdout.readline().strip()
    print(f"[{mode}] holder says: {line!r}")
    if mode == "kill":
        holder.kill()          # TerminateProcess: no cleanup path runs
        holder.wait()
        print(f"[{mode}] holder killed (exit={holder.returncode}); now the next writer:")
        start = time.monotonic()
        ledger = Ledger(root)
        try:
            ledger.record("act", code="after-kill")
            print(f"[{mode}] next writer appended in {time.monotonic()-start:.2f}s -> no stranded lock")
        except BaseException as error:
            print(f"[{mode}] next writer failed after {time.monotonic()-start:.2f}s: {error!r}")
    else:
        sys.path.insert(0, str(WT))
        import tools.cua_devkit.ledger as mod
        mod.LOCK_TIMEOUT = 2.0
        start = time.monotonic()
        try:
            Ledger(root).record("act", code="blocked")
            print(f"[{mode}] unexpected success after {time.monotonic()-start:.2f}s")
        except BaseException as error:
            print(f"[{mode}] after {time.monotonic()-start:.2f}s raised {type(error).__name__}: {error}")
        holder.kill()
        holder.wait()


if __name__ == "__main__":
    base = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
    run("kill", base / "crash")
    print()
    run("timeout", base / "tout")
