"""Spawn N real OS processes that all append to one ledger at the same instant."""
import multiprocessing as mp
import pathlib
import sys
import time

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))

from tools.cua_devkit.ledger import Ledger  # noqa: E402

WRITERS = 8
PER_WRITER = 4


def worker(root: str, index: int, start_at: float, q) -> None:
    ledger = Ledger(root)
    # spin until the shared wall-clock second arrives so all processes contend at once
    while time.time() < start_at:
        pass
    made = []
    for n in range(PER_WRITER):
        try:
            made.append(ledger.record("act", code=f"p{index}-{n}")["digest"])
        except BaseException as error:      # noqa: BLE001
            q.put(("error", index, repr(error)))
    q.put(("ok", index, made))


def main() -> int:
    root = pathlib.Path(sys.argv[1])
    root.mkdir(parents=True, exist_ok=True)
    q = mp.Queue()
    start_at = time.time() + 1.5
    procs = [mp.Process(target=worker, args=(str(root), i, start_at, q)) for i in range(WRITERS)]
    for p in procs:
        p.start()
    for p in procs:
        p.join(120)
    out = []
    while not q.empty():
        out.append(q.get())
    errors = [row for row in out if row[0] == "error"]
    ledger = Ledger(root)
    chain = ledger.chain()
    rows = ledger.rows()
    expected = WRITERS * PER_WRITER
    print(f"processes={WRITERS} writes_each={PER_WRITER} expected_rows={expected}")
    print(f"errors={len(errors)} {errors[:3]}")
    print(f"actual_rows={chain['rows']} broken_links={len(chain['broken_links'])}")
    print(f"state={chain['state']}")
    for link in chain["broken_links"][:5]:
        print(f"  broken: {link}")
    # How many distinct predecessors did each row claim? A fork shows as many rows sharing a prev.
    from collections import Counter
    prevs = Counter(row.get("prev_digest", "") for row in rows)
    shared = {k: v for k, v in prevs.items() if v > 1}
    print(f"shared_predecessors={len(shared)} {list(shared.items())[:3]}")
    ok = (not errors) and chain["rows"] == expected and not chain["broken_links"]
    print("VERDICT:", "held" if ok else "FORKED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
