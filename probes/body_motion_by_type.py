"""Name each body's motion by its type, so the cadence can be checked against the intent.

Four distinct cadences is not the same as four *right* cadences. A drone that breathes like a
person and a person that hovers are both wrong, and a raw pixel-delta table cannot tell which lane
is which.

This joins the deployment receipt (pid to civilian and type) with the motion receipt (pid to
cadence) and prints one row per lane, with the character each type is supposed to have:

  sprite  — a person breathes slowly and evenly          (slow, no sway)
  drone   — a machine hovers fast and shallow            (fastest, lateral sway)
  courier — impatient, quick shallow breaths             (mid)
  ear     — leans toward what it hears, slowly and wide  (slowest, wide arc)

    python probes/body_motion_by_type.py
"""
from __future__ import annotations

import json
import pathlib

OWN = pathlib.Path(__file__).resolve().parent
EXPECTED = {
    "sprite": {"character": "breathes slowly and evenly", "rank": 3},
    "drone": {"character": "hovers fast and shallow", "rank": 1},
    "courier": {"character": "impatient quick shallow breaths", "rank": 2},
    "ear": {"character": "leans toward what it hears, slow and wide", "rank": 4},
}


def main() -> int:
    deploy = OWN / "bodies-deploy.json"
    motion = OWN / "body-motion-types.json"
    if not deploy.is_file() or not motion.is_file():
        raise SystemExit("need bodies-deploy.json and body-motion-types.json")
    lanes = json.loads(deploy.read_text(encoding="utf-8")).get("rows") or []
    typed = json.loads(motion.read_text(encoding="utf-8")).get("bodies") or []
    by_pid = {entry.get("pid"): entry for entry in typed}

    rows = []
    for lane in lanes:
        measured = by_pid.get(lane.get("pid")) or {}
        rows.append({"civilian": lane.get("civilian"),
                     "type": lane.get("expected_type"),
                     "pid": lane.get("pid"),
                     "mean_delta": measured.get("mean_delta"),
                     "lift_span": measured.get("lift_span"),
                     "character": (EXPECTED.get(str(lane.get("expected_type"))) or {})
                     .get("character")})
    measured_rows = [row for row in rows if row.get("mean_delta") is not None]
    # Fastest gets rank 1. Ranking the measured cadence and comparing it to the intended ranking
    # says whether the types differ *in the right direction*, which a spread alone does not.
    ordered = sorted(measured_rows, key=lambda row: row["mean_delta"], reverse=True)
    for position, row in enumerate(ordered, start=1):
        row["measured_rank"] = position
    for row in measured_rows:
        row["expected_rank"] = (EXPECTED.get(str(row.get("type"))) or {}).get("rank")
        row["rank_matches"] = row["measured_rank"] == row["expected_rank"]

    report = {"schema": "popit.body-motion-by-type/1", "rows": rows,
              "all_ranked_as_intended": (bool(measured_rows)
                                         and all(row["rank_matches"] for row in measured_rows))}
    out = OWN / "body-motion-by-type.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'civilian':10s} {'type':9s} {'mean d':>8} {'lift':>5} {'rank':>5} "
          f"{'want':>5} character")
    for row in sorted(rows, key=lambda entry: entry.get("mean_delta") or 0, reverse=True):
        print(f"  {str(row['civilian']):10s} {str(row['type']):9s} "
              f"{str(row.get('mean_delta')):>8} {str(row.get('lift_span')):>5} "
              f"{str(row.get('measured_rank')):>5} {str(row.get('expected_rank')):>5} "
              f"{str(row.get('character'))[:34]}")
    print(f"\n  all_ranked_as_intended={report['all_ranked_as_intended']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
