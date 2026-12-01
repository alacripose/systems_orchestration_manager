"""Independently verify an Axis star verdict: digest recomputes, and both signatures hold.

A signature that only the signer can check is a claim. This probe re-derives everything from
the record bytes with the family's own `envelope` primitives, so "dual signed" means *verified
dual signed* rather than *two key strings that differ*.

    python probes/verify_star_verdicts.py [path-to-verdicts.json]
"""
from __future__ import annotations

import json
import pathlib
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

import envelope  # noqa: E402
from blake3 import blake3  # noqa: E402

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.axis-star-check/1"


def main(argv: list[str]) -> int:
    target = pathlib.Path(argv[1]) if len(argv) > 1 else OWN / "axis-star-verdicts.json"
    records = json.loads(target.read_text(encoding="utf-8"))
    rows = []
    for record in records:
        unsigned = {key: value for key, value in record.items()
                    if key not in ("signatures", "star_digest")}
        canonical = json.dumps(unsigned, sort_keys=True, separators=(",", ":")).encode("utf-8")
        recomputed = "blake3:" + blake3(canonical).hexdigest()
        signatures = record.get("signatures") or []
        verified = []
        for signature in signatures:
            try:
                envelope.verify_payload(unsigned, signature["signature"],
                                        signature["public_key"])
                verified.append(True)
            except Exception:  # noqa: BLE001 - a failed signature is the measurement
                verified.append(False)
        keys = [row.get("public_key", "") for row in signatures]
        rows.append({
            "candidate": record.get("candidate"),
            "score": record.get("score"),
            "state": record.get("state"),
            "digest_recomputes": recomputed == record.get("star_digest"),
            "signatures": len(signatures),
            "signatures_verified": sum(1 for ok in verified if ok),
            "keys_distinct": len(set(keys)) == len(keys) and len(keys) >= 2,
            "dual_signed_verified": (len(signatures) >= 2 and all(verified)
                                     and len(set(keys)) >= 2),
        })
    report = {"schema": SCHEMA, "path": str(target), "checked": len(rows), "rows": rows,
              "all_hold": all(row["digest_recomputes"] and row["dual_signed_verified"]
                              for row in rows) if rows else False}
    out = OWN / "axis-star-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {str(row['candidate'])[:26]:28s} digest={row['digest_recomputes']} "
              f"sigs={row['signatures_verified']}/{row['signatures']} "
              f"distinct={row['keys_distinct']} dual_verified={row['dual_signed_verified']} "
              f"score={row['score']} {row['state']}")
    print(f"\n  all_hold={report['all_hold']}  receipt: {out}")
    return 0 if report["all_hold"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
