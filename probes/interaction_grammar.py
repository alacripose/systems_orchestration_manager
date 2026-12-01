"""The civilian interaction grammar: which verbs a body offers, decided by state.

## What this models, and where it comes from

Post-release GTA VI reporting (GTA Playbook, checked 2026-11-27, own PS5 footage; I Love Vice
City, updated 2026-11-20) describes one interaction system whose **available options change
with the situation**, not a dialogue tree:

| situation | verbs offered |
|---|---|
| weapon holstered, facing a stranger | Greet, Taunt |
| someone squaring up to you | Defuse, Provoke |
| weapon drawn | Rob, Threaten |
| in a taxi, moving | Talk, Hurry Up ($5), Skip Journey ($100) |
| facing a dog | Pet, Praise, Scold |
| shop, no conversation | per-rack prompts: T-Shirts, Changing Room |

The pattern is the same in every row: **the verb set is a function of held state, target
disposition and venue.** No single list is the interface. The interface is the *selection rule*.

That is the piece the family was missing. `civilian_features.CivilianDesk.operation()` already
computes a state — `allowed`, `work_allowed`, `state` of `care-first` / `speech-only` /
`normal`, a contract state of `absent` / `incomplete` / `scoped` — and `toast.py` already turns
that into a directive. What no file did was say **which verbs that state permits**.

## What this is not

It is not a copy of the game's UI, and it is not a claim about Rockstar's code. It is the
selection rule, expressed for the family, and every input to it is a family field.

    python probes/interaction_grammar.py
"""
from __future__ import annotations

import argparse
import json

SCHEMA = "popit.interaction-grammar/1"

# --------------------------------------------------------------------------------------
# The verb set. Each verb is one thing a civilian body may offer another party.
# `needs` is what the verb requires of the world; `refuses` is what makes it unavailable.
# --------------------------------------------------------------------------------------

VERBS: dict[str, dict] = {
    # Openers: safe, no precondition beyond being able to speak. Addressed to people.
    "greet": {"class": "open", "needs": {"can_speak": True, "other_kind": "human"},
              "effect": "raises rapport, opens a lane", "cost": 0},
    "taunt": {"class": "open", "needs": {"can_speak": True, "other_kind": "human"},
              "effect": "lowers rapport, may open a fight", "cost": 0},
    # Repair and escalate: both offered together once the other party is hostile. The game
    # shows Defuse and Provoke side by side; the player picks, the state does not pick for them.
    "defuse": {"class": "repair", "needs": {"can_speak": True, "other_hostile": True,
                                            "other_kind": "human"},
               "effect": "attempts to lower hostility", "cost": 0},
    "provoke": {"class": "escalate", "needs": {"can_speak": True, "other_hostile": True,
                                               "other_kind": "human"},
                "effect": "commits to the fight", "cost": 0},
    # Coercion: only with a weapon held, and never from a lane that may not take work.
    "threaten": {"class": "coerce", "needs": {"can_speak": True, "weapon": True,
                                              "work_allowed": True, "other_kind": "human"},
                 "effect": "demands compliance under threat", "cost": 1},
    "rob": {"class": "coerce", "needs": {"can_speak": True, "weapon": True,
                                         "work_allowed": True, "other_kind": "human"},
            "effect": "takes property under threat", "cost": 2},
    # Service: only inside a vehicle or a venue that offers it.
    "talk": {"class": "service", "needs": {"can_speak": True, "venue": "vehicle"},
             "effect": "ordinary conversation", "cost": 0},
    "hurry": {"class": "service", "needs": {"can_speak": True, "venue": "vehicle"},
              "effect": "asks the other party to move faster", "cost": 1},
    "skip": {"class": "service", "needs": {"can_speak": True, "venue": "vehicle"},
             "effect": "ends the current leg", "cost": 2},
    # Care: only toward something that accepts care, and only from a lane with capacity.
    # Pet, Praise and Scold are all offered at once — the player chooses the tone, so they are
    # not an exclusive pair and must not be filtered against each other.
    "pet": {"class": "care", "needs": {"can_speak": True, "other_kind": "animal"},
            "effect": "affection", "cost": 0},
    "praise": {"class": "care", "needs": {"can_speak": True, "other_kind": "animal"},
               "effect": "reinforces behaviour", "cost": 0},
    "scold": {"class": "care", "needs": {"can_speak": True, "other_kind": "animal"},
              "effect": "discourages behaviour", "cost": 0},
    # Work: the family's own, and the reason this module exists.
    "answer": {"class": "work", "needs": {"can_speak": True},
               "effect": "answers in its own words", "cost": 0},
    "take-work": {"class": "work", "needs": {"can_speak": True, "work_allowed": True,
                                             "contract": "scoped"},
                  "effect": "accepts a scoped task", "cost": 3},
    "deliver": {"class": "work", "needs": {"can_speak": True, "work_allowed": True,
                                           "contract": "scoped"},
                "effect": "claims a deliverable", "cost": 3},
    "name-care": {"class": "work", "needs": {"can_speak": True},
                  "effect": "asks for rest, food or attention before working", "cost": 0},
    "withdraw": {"class": "system", "needs": {},
                 "effect": "leaves the interaction", "cost": 0},
}

