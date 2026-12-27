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


if mode == "verbs_count":
    source = wt / "orchestration-devkit/src/main.rs"
    before = source.read_bytes()
    text = before.decode("utf-8")
    old = "const VERBS: [&str; 76]"
    new = "const VERBS: [&str; 79]"
    if text.count(old) != 1:
        raise SystemExit("verbs const count %d" % text.count(old))
    updated = text.replace(old, new, 1)
    after = updated.encode("utf-8")
    source.write_bytes(after)
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "path": str(source.relative_to(base)).replace("\\", "/"),
        "change": "VERBS array length 76 to 79 to match the 79 names on the list",
        "before_digest": digest(before),
        "after_digest": digest(after),
        "bytes": len(after),
        "held": True,
    }
    (lane / "evidence/fix-verbs-count-rebase-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
