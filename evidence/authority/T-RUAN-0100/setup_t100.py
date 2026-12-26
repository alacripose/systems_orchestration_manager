import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0100"
rehearsal = lane / "rehearsal"
old_live = (base / "orchestration-devkit/devkit-marker.json").read_bytes()
emitted_path = lane / "swap-marker-for-accepted-head.json"
emitted = emitted_path.read_bytes()
expected_emitted = "blake3:228c797be468bc6ad35728fc8a6c96f1d6fd2b43e65580a296e638721fe3b030"
emitted_digest = "blake3:" + blake3.blake3(emitted).hexdigest()
old_digest = "blake3:" + blake3.blake3(old_live).hexdigest()
if emitted_digest != expected_emitted:
    raise SystemExit(f"emitted marker digest mismatch: {emitted_digest}")
copies = {
    "swap/live/devkit-marker.json": old_live,
    "swap/live/devkit-marker.json.rollback-95d7259a": old_live,
    "swap/stage/swap-marker-for-accepted-head.json": emitted,
    "retry/short/target.json": old_live,
    "retry/short/target.backup.json": old_live,
    "retry/short/source.json": emitted,
    "retry/long/target.json": old_live,
    "retry/long/target.backup.json": old_live,
    "retry/long/source.json": emitted,
}
rows = []
for rel, data in copies.items():
    target = rehearsal / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    rows.append({
        "path": "probes/T-RUAN-0100/rehearsal/" + rel,
        "bytes": len(data),
        "digest": "blake3:" + blake3.blake3(data).hexdigest(),
        "readback": target.read_bytes() == data,
    })
out = {
    "ticket": "T-RUAN-0100",
    "old_live_marker": {
        "bytes": len(old_live),
        "digest": old_digest,
    },
    "emitted_marker": {
        "source": "probes/T-RUAN-0100/swap-marker-for-accepted-head.json",
        "bytes": len(emitted),
        "digest": emitted_digest,
    },
    "copies": rows,
    "all_readback": all(row["readback"] for row in rows),
    "held": True,
}
(lane / "setup-receipt-t100.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
