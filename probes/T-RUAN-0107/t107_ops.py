import json
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0107"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
evidence = branch / "evidence/authority/T-RUAN-0107"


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
                "crlf": readback.count(b"\r\n"),
                "match": readback == data,
            }
        )
    return rows


if mode == "open":
    text = (lane / "t107-ticket-opening.md").read_bytes()
    rows = put(
        [base / "tickets/T-RUAN-0107.md", branch / "tickets/T-RUAN-0107.md"],
        text,
    )
    out = {
        "ticket": "T-RUAN-0107",
        "lane": "probes/T-RUAN-0107",
        "opening_body": "probes/T-RUAN-0107/t107-ticket-opening.md",
        "opening_body_bytes": len(text),
        "rows": rows,
        "held": True,
    }
    (lane / "open-t107-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "sync":
    rows = []
    data_ticket = (lane / "final-ticket.md").read_bytes()
    rows.append(
        {
            "name": "ticket",
            "rows": put(
                [
                    base / "tickets/T-RUAN-0107.md",
                    branch / "tickets/T-RUAN-0107.md",
                    branch / "probes/T-RUAN-0107/final-ticket.md",
                    evidence / "final-ticket.md",
                ],
                data_ticket,
            ),
        }
    )
    for source in sorted((lane / "evidence").glob("*")):
        if not source.is_file():
            continue
        target = evidence / source.name
        rows.append({"name": source.name, "rows": put([target], source.read_bytes())})
    for source in sorted((lane / "probes").glob("*")):
        if not source.is_file():
            continue
        target = branch / "probes/T-RUAN-0107" / source.name
        rows.append({"name": "probes/" + source.name, "rows": put([target], source.read_bytes())})
    gate_source = (lane / "gate-stage/T-RUAN-0107.md").read_bytes()
    rows.append(
        {
            "name": "gate-stage/T-RUAN-0107.md",
            "rows": put([branch / "probes/T-RUAN-0107/gate-stage/T-RUAN-0107.md"], gate_source),
        }
    )
    out = {
        "ticket": "T-RUAN-0107",
        "rows": rows,
        "all_match": all(row["match"] for group in rows for row in group["rows"]),
        "held": True,
    }
    (lane / "sync-t107-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
