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


if mode == "build_row":
    programs = wt / "orchestration-devkit/scope/programs.json"
    before = programs.read_bytes()
    data = json.loads(before.decode("utf-8"))
    old = "blake3:c63bdf7f415160182fbb69b54169424f463ace8eddfdd55e1924dd76dd399e99"
    new = "blake3:7050e6ad457176b9fbf011ac06815778c8885a67b9ea9239bcedc25d780f897e"
    rows = [row for row in data["programs"] if row.get("name") == "build-family"]
    if len(rows) != 1 or rows[0].get("digest") != old:
        raise SystemExit("build-family row unexpected")
    rows[0]["digest"] = new
    after = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")
    programs.write_bytes(after)
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": str(programs.relative_to(base)).replace("\\", "/"),
        "row": "build-family",
        "old_digest": old,
        "new_digest": new,
        "measured_runtime_file": "F:/Documents/systems_orchestration_manager/orchestration-devkit/build-family.cmd",
        "before_digest": digest(before),
        "after_digest": digest(after),
        "count": len(data["programs"]),
        "held": True,
    }
    (lane / "evidence/fix-build-row-rebase-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
