import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0100"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
operator_src = lane / "operator-page-t100.md"
operator_bytes = operator_src.read_bytes()
old_digest = "blake3:4cbd46810e0dbacdd88fd7cd374e6c424d7c019ed4347811704fc4e4ffa9875b"
targets = [
    base / "probes/T-RUAN-0097/operator-page.md",
    branch / "probes/T-RUAN-0097/operator-page.md",
    branch / "probes/T-RUAN-0097/gate-stage/operator-page.md",
    branch / "evidence/authority/T-RUAN-0097/operator-page.md",
]
rows = []
for target in targets:
    old = target.read_bytes()
    old_target_digest = "blake3:" + blake3.blake3(old).hexdigest()
    if old_target_digest != old_digest:
        raise SystemExit(f"{target}: unexpected old digest {old_target_digest}")
    target.write_bytes(operator_bytes)
    new = target.read_bytes()
    rows.append({
        "path": str(target.relative_to(base)).replace("\\", "/"),
        "before_digest": old_target_digest,
        "bytes": len(new),
        "digest": "blake3:" + blake3.blake3(new).hexdigest(),
        "crlf": new.count(b"\r\n"),
        "match": new == operator_bytes,
    })
out = {
    "ticket": "T-RUAN-0100",
    "reason": "remove ticket path digits from prose to satisfy the pinned family prose gate",
    "source": "probes/T-RUAN-0100/operator-page-t100.md",
    "before_digest": old_digest,
    "after_bytes": len(operator_bytes),
    "after_digest": "blake3:" + blake3.blake3(operator_bytes).hexdigest(),
    "after_crlf": operator_bytes.count(b"\r\n"),
    "rows": rows,
    "all_match": all(row["match"] for row in rows),
    "all_no_crlf": operator_bytes.count(b"\r\n") == 0,
    "held": True,
}
(lane / "operator-fix-receipt-t100.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
