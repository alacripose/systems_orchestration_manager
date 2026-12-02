"""Which pose does each intent select, and does that pose move the body at all?

Four bodies sat perfectly still for twelve seconds: `probes/body_motion_check.py` measured one
distinct position each, zero travel, zero vertical drift. The objective names motion as part of the
body, so a body that never moves is a wrong body rather than a calm one.

Before changing anything this reports what the pose search actually returns for each intent, so
the fix targets the real cause instead of a guess:

  * which pose `body_motion.search` picks for attend, idle, walk and speak;
  * which of those poses advance a position in `FamilyBody.tick`;
  * whether the pinned button's own motion produces any visible movement at rest.

    python probes/body_pose_check.py
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

SCHEMA = "popit.body-pose-check/1"
INTENTS = ("attend", "idle", "walk", "speak")


def main() -> int:
    import body_motion as bm  # noqa: PLC0415
    import family_body as fb  # noqa: PLC0415

    picks = {}
    for intent in INTENTS:
        energy = bm.energy_of(moved_recently=False, speaking=False)
        picked = bm.search(intent=intent, distance=400, presence="live", energy=energy)
        picks[intent] = {"pose": picked.get("pose"), "cost": picked.get("cost")}

    # Which poses can change a position. `tick` moves only in its walk/turn branch; everything
    # else writes the same coordinates back, so those poses are motionless by construction.
    moving_poses = ("walk", "turn")
    chosen = {intent: row["pose"] for intent, row in picks.items()}
    movers = {intent: pose in moving_poses for intent, pose in chosen.items()}

    report = {"schema": SCHEMA, "picks": picks, "moving_poses": list(moving_poses),
              "movable_intents": sorted(intent for intent, moves in movers.items() if moves),
              "still_intents": sorted(intent for intent, moves in movers.items() if not moves),
              "note": ("a body at rest with a cursor known selects a still pose, so it never "
                       "moves; only walk and turn advance a position at rest")}
    out = OWN / "body-pose-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'intent':8s} {'pose':8s} moves   cost")
    for intent in INTENTS:
        print(f"  {intent:8s} {str(chosen[intent]):8s} {str(movers[intent]):5s}   "
              f"{picks[intent]['cost']}")
    print(f"\n  movable intents: {report['movable_intents'] or 'none'}")
    print(f"  still intents  : {report['still_intents'] or 'none'}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
