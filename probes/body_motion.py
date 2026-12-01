"""Motion matching for a civilian body: pick the pose that fits, never roll a die.

The reference is Ubisoft's motion matching (For Honor, GDC 2016): keep a corpus of poses, and
every frame search for the pose whose features best match the character's current state and
destination. No transition table, no `random.choice`, no lookup from intent to animation.

Rescaled to a body that has eight presence coordinates and a few states, the corpus is small
and the search is free, so no network is needed (Learned Motion Matching exists because the
database got too big to query, and that is not this problem).

A pose row carries the features the search compares against:

    intent     one of idle, walk, attend, speak
    distance   how far the body is from what it is attending to, bucketed
    presence   live or stale
    energy     how recently the body changed what it was doing

The distance is a weighted sum of feature mismatches. It is deterministic: the same state
always selects the same pose, so a body's behaviour is reproducible from its input frame.
"""
from __future__ import annotations

import math

# The authored corpus. Each row is a pose a civilian body can hold. Costs are the search
# weights, not animation priorities: a feature that matters more moves the selection more.
CORPUS: list[dict] = [
    {"pose": "rest", "intent": "idle", "distance": "any", "presence": "any", "energy": "low"},
    {"pose": "walk", "intent": "walk", "distance": "any", "presence": "any", "energy": "high"},
    {"pose": "sit", "intent": "idle", "distance": "near", "presence": "any", "energy": "low"},
    {"pose": "look", "intent": "attend", "distance": "far", "presence": "any", "energy": "any"},
    {"pose": "turn", "intent": "attend", "distance": "near", "presence": "any", "energy": "high"},
    {"pose": "speak", "intent": "speak", "distance": "any", "presence": "live", "energy": "any"},
    {"pose": "wait", "intent": "speak", "distance": "any", "presence": "stale", "energy": "any"},
    {"pose": "withdraw", "intent": "any", "distance": "any", "presence": "stale", "energy": "any"},
]

WEIGHTS = {"intent": 3.0, "distance": 1.4, "presence": 2.6, "energy": 0.8}

# A stale presence is not a preference the body may spend: a body whose probe has lapsed is
# withdrawn by name whatever else it wanted to do. This is the same rule the desk applies to
# a receipt, expressed as a hard constraint rather than a heavy weight, because a heavy
# weight can still be outvoted by a cheap intent match.
HARD_CONSTRAINTS = {"presence": {"stale": "withdraw"}}


def _bucket_distance(distance: float) -> str:
    if distance is None:
        return "any"
    if distance < 260.0:
        return "near"
    return "far"


def _feature_cost(pose_value: str, actual: str) -> float:
    """`any` matches anything; an exact match is free; a mismatch costs one."""
    if pose_value == "any" or actual == "any" or pose_value == actual:
        return 0.0
    return 1.0


def search(*, intent: str, distance: float | None, presence: str, energy: str) -> dict:
    """Nearest pose in the corpus. Ties break by corpus order, so the result is stable."""
    actual = {"intent": intent, "distance": _bucket_distance(distance),
              "presence": presence, "energy": energy}
    # Hard constraints first: a stale probe withdraws the body before any pose is chosen.
    for feature, table in HARD_CONSTRAINTS.items():
        pose = table.get(actual[feature])
        if pose:
            return {"pose": pose, "cost": 0.0, "features": actual, "corpus": len(CORPUS),
                    "constraint": f"{feature}={actual[feature]}"}
    best: dict | None = None
    best_cost = math.inf
    for row in CORPUS:
        cost = sum(WEIGHTS[feature] * _feature_cost(row[feature], actual[feature])
                   for feature in WEIGHTS)
        if cost < best_cost:
            best, best_cost = row, cost
    return {"pose": (best or {}).get("pose", "rest"), "cost": round(best_cost, 3),
            "features": actual, "corpus": len(CORPUS)}


def energy_of(*, moved_recently: bool, speaking: bool) -> str:
    return "high" if (moved_recently or speaking) else "low"


if __name__ == "__main__":
    import json
    for case in (
        {"intent": "idle", "distance": None, "presence": "live", "energy": "low"},
        {"intent": "attend", "distance": 120.0, "presence": "live", "energy": "high"},
        {"intent": "attend", "distance": 900.0, "presence": "live", "energy": "low"},
        {"intent": "speak", "distance": None, "presence": "live", "energy": "high"},
        {"intent": "speak", "distance": None, "presence": "stale", "energy": "low"},
        {"intent": "idle", "distance": None, "presence": "stale", "energy": "low"},
    ):
        print(case, "->", json.dumps(search(**case)))
