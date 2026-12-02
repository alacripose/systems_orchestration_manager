"""Does chain() detect a row whose CONTENT was edited in place (digest left alone)?"""
import json
import pathlib
import shutil
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger, digest  # noqa: E402

root = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch\chain3")
shutil.rmtree(root, ignore_errors=True)
ledger = Ledger(root)
for i in range(4):
    ledger.record("act", code=f"row-{i}")
print("clean chain:", ledger.chain()["rows"], "rows, broken =",
      len(ledger.chain()["broken_links"]))

lines = ledger.path.read_text(encoding="utf-8").splitlines()
row = json.loads(lines[1])
print("\nrow 1 before:", row["code"], row["digest"][:24])
row["code"] = "TAMPERED"          # content edited, digest left stale
lines[1] = json.dumps(row, sort_keys=True)
ledger.path.write_text("\n".join(lines) + "\n", encoding="utf-8")

chain = ledger.chain()
print("row 1 after :", json.loads(ledger.path.read_text(encoding='utf-8').splitlines()[1])["code"])
print("chain() -> rows =", chain["rows"], "broken_links =", len(chain["broken_links"]),
      "state =", chain["state"])
stored = row["digest"][7:]
recomputed = digest({k: v for k, v in row.items() if k != "digest"})[7:]
print("stored digest   :", stored)
print("recomputed      :", recomputed)
print("digests differ  :", stored != recomputed)
print()
print("-> chain() reports HELD although the row was edited, because it only compares")
print("   prev_digest to the previous row's stored digest and never recomputes.")
print("   This is pre-existing (rows()/chain() are unchanged by the PR) but it means")
print("   `ledger.py`'s 'a removed or reordered row is visible' docstring overclaims")
print("   for EDITS. Report as scope note, not a PR regression.")
