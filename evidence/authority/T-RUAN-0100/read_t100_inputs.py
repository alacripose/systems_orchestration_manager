import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0100"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
paths = {
    "contract": base.parent / "civilians/contracts/development_contract.md",
    "agents_root": base / "AGENTS.md",
    "agent_language": Path("/mnt/c/Users/ala/Documents/shploingus-clean/AGENT-language.md"),
    "agents_branch": branch / "AGENTS.md",
    "t99_final_ticket": base / "probes/T-RUAN-0099/final-ticket.md",
    "t99_commit_receipt": base / "probes/T-RUAN-0099/commit-receipt-99.json",
    "t99_push_receipt": base / "probes/T-RUAN-0099/push-receipt-99.json",
    "operator_page": base / "probes/T-RUAN-0097/operator-page.md",
    "operator_page_branch": branch / "probes/T-RUAN-0097/operator-page.md",
    "operator_page_gate_stage": branch / "probes/T-RUAN-0097/gate-stage/operator-page.md",
    "operator_page_evidence": branch / "evidence/authority/T-RUAN-0097/operator-page.md",
    "live_marker": base / "orchestration-devkit/devkit-marker.json",
}
reads = []
contents = {}
for name, path in paths.items():
    data = path.read_bytes()
    contents[name] = data
    reads.append({
        "name": name,
        "path": str(path).replace("\\", "/"),
        "bytes": len(data),
        "digest": "blake3:" + blake3.blake3(data).hexdigest(),
        "crlf": data.count(b"\r\n"),
        "read": True,
    })
live_marker = json.loads(contents["live_marker"].decode("utf-8"))
out = {
    "ticket": "T-RUAN-0100",
    "reads": reads,
    "live_marker_fields": {
        "schema": live_marker.get("schema"),
        "parent_commit": live_marker.get("parent_commit"),
        "door_digest": live_marker.get("door_digest"),
        "source_digest": live_marker.get("source_digest"),
        "emitted_at": live_marker.get("emitted_at"),
        "signed_claim_digest": live_marker.get("signed_claim_digest"),
        "signers": live_marker.get("signers"),
    },
    "accepted_parent_head": "a0f6821bb5f213b3e6064798f8786baf9a8487a3",
    "operator_page_digest": "blake3:" + blake3.blake3(contents["operator_page"]).hexdigest(),
}
(lane / "inputs-read-receipt-t100.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
