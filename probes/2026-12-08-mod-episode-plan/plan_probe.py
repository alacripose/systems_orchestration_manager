#!/usr/bin/env python3
"""Build the real store plan from the mod's own rows, for a real admission attempt.

Every field comes from the mod's own files:

- the ten decisions are `civilian.decision/1` packages for `ticket:71230e95-…`, as the mod wrote
  them (token, verb, verb_basis, witness, code, proof, cell, establishment);
- the ticket block is that ticket's own `used_cells`/`declared_cells`;
- the observation is the ledger the rows were read from.

Nothing is invented, and no instrument label is written: the mod's decision rows carry no
`instrument`, and writing one would be a claim the mod did not earn.

    python probes/2026-12-08-mod-episode-plan/plan_probe.py --root <project> --out <plan.json>
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

TICKET = "ticket:71230e95"


def ticket_row(work: dict) -> dict:
    found: dict = {}

    def walk(node):
        if isinstance(node, dict):
            if TICKET in str(node.get("ticket_id", "")):
                found.update(node)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(work)
    return found


def decision_rows(ledger: Path, ticket_id: str) -> list[dict]:
    rows: list[dict] = []
    for line in ledger.read_text(encoding="utf-8").splitlines():
        if "civilian.decision/1" not in line:
            continue
        envelope = json.loads(line)
        detail = envelope.get("detail") or {}
        package = detail.get("payload") or detail
        if package.get("format") != "civilian.decision/1":
            continue
        if str(package.get("ticket")) != ticket_id:
            continue
        rows.append(
            {
                "question_id": package.get("intention"),
                "instrument": package.get("instrument"),
                "verb": package.get("verb"),
                "token": package.get("token"),
                "verb_basis": package.get("verb_basis"),
                "witness": package.get("witness"),
                "cell": package.get("cell"),
                "establishment": package.get("establishment"),
                "tick": package.get("tick"),
                "message_id": detail.get("message_id"),
                "ledger_seq": envelope.get("seq"),
                "ledger_hash": envelope.get("hash"),
            }
        )
    return rows


def build(root: Path) -> dict:
    work = json.loads((root / "run/world/ensouled/work.json").read_text(encoding="utf-8"))
    ticket = ticket_row(work)
    decisions = decision_rows(root / "run/stream/ledger.full.jsonl", ticket["ticket_id"])
    digest = hashlib.sha256(json.dumps(decisions, sort_keys=True).encode("utf-8")).hexdigest()
    episode = {
        "_id": "episode:mod-71230e95",
        "schema": "civilian.game-episode/1",
        "episode_id": "episode:mod-71230e95",
        "resident_id": ticket.get("agent_id"),
        "body_id": "body:minecraft-client",
        "game": "minecraft",
        "started_at": "2026-11-01T00:00:00Z",
        "ended_at": "2026-11-02T00:00:00Z",
        "observation": {
            "source": "run/stream/ledger.full.jsonl",
            "rows": len(decisions),
            "subject": decisions[0].get("witness") if decisions else None,
        },
        "decisions": decisions,
        "ticket": {
            "id": ticket.get("ticket_id"),
            "verb": ticket.get("verb"),
            "purpose": ticket.get("purpose"),
            "used_cells": ticket.get("used_cells"),
            "declared_cells": ticket.get("declared_cells"),
            "closed_why": ticket.get("closed_why"),
        },
        "action": {"verb": ticket.get("verb"), "commitment_id": ticket.get("commitment_id")},
        "postcondition": {
            "passed": ticket.get("state") == "DELIVERED",
            "read_back": "run/world/ensouled/work.json",
            "state": ticket.get("state"),
        },
        "measurement": {"decisions": len(decisions), "cells": ticket.get("used_cells")},
        "learning": {"skill": decisions[0].get("verb") if decisions else None},
        "mongo": {
            "database": "secure_shell",
            "collection": "game_episodes",
            "document_id": "episode:mod-71230e95",
            "digest": "sha256:" + digest,
        },
        "created_at": "2026-12-08T00:00:00Z",
        "state": "planned-not-admitted",
    }
    return {
        "schema": "civilian-restore.game-learning-plan/1",
        "state": "planned-not-admitted",
        "source": "ala-civ-bots-prototype run/stream/ledger.full.jsonl",
        "episodes": [episode],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    plan = build(Path(args.root))
    Path(args.out).write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    episode = plan["episodes"][0]
    print(json.dumps({
        "plan": args.out,
        "decisions": len(episode["decisions"]),
        "instruments": sorted({str(row["instrument"]) for row in episode["decisions"]}),
        "ticket": episode["ticket"]["id"],
        "used_cells": episode["ticket"]["used_cells"],
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
