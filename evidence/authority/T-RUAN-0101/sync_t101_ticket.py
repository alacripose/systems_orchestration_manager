import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0101"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
ticket_src = lane / "final-ticket.md"
gate_stage = branch / "probes/T-RUAN-0101/gate-stage"
targets = [
    (ticket_src, base / "tickets/T-RUAN-0101.md"),
    (ticket_src, branch / "tickets/T-RUAN-0101.md"),
    (ticket_src, branch / "probes/T-RUAN-0101/final-ticket.md"),
    (ticket_src, gate_stage / "T-RUAN-0101.md"),
]
rows = []
for src, target in targets:
    target.parent.mkdir(parents=True, exist_ok=True)
    data = src.read_bytes()
    target.write_bytes(data)
    rows.append({
        "path": str(target.relative_to(base)).replace("\\", "/"),
        "bytes": len(data),
        "digest": "blake3:" + blake3.blake3(data).hexdigest(),
        "crlf": data.count(b"\r\n"),
        "match": target.read_bytes() == data,
    })
ticket_bytes = ticket_src.read_bytes()
sync_out = {
    "ticket": "T-RUAN-0101",
    "ticket_bytes": len(ticket_bytes),
    "ticket_digest": "blake3:" + blake3.blake3(ticket_bytes).hexdigest(),
    "rows": rows,
    "all_match": all(row["match"] for row in rows),
    "all_no_crlf": ticket_bytes.count(b"\r\n") == 0,
    "held": True,
}
(lane / "sync-ticket-receipt-t101.json").write_text(
    json.dumps(sync_out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)

evidence = branch / "evidence/authority/T-RUAN-0101"
evidence.mkdir(parents=True, exist_ok=True)
skip_prefixes = ("sync-ticket-receipt", "evidence-copy-receipt", "commit-receipt", "push-receipt", "live-")
skip_names = {"t101-ticket-opening.md"}
suffixes = {".json", ".log", ".md", ".jsonl", ".ps1", ".py"}
sources = []
for path in sorted(lane.iterdir()):
    if path.is_file() and path.suffix in suffixes and path.name not in skip_names and not path.name.startswith(skip_prefixes):
        sources.append((path, path.name))
evidence_rows = []
for src, name in sources:
    data = src.read_bytes()
    target = evidence / name
    target.write_bytes(data)
    evidence_rows.append({
        "name": name,
        "bytes": len(data),
        "digest": "blake3:" + blake3.blake3(data).hexdigest(),
        "crlf": data.count(b"\r\n"),
        "match": target.read_bytes() == data,
    })
evidence_out = {
    "ticket": "T-RUAN-0101",
    "folder": "lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0101",
    "files": len(evidence_rows),
    "rows": evidence_rows,
    "all_match": all(row["match"] for row in evidence_rows),
    "held": True,
}
(lane / "evidence-copy-receipt-t101.json").write_text(
    json.dumps(evidence_out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps({"sync": sync_out, "evidence": evidence_out}, indent=2, sort_keys=True))
