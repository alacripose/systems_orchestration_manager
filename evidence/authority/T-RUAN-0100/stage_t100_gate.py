import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0100"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
stage = branch / "probes/T-RUAN-0100/gate-stage"
stage.mkdir(parents=True, exist_ok=True)
rows = []
for name, source in [
    ("T-RUAN-0100.md", lane / "final-ticket.md"),
    ("operator-page.md", lane / "operator-page-t100.md"),
]:
    data = source.read_bytes()
    target = stage / name
    target.write_bytes(data)
    rows.append({
        "name": name,
        "bytes": len(data),
        "digest": "blake3:" + blake3.blake3(data).hexdigest(),
        "crlf": data.count(b"\r\n"),
        "match": target.read_bytes() == data,
    })
out = {
    "ticket": "T-RUAN-0100",
    "stage": "lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0100/gate-stage",
    "files": rows,
    "held": all(row["match"] for row in rows),
}
(lane / "gate-stage-receipt-t100.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
