import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0116"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


def put(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    readback = target.read_bytes()
    return {
        "path": str(target.relative_to(base)).replace("\\", "/"),
        "bytes": len(readback),
        "digest": digest(readback),
        "match": readback == data,
    }


if mode == "publish":
    ticket = (lane / "final-ticket-t116.md").read_bytes()
    opening = (lane / "t116-ticket-opening.md").read_bytes()
    rows = [
        put(base / "tickets/T-RUAN-0116.md", ticket),
        put(wt / "tickets/T-RUAN-0116.md", ticket),
        put(wt / "probes/T-RUAN-0116/gate-stage/T-RUAN-0116.md", ticket),
        put(wt / "probes/T-RUAN-0116/gate-stage/t116-opening-ticket.md", opening),
        put(wt / "probes/T-RUAN-0116/T-RUAN-0116.md", ticket),
    ]
    target = wt / "probes/T-RUAN-0116"
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    for source in sorted(lane.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(lane)
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = source.read_bytes()
        destination.write_bytes(data)
        copied.append({
            "path": str(destination.relative_to(base)).replace("\\", "/"),
            "bytes": len(data),
            "digest": digest(data),
        })
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rows": rows,
        "copied_count": len(copied),
        "held": all(row["match"] for row in rows),
    }
    (lane / "evidence/publish-t116.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
