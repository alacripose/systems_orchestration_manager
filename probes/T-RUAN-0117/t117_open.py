import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0117"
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


if mode == "open":
    text = (lane / "t117-opening.md").read_bytes()
    rows = [
        put(base / "tickets/T-RUAN-0117.md", text),
        put(wt / "tickets/T-RUAN-0117.md", text),
    ]
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "opening_body_bytes": len(text),
        "rows": rows,
        "held": all(row["match"] for row in rows),
    }
    (lane / "evidence/open-t117.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
