import json
import sys
from pathlib import Path

base = Path(sys.argv[1])
text = (base / "probes/T-RUAN-0100/t100-ticket-opening.md").read_bytes()
written = []
for rel in ("tickets/T-RUAN-0100.md", "lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0100.md"):
    target = base / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(text)
    written.append(rel)
out = {
    "ticket": "T-RUAN-0100",
    "lane": "probes/T-RUAN-0100",
    "opening_body": "probes/T-RUAN-0100/t100-ticket-opening.md",
    "opening_body_bytes": len(text),
    "written": written,
    "held": True,
}
(base / "probes/T-RUAN-0100/open-t100-receipt.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
