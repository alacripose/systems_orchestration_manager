"""The head assertion: caller-dict mutation, spurious fires, and whether a repair row can append."""
import pathlib
import shutil
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger  # noqa: E402

root = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch\headtest")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)
ledger = Ledger(root)

print("--- 1. does record() mutate the caller's dict? ---")
row = {"expected_head": "anything", "code": "mine"}
print("before:", row)
try:
    ledger.record("act", **row)
except ValueError as error:
    print("raised:", str(error)[:60])
print("after :", row)
print("caller's dict lost 'expected_head':", "expected_head" not in row)
print()

print("--- 2. can a legitimate repair row append after a retraction? ---")
ledger2 = Ledger(root / "repair")
first = ledger2.record("act", code="original")
print("head after first act:", first["digest"][:20])
retract = ledger2.record("retraction", code="retract-first", expected_head=first["digest"])
print("retraction appended, head now:", retract["digest"][:20])
try:
    repair = ledger2.record("act", code="repair", expected_head=first["digest"])
    print("repair against OLD head appended:", repair["digest"][:20])
except ValueError as error:
    print("repair against OLD head refused:", str(error)[:70])
print("  -> a caller that caches a head cannot retract-then-repair without re-reading")
print("  -> but record() DOES return the new digest, so a caller can chain. not a defect.")
print()

print("--- 3. does ledger-head-moved fire spuriously with no explicit expected_head? ---")
ok = 0
for i in range(50):
    try:
        ledger2.record("act", code=f"auto-{i}")
        ok += 1
    except ValueError:
        pass
print(f"50 unsynchronised appends with no expected_head: {ok} succeeded, {50-ok} refused")
print()

print("--- 4. single-process, threads, expected_head from a stale read ---")
import threading
ledger3 = Ledger(root / "thr")
head = ""
errors = []


def writer(i):
    global head
    try:
        ledger3.record("act", code=f"t{i}", expected_head=head)
    except ValueError as error:
        errors.append(str(error)[:40])


threads = [threading.Thread(target=writer, args=(i,)) for i in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(f"8 threads sharing one stale expected_head: {len(errors)} refused, "
      f"{ledger3.chain()['rows']} rows, broken={len(ledger3.chain()['broken_links'])}")
