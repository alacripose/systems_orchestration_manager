"""Can a reader (`rows()`, which takes no lock) observe a torn row when the payload is large?"""
import pathlib
import shutil
import subprocess
import sys
import time

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger  # noqa: E402

WRITER = r'''
import sys, time
sys.path.insert(0, {wt!r})
from tools.cua_devkit.ledger import Ledger
ledger = Ledger({root!r})
deadline = time.time() + {sec}
n = 0
while time.time() < deadline:
    ledger.record("act", code="w%05d" % n, payload="y" * {size})
    n += 1
print("WROTE", n)
'''


def run(size: int, sec: int = 5) -> None:
    root = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch") / f"tear_{size}"
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    p = subprocess.Popen([sys.executable, "-c", WRITER.format(wt=str(WT), root=str(root),
                                                              sec=sec, size=size)],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    ledger = Ledger(root)
    tears = 0
    reads = 0
    examples = []
    end = time.time() + sec + 2
    while time.time() < end:
        rows = ledger.rows()
        reads += 1
        bad = [r for r in rows if r.get("code") == "ledger-row-unparsed"]
        if bad:
            tears += 1
            if len(examples) < 2:
                examples.append(bad[0]["detail"][:100])
    out = (p.communicate(timeout=120)[0] or "").strip().splitlines()
    final = ledger.chain()
    print(f"payload={size:>7} bytes | {reads} reads | torn={tears} | "
          f"rows={final['rows']} broken={len(final['broken_links'])} | {out[-1:]}"
          + (f" | {examples}" if examples else ""))


if __name__ == "__main__":
    for size in (600, 200_000, 4_000_000):
        run(size)
