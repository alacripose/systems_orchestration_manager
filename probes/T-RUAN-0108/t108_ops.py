import json
import shutil
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0108"
proof_lane = base / "probes/T-RUAN-0107"
branch = base / "lives/ruan/t-ruan-0057-llvm-install"
evidence = branch / "evidence/authority/T-RUAN-0108"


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
    text = (lane / "t108-ticket-opening.md").read_bytes()
    rows = put(
        [base / "tickets/T-RUAN-0108.md", branch / "tickets/T-RUAN-0108.md"],
        text,
    )
    out = {
        "ticket": "T-RUAN-0108",
        "lane": "probes/T-RUAN-0108",
        "opening_body": "probes/T-RUAN-0108/t108-ticket-opening.md",
        "opening_body_bytes": len(text),
        "rows": rows,
        "held": True,
    }
    (lane / "open-t108-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "record_remove_copy":
    head = sys.argv[3] if len(sys.argv) > 3 else ""
    target = proof_lane / "proof" / "copy-a"
    before_absent = not target.exists()
    if before_absent:
        out = {"held": False, "refusal": "copy-absent", "path": str(target)}
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(1)
    files = []
    total = 0
    for path in sorted(target.rglob("*")):
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        files.append({"path": str(path.relative_to(target)).replace("\\", "/"), "bytes": size})
    listed = {
        "ticket": "T-RUAN-0108",
        "copy_path": str(target.relative_to(base)).replace("\\", "/"),
        "head": head,
        "file_count": len(files),
        "total_bytes": total,
        "files": files,
    }
    (lane / "copy-a-inventory-t108.json").write_text(
        json.dumps(listed, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    shutil.rmtree(target)
    out = {
        "ticket": "T-RUAN-0108",
        "copy_path": listed["copy_path"],
        "head": head,
        "file_count": len(files),
        "total_bytes": total,
        "absent_after": not target.exists(),
        "held": not target.exists(),
        "inventory": "probes/T-RUAN-0108/copy-a-inventory-t108.json",
    }
    (lane / "remove-copy-a-receipt-t108.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "apply_src":
    which = sys.argv[3]
    src_dir = proof_lane / "patch" / ("new" if which == "new" else "src")
    dst_dir = branch / "orchestration-devkit/src"
    rows = []
    for name in ("drift.rs", "marker.rs", "main.rs"):
        before = dst_dir / name
        after_bytes = (src_dir / name).read_bytes()
        before_digest = digest(before.read_bytes()) if before.exists() else None
        before.write_bytes(after_bytes)
        readback = before.read_bytes()
        rows.append(
            {
                "file": name,
                "before": before_digest,
                "source": str((src_dir / name).relative_to(base)).replace("\\", "/"),
                "after": digest(readback),
                "match": readback == after_bytes,
            }
        )
    out = {"ticket": "T-RUAN-0108", "which": which, "rows": rows, "held": all(r["match"] for r in rows)}
    (lane / ("apply-src-" + which + "-receipt-t108.json")).write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "copy_file":
    src = base / sys.argv[3]
    dst = base / sys.argv[4]
    data = src.read_bytes()
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    readback = dst.read_bytes()
    out = {
        "ticket": "T-RUAN-0108",
        "src": str(src.relative_to(base)).replace("\\", "/"),
        "dst": str(dst.relative_to(base)).replace("\\", "/"),
        "bytes": len(readback),
        "digest": digest(readback),
        "match": readback == data,
        "held": readback == data,
    }
    name = str(dst.name) + ".receipt.json"
    (lane / "evidence" / name).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "swap_in":
    src = base / sys.argv[3]
    dst = base / sys.argv[4]
    aside = base / sys.argv[5]
    incoming = dst.with_name(dst.name + ".t108-incoming.exe")
    out = {
        "ticket": "T-RUAN-0108",
        "src": str(src.relative_to(base)).replace("\\", "/"),
        "dst": str(dst.relative_to(base)).replace("\\", "/"),
        "aside": str(aside.relative_to(base)).replace("\\", "/"),
    }
    if not src.exists() or not dst.exists() or aside.exists() or incoming.exists():
        out.update({"held": False, "refusal": "swap-precondition"})
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(1)
    src_bytes = src.read_bytes()
    src_digest = digest(src_bytes)
    old_live_digest = digest(dst.read_bytes())
    incoming.write_bytes(src_bytes)
    incoming_digest = digest(incoming.read_bytes())
    out.update({"src_digest": src_digest, "old_live_digest": old_live_digest, "incoming_digest": incoming_digest})
    if incoming_digest != src_digest:
        incoming.unlink(missing_ok=True)
        out.update({"held": False, "refusal": "incoming-digest-mismatch"})
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(1)
    dst.rename(aside)
    aside_digest = digest(aside.read_bytes())
    out["aside_digest"] = aside_digest
    try:
        incoming.replace(dst)
        live_digest = digest(dst.read_bytes())
        out["live_digest"] = live_digest
        if live_digest != src_digest:
            aside.replace(dst)
            out.update({"held": False, "refusal": "moved-digest-mismatch", "restored_live_digest": digest(dst.read_bytes())})
        else:
            out.update({"held": True})
    except Exception as exc:
        if aside.exists() and dst.exists():
            dst.unlink()
        if aside.exists():
            aside.replace(dst)
        incoming.unlink(missing_ok=True)
        out.update({"held": False, "refusal": "move-failed", "error": str(exc), "restored_live_digest": digest(dst.read_bytes())})
    path_name = "swap-" + str(aside.name).replace(".", "-") + ".json"
    (lane / "evidence" / path_name).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
    if not out["held"]:
        raise SystemExit(1)
elif mode == "restore_bytes":
    src = base / sys.argv[3]
    dst = base / sys.argv[4]
    data = src.read_bytes()
    before = digest(dst.read_bytes()) if dst.exists() else None
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    readback = dst.read_bytes()
    out = {
        "ticket": "T-RUAN-0108",
        "src": str(src.relative_to(base)).replace("\\", "/"),
        "dst": str(dst.relative_to(base)).replace("\\", "/"),
        "before": before,
        "after": digest(readback),
        "bytes": len(readback),
        "match": readback == data,
        "held": readback == data,
    }
    name = "restore-" + str(dst.parent.name) + "-" + str(dst.name) + ".json"
    (lane / "evidence" / name).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "sync":
    rows = []
    data_ticket = (lane / "final-ticket.md").read_bytes()
    rows.append(
        {
            "name": "ticket",
            "rows": put(
                [
                    base / "tickets/T-RUAN-0108.md",
                    branch / "tickets/T-RUAN-0108.md",
                    branch / "probes/T-RUAN-0108/final-ticket.md",
                    evidence / "final-ticket.md",
                ],
                data_ticket,
            ),
        }
    )
    for source in sorted((lane / "evidence").glob("*")):
        if not source.is_file():
            continue
        rows.append(
            {
                "name": source.name,
                "rows": put([evidence / source.name], source.read_bytes()),
            }
        )
    for source in sorted((lane / "probes").glob("*")):
        if not source.is_file():
            continue
        rows.append(
            {
                "name": "probes/" + source.name,
                "rows": put([branch / "probes/T-RUAN-0108" / source.name], source.read_bytes()),
            }
        )
    gate_source = (lane / "gate-stage/T-RUAN-0108.md").read_bytes()
    rows.append(
        {
            "name": "gate-stage/T-RUAN-0108.md",
            "rows": put([branch / "probes/T-RUAN-0108/gate-stage/T-RUAN-0108.md"], gate_source),
        }
    )
    out = {
        "ticket": "T-RUAN-0108",
        "rows": rows,
        "all_match": all(row["match"] for group in rows for row in group["rows"]),
        "held": True,
    }
    (lane / "sync-t108-receipt.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    print(json.dumps({"held": False, "refusal": "mode-unknown", "mode": mode}))
    raise SystemExit(1)
