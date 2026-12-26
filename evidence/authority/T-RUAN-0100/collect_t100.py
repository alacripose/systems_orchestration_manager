import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0100"
exits = json.loads((lane / "exits-t100.json").read_text(encoding="utf-8"))


def parse_objects(path):
    text = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    idx = 0
    out = []
    while idx < len(text):
        while idx < len(text) and text[idx].isspace():
            idx += 1
        if idx >= len(text):
            break
        obj, idx = decoder.raw_decode(text, idx)
        out.append(obj)
    return out


def file_digest(path):
    data = path.read_bytes()
    return {"bytes": len(data), "digest": "blake3:" + blake3.blake3(data).hexdigest()}


def read_text(path):
    return path.read_text(encoding="utf-8").strip()


emit_objects = parse_objects(lane / "swap-marker-emit-stdout-t100.json")
repeat_objects = parse_objects(lane / "swap-marker-repeat-stdout-t100.json")
emit_receipt = emit_objects[0]
emit_check = emit_objects[1]
repeat_receipt = repeat_objects[0]
repeat_check = repeat_objects[1]
primary_marker = json.loads((lane / "swap-marker-for-accepted-head.json").read_text(encoding="utf-8"))
repeat_marker = json.loads((lane / "swap-marker-repeat.json").read_text(encoding="utf-8"))
same_fields = ["parent_commit", "door_digest", "source_digest", "schema", "signers"]
diff_fields = ["emitted_at", "signed_claim_digest", "signatures"]
emit_date = {
    "emit_receipt": emit_receipt,
    "emit_check": emit_check,
    "repeat_receipt": repeat_receipt,
    "repeat_check": repeat_check,
    "same_fields": {key: primary_marker.get(key) == repeat_marker.get(key) for key in same_fields},
    "diff_fields": {key: primary_marker.get(key) != repeat_marker.get(key) for key in diff_fields},
    "primary_marker_digest": file_digest(lane / "swap-marker-for-accepted-head.json"),
    "repeat_marker_digest": file_digest(lane / "swap-marker-repeat.json"),
}

