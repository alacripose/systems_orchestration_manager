import json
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


def put(targets, data):
    rows = []
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        readback = target.read_bytes()
        rows.append(
            {
                "path": str(target.relative_to(base)).replace("\\", "/"),
                "bytes": len(readback),
                "digest": digest(readback),
                "match": readback == data,
            }
        )
    return rows


if mode == "open":
    text = (lane / "t116-ticket-opening.md").read_bytes()
    rows = put([base / "tickets/T-RUAN-0116.md", wt / "tickets/T-RUAN-0116.md"], text)
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "opening_body_bytes": len(text),
        "rows": rows,
        "held": all(row["match"] for row in rows),
    }
    (lane / "evidence/open-t116-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "measure":
    rows = []
    for name in ("wevtutil.exe", "reg.exe", "powercfg.exe"):
        path = Path("/mnt/c/Windows/System32") / name
        item = {"name": name, "wsl_path": str(path), "windows_path": "C:/Windows/System32/" + name}
        try:
            data = path.read_bytes()
            item.update(
                {
                    "held": True,
                    "bytes": len(data),
                    "digest": digest(data),
                    "sha256": __import__("hashlib").sha256(data).hexdigest(),
                }
            )
        except Exception as error:
            item.update({"held": False, "error": "%s: %s" % (type(error).__name__, error)})
        rows.append(item)
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rows": rows,
        "held": all(row["held"] for row in rows),
    }
    (lane / "evidence/programs-digests-t116.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
