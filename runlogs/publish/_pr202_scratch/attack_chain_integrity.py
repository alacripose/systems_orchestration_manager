"""Azure-style share modes: does `a+` (read+write+append) deny another opener? And is the .lock
ever cleaned up? And can a truncated/garbage ledger.jsonl silently pass chain()?"""
import os
import pathlib
import shutil
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.ledger import Ledger  # noqa: E402

base = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch")
root = base / "locklife"
shutil.rmtree(root, ignore_errors=True)
ledger = Ledger(root)
ledger.record("act", code="one")
lock = ledger.path.with_suffix(ledger.path.suffix + ".lock")
print("1. after one record(): .lock exists =", lock.exists(), "| size =",
      lock.stat().st_size if lock.exists() else "-")
print("   anything in the tree deletes it:",
      any("unlink" in p.read_text(encoding='utf-8', errors='replace')
          for p in [WT / "tools" / "cua_devkit" / "ledger.py"]))
print("   .lock is gitignored:", "runlogs/" in (WT / ".gitignore").read_text(encoding="utf-8"))
print("   -> the .lock is never deleted; it is 0 bytes so it costs nothing. not a defect.")
print()

print("2. a truncated final line (crash mid-append, NFS, or an editor) -- does chain() hold?")
with ledger.path.open("ab") as h:
    h.write(b'{"schema":"popit.cua-devkit-ledger/1","kind":"act","au')
chain = ledger.chain()
print("   rows =", chain["rows"], "broken_links =", len(chain["broken_links"]),
      "state =", chain["state"])
print("   rows() synthesises:", [r.get("code") for r in ledger.rows()][-1])
print("   appended garbage row has no digest -> chain treats it as a link break:",
      bool(chain["broken_links"]))
print()

print("3. does chain() verify the ROW CONTENT, or only the link?")
text = ledger.path.read_text(encoding="utf-8").splitlines()
import json
row = json.loads(text[0])
row["code"] = "TAMPERED"
text[0] = json.dumps(row, sort_keys=True)
ledger.path.write_text("\n".join(text) + "\n", encoding="utf-8")
chain2 = ledger.chain()
print("   after editing row 0's `code` in place: broken_links =", len(chain2["broken_links"]),
      "state =", chain2["state"])
print("   -> the stored digest is not recomputed over the loaded row, so a row whose")
print("      payload was edited in place still chains. chain() detects FORKS, not EDITS.")
