import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0104"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


if mode == "open":
    text = (lane / "t104-ticket-opening.md").read_bytes()
    written = []
    for target in (base / "tickets/T-RUAN-0104.md", branch / "tickets/T-RUAN-0104.md"):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text)
        written.append(str(target.relative_to(base)).replace("\\", "/"))
    out = {
        "ticket": "T-RUAN-0104",
        "lane": "probes/T-RUAN-0104",
        "opening_body": "probes/T-RUAN-0104/t104-ticket-opening.md",
        "opening_body_bytes": len(text),
        "written": written,
        "held": True,
    }
    (lane / "open-t104-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "stage":
    data = (lane / "final-ticket.md").read_bytes()
    rows = []
    for target in (
        lane / "gate-stage/T-RUAN-0104.md",
        branch / "probes/T-RUAN-0104/gate-stage/T-RUAN-0104.md",
    ):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        readback = target.read_bytes()
        rows.append(
            {
                "path": str(target.relative_to(base)).replace("\\", "/"),
                "bytes": len(readback),
                "digest": digest(readback),
                "crlf": readback.count(b"\r\n"),
                "match": readback == data,
            }
        )
    out = {
        "ticket": "T-RUAN-0104",
        "stage": "probes/T-RUAN-0104/gate-stage",
        "stage_branch": "lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0104/gate-stage",
        "rows": rows,
        "held": True,
    }
    (lane / "stage-t104-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "sync":
    data = (lane / "final-ticket.md").read_bytes()
    targets = [
        base / "tickets/T-RUAN-0104.md",
        branch / "tickets/T-RUAN-0104.md",
        branch / "probes/T-RUAN-0104/final-ticket.md",
        branch / "evidence/authority/T-RUAN-0104/final-ticket.md",
    ]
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
                "crlf": readback.count(b"\r\n"),
                "match": readback == data,
            }
        )
    out = {
        "ticket": "T-RUAN-0104",
        "source": "probes/T-RUAN-0104/final-ticket.md",
        "bytes": len(data),
        "digest": digest(data),
        "rows": rows,
        "all_match": all(row["match"] for row in rows),
        "held": True,
    }
    (lane / "sync-ticket-receipt-t104.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "prepare_close":
    source = branch / "tickets/T-RUAN-0103.md"
    old = source.read_bytes()
    if b"Closed by `T-RUAN-0104`" in old:
        print(json.dumps({"held": False, "refusal": "closure-already-present"}))
        raise SystemExit(1)
    if not old.endswith(b"\n"):
        old += b"\n"
    addition = (
        "\n## Closure\n\n"
        "Closed by `T-RUAN-0104` with pointer to `T-RUAN-0104` cleanup disposition.\n"
    ).encode("utf-8")
    new = old + addition
    target = lane / "closure-T-RUAN-0103-content.md"
    target.write_bytes(new)
    out = {
        "ticket": "T-RUAN-0104",
        "source": "lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0103.md",
        "content_file": "probes/T-RUAN-0104/closure-T-RUAN-0103-content.md",
        "before_digest": digest(old),
        "after_digest": digest(new),
        "before_bytes": len(old),
        "after_bytes": len(new),
        "held": True,
    }
    (lane / "prepare-close-t103-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
