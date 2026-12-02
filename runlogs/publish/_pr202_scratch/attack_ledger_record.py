"""ledger_record: does the attestation dict get written into the chain, and does read_file grow it?"""
import pathlib
import shutil
import sys

WT = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\popit-shell-worktree")
sys.path.insert(0, str(WT))
from tools.cua_devkit.dispatch import Dispatch  # noqa: E402
from tools.cua_devkit.ledger import Ledger  # noqa: E402

root = pathlib.Path(r"F:\Documents\systems_orchestration_manager\runlogs\publish\_pr202_scratch\lrtest")
shutil.rmtree(root, ignore_errors=True)
root.mkdir(parents=True)
dispatch = Dispatch(root, Ledger(root))

# A forged-but-accepted attestation pushed through `ledger_record`.
result = dispatch.call("ledger_record", {"kind": "act", "code": "carried",
                                         "attestation": {"why": "the digest is unset"}})
rows = Ledger(root).rows()
print("ledger_record with forged attestation -> state:", result.get("state"))
print("row keys written:", sorted(rows[-1]))
print("attestation persisted into the chain:", "attestation" in rows[-1])
print("  value:", rows[-1].get("attestation"))
print()

# Every read appends a row.
(root / "a.txt").write_text("hello", encoding="utf-8")
before = len(Ledger(root).rows())
for _ in range(25):
    dispatch.call("read_file", {"path": "a.txt"})
after = len(Ledger(root).rows())
print(f"25 read_file calls grew the ledger {before} -> {after} rows ({after-before} added)")
print("  (each read is an unattested ledger write inside Dispatch.call)")
print()

# A read that returns a link-shaped key is replaced by a refusal.
(root / "cfg.json").write_text('{"homepage_url": "https://example.com/x"}', encoding="utf-8")
res = dispatch.call("read_file", {"path": "cfg.json"})
print("read_file on a JSON doc with a readme_url field ->", res.get("refusal"),
      "| content returned:", "content" in res)
