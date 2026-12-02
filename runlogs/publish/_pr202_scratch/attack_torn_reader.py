"""Is a non-locked reader (`rows()`, `chain()`, `recall()`) able to see a torn row?

`record()` holds the lock; `rows()` and `chain()` do not. A reader that lands mid-append either
sees a partial line (which `rows()` turns into a synthetic `ledger-row-unparsed` row) or misses rows.
"""
import pathlib
import subprocess
import sys
import time

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger  # noqa: E402

WRITER = """
import sys, time
sys.path.insert(0, {wt!r})
from tools.cua_devkit.ledger import Ledger
ledger = Ledger({root!r})
deadline = time.time() + {seconds}
n = 0
while time.time() < deadline:
    ledger.record("act", code="w%05d" % n, payload="x" * 600)
    n += 1
print("WROTE", n)
"""


def main() -> int:
    import shutil
    root = pathlib.Path(sys.argv[1])
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    seconds = 6
    script = WRITER.format(wt=str(WT), root=str(root), seconds=seconds)
    writer = subprocess.Popen([sys.executable, "-c", script], stdout=subprocess.PIPE, text=True)
    ledger = Ledger(root)
    unparsed = 0
    reads = 0
    tears = []
    t_end = time.time() + seconds + 1
    while time.time() < t_end:
        rows = ledger.rows()
        reads += 1
        bad = [r for r in rows if r.get("code") == "ledger-row-unparsed"]
        if bad:
            unparsed += 1
            if len(tears) < 3:
                tears.append(bad[0]["detail"][:120])
        chain = ledger.chain()
        if chain["broken_links"]:
            if len(tears) < 6:
                tears.append(("broken_links", chain["broken_links"][:1]))
    out = writer.stdout.read() if writer.stdout else ""
    writer.wait()
    final = ledger.chain()
    print(f"writer: {out.strip()}")
    print(f"reads={reads} reads_that_observed_a_torn_row={unparsed}")
    print(f"final rows={final['rows']} broken_links={len(final['broken_links'])} state={final['state']}")
    for tear in tears[:6]:
        print("   TEAR:", tear)
    return 0 if not unparsed else 1


if __name__ == "__main__":
    raise SystemExit(main())
