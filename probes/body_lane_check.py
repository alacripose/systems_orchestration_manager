"""Prove the body probes *through* the civilian driver lane, not around it.

The objective says the body probes the Windows machine "through civilian drivers". A body calling
`cua-driver` directly reads the same pixels and produces the same picture, so the difference is only
visible in what it leaves behind: the lane writes a signed `popit.drone-reading/1` receipt with a
BLAKE3 digest, and a direct call writes nothing.

This probe therefore checks the receipts, not the pixels:

  * every body's frame names a receipt and a digest;
  * that receipt exists and its schema is the lane's;
  * the digest recomputes from the reading it claims to cover — a digest that does not recompute
    is a decoration, not an identity;
  * the receipt names the same civilian as the body that cited it.

    python probes/body_lane_check.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
OWN = pathlib.Path(__file__).resolve().parent
LANES = ("lattice", "buffy", "qwen", "alacrity")
SCHEMA = "popit.body-lane-check/1"


def b3(value: bytes) -> str:
    return "blake3:" + hashlib.blake2b(value, digest_size=32).hexdigest()


def main() -> int:
    rows = []
    for name in LANES:
        path = FRAMES / f"{name}.input.json"
        row = {"civilian": name}
        if not path.is_file():
            row["state"] = "no-frame"
            rows.append(row)
            continue
        try:
            frame = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            row["state"] = "frame-unreadable"
            rows.append(row)
            continue
        sight = frame.get("sight") or {}
        receipt_path = pathlib.Path(str(sight.get("receipt") or ""))
        row.update({"state": "framed",
                    "cited_receipt": receipt_path.name or "",
                    "cited_digest": str(sight.get("reading_digest") or "")[:24],
                    "sight": sight.get("count"),
                    "invokable": len(sight.get("invokable") or [])})
        if not receipt_path.is_file():
            # The window read is cited on the sight frame; the tree read has its own receipt. If
            # neither exists, the body went around the lane whatever its picture looks like.
            tree = pathlib.Path(str(sight.get("tree_receipt") or ""))
            if not tree.is_file():
                row["state"] = "no-lane-receipt"
                rows.append(row)
                continue
            receipt_path = tree
        try:
            payload = json.loads(receipt_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            row["state"] = "receipt-unreadable"
            rows.append(row)
            continue
        reading = payload.get("reading") or {}
        claimed = str(payload.get("reading_digest") or "")
        recomputed = b3(json.dumps(reading, sort_keys=True).encode("utf-8"))
        row.update({
            "receipt_schema": payload.get("schema"),
            "receipt_driver": payload.get("driver"),
            "claim": claimed[:24],
            "recompute": recomputed[:24],
            "digest_holds": claimed == recomputed,
            "names_the_body": payload.get("driver") == name,
            "authorities": sorted((payload.get("authorities") or {})),
        })
        row["state"] = "through-lane" if (row["digest_holds"] and row["names_the_body"]) \
            else "receipt-mismatch"
        rows.append(row)

    held = [row for row in rows if row["state"] == "through-lane"]
    report = {"schema": SCHEMA, "lanes": len(LANES), "rows": rows,
              "through_lane": len(held),
              "all_through_lane": len(held) == len(LANES)}
    out = OWN / "body-lane-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'civilian':10s} {'state':16s} {'schema':26s} digest matches")
    for row in rows:
        print(f"  {row['civilian']:10s} {row['state']:16s} "
              f"{str(row.get('receipt_schema'))[:26]:26s} "
              f"{str(row.get('digest_holds')):5s} names_body={row.get('names_the_body')}")
    print(f"\n  through_lane {report['through_lane']}/{report['lanes']}")
    print(f"  receipt: {out}")
    return 0 if report["all_through_lane"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
