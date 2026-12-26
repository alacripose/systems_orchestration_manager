import json
import shutil
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0101"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
live_door = base / "orchestration-devkit/target/release/devkit-example.exe"
live_previous = Path(str(live_door) + ".previous")
live_marker = base / "orchestration-devkit/devkit-marker.json"
live_backup = base / "orchestration-devkit/devkit-marker.json.rollback-95d7259a"
candidate = Path("/mnt/f/agent_god_build/targets/office/release/devkit-example.exe")
candidate_display = "F:/agent_god_build/targets/office/release/devkit-example.exe"
check_stdout = lane / "current-check-stdout-t101.txt"
check_stderr = lane / "current-check-stderr-t101.txt"
check_exit = lane / "current-check-exit-t101.txt"
ticket = "T-RUAN-0101 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager"

paths = {
    "contract": base.parent / "civilians/contracts/development_contract.md",
    "agents_root": base / "AGENTS.md",
    "agent_language": Path("/mnt/c/Users/ala/Documents/shploingus-clean/AGENT-language.md"),
    "agents_branch": branch / "AGENTS.md",
    "t100_final_ticket": base / "probes/T-RUAN-0100/final-ticket.md",
    "t100_commit_receipt": base / "probes/T-RUAN-0100/commit-receipt-100.json",
    "t100_push_receipt": base / "probes/T-RUAN-0100/push-receipt-100.json",
    "operator_page": base / "probes/T-RUAN-0097/operator-page.md",
    "operator_page_branch": branch / "probes/T-RUAN-0097/operator-page.md",
    "operator_page_gate_stage": branch / "probes/T-RUAN-0097/gate-stage/operator-page.md",
    "operator_page_evidence": branch / "evidence/authority/T-RUAN-0097/operator-page.md",
    "live_marker": live_marker,
    "live_door": live_door,
    "live_previous": live_previous,
    "candidate_door": candidate,
    "live_backup": live_backup,
}
reads = []
contents = {}
for name, path in paths.items():
    if path.exists():
        data = path.read_bytes()
        contents[name] = data
        reads.append({
            "name": name,
            "path": (candidate_display if name == "candidate_door" else str(path).replace("\\", "/")),
            "exists": True,
            "bytes": len(data),
            "digest": "blake3:" + blake3.blake3(data).hexdigest(),
            "crlf": data.count(b"\r\n"),
            "read": True,
        })
    else:
        reads.append({
            "name": name,
            "path": (candidate_display if name == "candidate_door" else str(path).replace("\\", "/")),
            "exists": False,
            "bytes": None,
            "digest": None,
            "crlf": None,
            "read": True,
        })

live_marker_obj = json.loads(contents["live_marker"].decode("utf-8"))
usage = shutil.disk_usage(base)
check_exit_code = int(check_exit.read_text(encoding="utf-8").strip())
check_stdout_text = check_stdout.read_text(encoding="utf-8").strip()
check_stderr_text = check_stderr.read_text(encoding="utf-8").strip()
out = {
    "ticket": "T-RUAN-0101",
    "reads": reads,
    "live_marker_fields": {
        "schema": live_marker_obj.get("schema"),
        "parent_commit": live_marker_obj.get("parent_commit"),
        "door_digest": live_marker_obj.get("door_digest"),
        "source_digest": live_marker_obj.get("source_digest"),
        "emitted_at": live_marker_obj.get("emitted_at"),
        "signed_claim_digest": live_marker_obj.get("signed_claim_digest"),
        "signers": live_marker_obj.get("signers"),
    },
    "free_space": {
        "path": str(base).replace("\\", "/"),
        "total_bytes": usage.total,
        "used_bytes": usage.used,
        "free_bytes": usage.free,
        "free_gib": round(usage.free / (1024 ** 3), 3),
    },
    "current_check": {
        "binary": candidate_display,
        "exit": check_exit_code,
        "stdout": check_stdout_text,
        "stderr": check_stderr_text,
        "stdout_file": "probes/T-RUAN-0101/current-check-stdout-t101.txt",
        "exit_file": "probes/T-RUAN-0101/current-check-exit-t101.txt",
    },
    "t100_pushed_head": "6ae67c4a6434bc4766eb5b5f428ebc6eb740dadf",
    "operator_page_digest": "blake3:" + blake3.blake3(contents["operator_page"]).hexdigest(),
    "accepted_parent_head": "6ae67c4a6434bc4766eb5b5f428ebc6eb740dadf",
}
(lane / "inputs-read-receipt-t101.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