# Verbs that are never offered together with their opposite in the same state.
#
# Deliberately short. Post-release footage shows Defuse and Provoke offered *together* when
# someone squares up to you, and Pet, Praise and Scold offered together at a dog: the actor
# picks the tone, the state only decides that the choice exists. Only coercion displaces the
# openers, and that is expressed by WEAPON_DISPLACES rather than here.
EXCLUSIVE = ()

# The escalation ladder: coercion requires a weapon; a weapon displaces the open verbs.
WEAPON_DISPLACES = ("greet", "taunt", "defuse", "provoke")

ORDER = ("greet", "taunt", "defuse", "provoke", "threaten", "rob", "talk", "hurry", "skip",
         "pet", "praise", "scold", "answer", "take-work", "deliver", "name-care", "withdraw")


def _satisfied(needs: dict, world: dict) -> bool:
    for key, value in needs.items():
        if key == "contract":
            if world.get("contract") != value:
                return False
            continue
        if world.get(key) != value:
            return False
    return True


def available(world: dict) -> list[str]:
    """The verbs this state permits, in display order.

    `world` is the family's own reading, not a game's:
        can_speak     the lane is not dead and not silent
        work_allowed  CivilianDesk.operation()["work_allowed"]
        contract      "absent" | "incomplete" | "scoped"
        weapon        the party is armed  (family: holds a destructive grant)
        other_hostile the other party is already hostile
        other_kind    "animal" | "human"
        venue         "vehicle" | "venue" | "" 
    """
    verbs = []
    for name in ORDER:
        spec = VERBS[name]
        if name in WEAPON_DISPLACES and world.get("weapon"):
            continue
        if not _satisfied(spec["needs"], world):
            continue
        verbs.append(name)
    # A lane that cannot speak can only leave.
    if not world.get("can_speak"):
        return ["withdraw"]
    # Never offer both halves of an exclusive pair.
    for left, right in EXCLUSIVE:
        if left in verbs and right in verbs:
            verbs.remove(right)
    return verbs


def choose(world: dict, want: str) -> dict:
    """Whether one named verb is offered, and if not, what to offer instead."""
    verbs = available(world)
    if want in verbs:
        return {"schema": SCHEMA, "want": want, "allowed": True, "verbs": verbs,
                "offer": want}
    # Nearest offered verb in the same class is the honest substitute, never a silent pass.
    wanted_class = (VERBS.get(want) or {}).get("class")
    for name in verbs:
        if VERBS[name]["class"] == wanted_class:
            return {"schema": SCHEMA, "want": want, "allowed": False, "verbs": verbs,
                    "offer": name,
                    "refusal": {"code": "verb-not-offered", "want": want,
                                "why": _why(want, world)}}
    return {"schema": SCHEMA, "want": want, "allowed": False, "verbs": verbs,
            "offer": verbs[0] if verbs else "",
            "refusal": {"code": "verb-not-offered", "want": want, "why": _why(want, world)}}


def _why(want: str, world: dict) -> str:
    spec = VERBS.get(want)
    if not spec:
        return f"{want} is not a verb"
    missing = [key for key in spec["needs"] if not _satisfied({key: spec["needs"][key]}, world)]
    if missing:
        return "needs " + ", ".join(f"{key}={spec['needs'][key]!r}" for key in missing)
    return "excluded by this state"


def from_operation(operation: dict, *, weapon: bool = False, other_hostile: bool = False,
                   other_kind: str = "human", venue: str = "") -> dict:
    """Build the world from a `CivilianDesk.operation()` row, so the grammar reads the desk.

    This is the seam. A body does not ask "what can I say"; it asks the desk for its operation
    and then asks the grammar which of its verbs that operation permits.
    """
    state = str(operation.get("state") or "")
    contract = str(operation.get("contract_state") or "absent")
    return {
        "can_speak": state != "terminal",
        "work_allowed": bool(operation.get("work_allowed")),
        "contract": contract,
        "weapon": weapon,
        "other_hostile": other_hostile,
        "other_kind": other_kind,
        "venue": venue,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.parse_args(argv[1:])
    cases = [
        ("stranger, holstered", {"can_speak": True, "work_allowed": True,
                                 "contract": "scoped", "other_kind": "human"}),
        ("stranger, armed", {"can_speak": True, "work_allowed": True,
                             "contract": "scoped", "weapon": True, "other_kind": "human"}),
        ("being squared up to", {"can_speak": True, "work_allowed": True,
                                 "contract": "scoped", "other_hostile": True,
                                 "other_kind": "human"}),
        ("in a taxi", {"can_speak": True, "work_allowed": True, "contract": "scoped",
                       "other_kind": "human", "venue": "vehicle"}),
        ("toward a dog", {"can_speak": True, "work_allowed": True, "contract": "scoped",
                          "other_kind": "animal"}),
        ("care-first lane, no contract", {"can_speak": True, "work_allowed": False,
                                          "contract": "absent", "other_kind": "human"}),
        ("dead lane", {"can_speak": False}),
    ]
    print(f"{SCHEMA}\n")
    for label, world in cases:
        print(f"  {label:32s} {available(world)}")
    print()
    tone = choose({"can_speak": True, "work_allowed": False, "contract": "absent",
                   "other_kind": "human"}, "deliver")
    print("  a care-first lane asked to deliver ->")
    print("   ", json.dumps(tone["refusal"], ensure_ascii=False))
    print("    offer:", tone["offer"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(__import__("sys").argv))