retry = json.loads((lane / "retry-window-receipt-t100.json").read_text(encoding="utf-8"))
short = retry["tests"]["short_hold_400ms"]
long = retry["tests"]["long_hold_1000ms"]
retry_summary = {
    "window": retry["window"],
    "method": retry["method"],
    "short": {
        "hold_ms": short["hold_ms"],
        "ready_ms": short["ready_ms"],
        "helper_exit_code": short["helper_exit_code"],
        "writer_exit_code": short["writer_exit_code"],
        "attempts_used": short["writer"]["parsed"]["attempts_used"],
        "total_ms": short["writer"]["parsed"]["total_ms"],
        "target_equals_new": short["target_equals_new"],
        "source_was_moved": short["source_was_moved"],
        "backup_unchanged": short["backup_unchanged"],
        "cleared_inside_window": short["cleared_inside_window"],
    },
    "long": {
        "hold_ms": long["hold_ms"],
        "ready_ms": long["ready_ms"],
        "helper_exit_code": long["helper_exit_code"],
        "helper_still_running_after_window": long["helper_still_running_after_window"],
        "writer_exit_code": long["writer_exit_code"],
        "attempts_used": long["writer"]["parsed"]["attempts_used"],
        "total_ms": long["writer"]["parsed"]["total_ms"],
        "held": long["writer"]["parsed"]["held"],
        "refusal": long["writer"]["parsed"]["refusal"],
        "error": long["writer"]["parsed"]["error"],
        "win32_error": long["writer"]["parsed"]["win32_error"],
        "target_still_old_after_fail": long["target_still_old_after_fail"],
        "source_still_new_after_fail": long["source_still_new_after_fail"],
        "restore_after_release": long["restore_after_release"],
        "target_restored_old": long["target_restored_old"],
        "backup_unchanged": long["backup_unchanged"],
        "stopped_by_name": long["stopped_by_name"],
    },
    "verdict": retry["verdict"],
    "attempt1": {
        "receipt": str((lane / "retry-window-receipt-t100-attempt1.json").relative_to(base)).replace("\\", "/"),
        "note": "long hold cleared at attempt 8 because writer process startup consumed part of the hold before the first attempt",
    },
}
(lane / "retry-summary-t100.json").write_text(
    json.dumps(retry_summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)

swap_checks = {
    "check_before": json.loads((lane / "swap-check-before-stdout-t100.json").read_text(encoding="utf-8")),
    "check_after": json.loads((lane / "swap-check-after-stdout-t100.json").read_text(encoding="utf-8")),
    "restore_check": json.loads((lane / "swap-restore-check-stdout-t100.json").read_text(encoding="utf-8")),
    "live_hash_after_write": read_text(lane / "swap-live-hash-after-write-t100.txt"),
    "restore_hash": read_text(lane / "swap-restore-hash-t100.txt"),
    "backup_before": read_text(lane / "swap-backup-before-t100.txt"),
    "backup_after": read_text(lane / "swap-backup-after-t100.txt"),
    "backup_kept": read_text(lane / "swap-backup-kept-t100.txt"),
    "candidate_before": read_text(lane / "swap-candidate-before-t100.txt"),
    "candidate_after": read_text(lane / "swap-candidate-after-t100.txt"),
    "write_receipt": json.loads((lane / "swap-write-stdout-t100.json").read_text(encoding="utf-8")),
}
emit_digest = emit_receipt["digest"]
old_digest = "blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943"
swap_held = (
    exits["commands"]["swap_check_before"]["exit"] == 1
    and swap_checks["check_before"].get("refusal") == "drift-parent-changed"
    and swap_checks["check_before"].get("measured") == "a0f6821bb5f213b3e6064798f8786baf9a8487a3"
    and exits["commands"]["swap_normal_before"]["exit"] == 1
    and exits["commands"]["swap_write"]["exit"] == 0
    and swap_checks["write_receipt"].get("held") is True
    and exits["commands"]["swap_live_hash_after_write"]["exit"] == 0
    and swap_checks["live_hash_after_write"] == emit_digest
    and exits["commands"]["swap_check_after"]["exit"] == 0
    and swap_checks["check_after"].get("held") is True
    and swap_checks["check_after"].get("parent_commit") == "a0f6821bb5f213b3e6064798f8786baf9a8487a3"
    and exits["commands"]["swap_normal_after"]["exit"] == 0
    and swap_checks["backup_before"] == old_digest
    and swap_checks["backup_after"] == old_digest
    and swap_checks["candidate_before"] == "blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f"
    and swap_checks["candidate_after"] == "blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f"
    and exits["commands"]["swap_restore"]["exit"] == 0
    and exits["commands"]["swap_restore_hash"]["exit"] == 0
    and swap_checks["restore_hash"] == old_digest
    and exits["commands"]["swap_restore_check"]["exit"] == 1
    and swap_checks["restore_check"].get("refusal") == "drift-parent-changed"
    and swap_checks["restore_check"].get("carried") == "9fbce180e6ec283a8d542a5a8973b6338b5b8308"
    and exits["commands"]["swap_restore_normal"]["exit"] == 1
    and swap_checks["backup_kept"] == old_digest
)
swap_out = {
    "ticket": "T-RUAN-0100",
    "claim": "swap-procedure-rehearsal",
    "emit_digest_from_receipt": emit_digest,
    "emit_date": emit_date,
    "swap_checks": swap_checks,
    "exits": exits["commands"],
    "held": swap_held,
    "verdict": "held" if swap_held else "refused",
}
(lane / "swap-rehearsal-receipt-t100.json").write_text(
    json.dumps(swap_out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
summary = {
    "ticket": "T-RUAN-0100",
    "retry_window": retry_summary,
    "swap_procedure": swap_out,
    "verdicts": {
        "retry_window": "held" if retry["verdict"]["held"] else "refused",
        "swap_procedure": "held" if swap_held else "refused",
    },
    "held": bool(retry["verdict"]["held"]) and bool(swap_held),
}
(lane / "tests-summary-t100.json").write_text(
    json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps({
    "emit_digest": emit_digest,
    "repeat_digest": repeat_receipt["digest"],
    "same_fields": emit_date["same_fields"],
    "diff_fields": emit_date["diff_fields"],
    "retry": retry_summary,
    "swap_held": swap_held,
    "verdicts": summary["verdicts"],
    "held": summary["held"],
}, indent=2, sort_keys=True))
