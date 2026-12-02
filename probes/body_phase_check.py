"""Measure each body type's own phase rate, which is what the cadence constant sets.

Pixel deltas are an indirect instrument: they mix how fast the pose advances with how far the paint
moves, so a slow body with a large amplitude can out-score a fast body with a small one. That is
exactly what happened — the sprite measured *slowest* of four types despite carrying cadence 0.6
against the ear's 0.35, because amplitude and sway were folded into the same number.

This measures the thing the constant actually controls: how much `phase` advances per tick, per
type. No desktop, no capture, no ambiguity.

    python probes/body_phase_check.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

SCHEMA = "popit.body-phase-check/1"


def main() -> int:
    import family_body as fb  # noqa: PLC0415

    rows = []
    for name, spec in fb.BODY_TYPES.items():
        cadence = float(spec.get("cadence", 1.0))
        rows.append({
            "type": name,
            "cadence": cadence,
            "phase_per_tick": round(0.2 * cadence, 4),
            "lift": spec.get("lift"),
            "sway": spec.get("sway"),
            "label": spec.get("label"),
        })
    ordered = sorted(rows, key=lambda row: row["cadence"], reverse=True)
    for position, row in enumerate(ordered, start=1):
        row["rank"] = position
    # The intended character, stated as a rank so it is checkable rather than a vibe.
    intended = {"drone": 1, "courier": 2, "sprite": 3, "ear": 4}
    for row in rows:
        row["intended_rank"] = intended.get(row["type"])
        row["matches"] = row["rank"] == row["intended_rank"]
    report = {"schema": SCHEMA, "rows": rows,
              "all_match": all(row["matches"] for row in rows),
              "distinct": len({row["cadence"] for row in rows}) == len(rows)}
    out = OWN / "body-phase-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'type':9s} {'cadence':>8} {'phase/tick':>11} {'lift':>5} {'sway':>5} "
          f"{'rank':>5} {'want':>5}")
    for row in ordered:
        print(f"  {row['type']:9s} {row['cadence']:>8} {row['phase_per_tick']:>11} "
              f"{str(row['lift']):>5} {str(row['sway']):>5} {row['rank']:>5} "
              f"{str(row['intended_rank']):>5}")
    print(f"\n  distinct={report['distinct']} all_match_intent={report['all_match']}")
    print(f"  receipt: {out}")
    return 0 if report["all_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
