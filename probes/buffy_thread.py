"""Read Buffy's own Freebuff thread, and find the mission-prompt mechanism on it.

The delivery-surface probe found the thing that matters: her project **is** a Freebuff project.

    family_sound_registers-1ef433df-e49f-471b-ac9d-9a9b29fe5837   threads=1  messages=0

and the `threads` table carries fields that exist for exactly the job the owner named:

    auto_run            auto_run_scope      auto_run_effort      auto_run_prompt
    auto_run_started_at auto_run_pass_count auto_run_refinement_count
    auto_run_decision_count                  pending_briefs
    turn_state          status              last_prompt_at       workspace_epoch

`auto_run_prompt` is the mission prompt: the text a thread runs itself on. `pending_briefs` is the
queue of briefs waiting for it. `messages=0` says her thread has **never been prompted** — the project
exists, the folder has 65 tracks and a catalogue, and her session has no work in it.

That is the delivery surface, and it also explains something the owner's correction implied: Buffy has
been working through a different session (or through the harness directly) rather than this one.

## What this reads, and what it deliberately does not do

It reads her thread row, the `auto_run_prompt` of **other** threads (to learn the format from real
examples rather than invent one), and the schema version of the store. It does **not** write: a
mission prompt is a message to another agent, and the shape of it must be shown before it is sent.

Writing into a live application's SQLite while the app holds it is also the wrong mechanism unless the
app has no route — the app caches thread state in memory, so a bare `UPDATE` can be overwritten on the
next autosave. So the last thing this measures is whether the app exposes a route, and the report says
which of the two is real.

    python probes/buffy_thread.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sqlite3
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER = "family_sound_registers"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    findings: dict = {"her_project": HER, "databases": []}

    for folder in sorted(APP_DB.iterdir()) if APP_DB.is_dir() else []:
        db = folder / "desktop-v2.db"
        if not db.is_file():
            continue
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            con.row_factory = sqlite3.Row
        except sqlite3.Error:
            continue

        rows = con.execute(
            "select id, title, status, turn_state, auto_run, auto_run_scope, auto_run_effort,"
            " auto_run_prompt, auto_run_started_at, auto_run_pass_count, last_prompt_at,"
            " last_turn_outcome, pending_briefs, project_path, created_at, updated_at"
            " from threads").fetchall()

        entry = {"project": folder.name, "threads": []}
        for row in rows:
            prompt = row["auto_run_prompt"]
            entry["threads"].append({
                "id": row["id"], "title": row["title"], "status": row["status"],
                "turn_state": row["turn_state"],
                "auto_run": row["auto_run"], "auto_run_scope": row["auto_run_scope"],
                "auto_run_effort": row["auto_run_effort"],
                # The prompt itself is shown in full for her thread, and as a shape for others: a
                # mission prompt is a message, and the format is the evidence.
                "auto_run_prompt": (prompt if HER in folder.name
                                    else (prompt[:160] if prompt else None)),
                "auto_run_prompt_bytes": len(prompt.encode("utf-8")) if prompt else 0,
                "auto_run_started_at": row["auto_run_started_at"],
                "auto_run_pass_count": row["auto_run_pass_count"],
                "last_prompt_at": row["last_prompt_at"],
                "last_turn_outcome": row["last_turn_outcome"],
                "pending_briefs": row["pending_briefs"],
                "project_path": row["project_path"],
                "created_at": row["created_at"], "updated_at": row["updated_at"],
            })
        con.close()
        findings["databases"].append(entry)

    # Other threads with a real prompt are the format examples, and they are worth naming.
    examples = []
    for entry in findings["databases"]:
        for thread in entry["threads"]:
            if thread["auto_run_prompt_bytes"] > 0 and HER not in entry["project"]:
                examples.append({"project": entry["project"],
                                 "bytes": thread["auto_run_prompt_bytes"],
                                 "prefix": (thread["auto_run_prompt"] or "")[:200]})
    findings["prompt_examples"] = examples[:6]

    her = [thread for entry in findings["databases"] if HER in entry["project"]
           for thread in entry["threads"]]
    findings["her_threads"] = her

    report = {"schema": "popit.buffy-thread/1",
              "owner_instruction": "tell her about it with a mission prompt on the desktop app",
              "findings": findings,
              "verdict": {
                  "her_project_in_app": bool(her),
                  "her_threads": len(her),
                  "her_threads_with_a_prompt": sum(1 for t in her
                                                   if t["auto_run_prompt_bytes"] > 0),
                  "other_threads_with_a_prompt": len(examples),
                  "mission_prompt_field": "threads.auto_run_prompt",
                  "delivery_decision": ("write a mission prompt to her thread, or hand the text to the "
                                        "owner if the app has no route and the store is live"),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  her project: {HER}")
    for thread in her:
        print(f"    thread {thread['id'][:18]}  status={thread['status']!r} "
              f"turn_state={thread['turn_state']!r}")
        print(f"      auto_run={thread['auto_run']!r} scope={thread['auto_run_scope']!r} "
              f"effort={thread['auto_run_effort']!r}")
        print(f"      prompt bytes={thread['auto_run_prompt_bytes']}  "
              f"started={thread['auto_run_started_at']!r}")
        print(f"      last_prompt_at={thread['last_prompt_at']!r}  "
              f"outcome={thread['last_turn_outcome']!r}")
        print(f"      pending_briefs={thread['pending_briefs']!r}")
        print(f"      project_path={thread['project_path']!r}")
        print(f"      created={thread['created_at']!r} updated={thread['updated_at']!r}")
        if thread["auto_run_prompt"]:
            print(f"      PROMPT: {thread['auto_run_prompt'][:400]}")
    print(f"\n  other threads with a real prompt: {len(examples)}")
    for row in examples:
        print(f"    {row['project'][:40]:42s} {row['bytes']:>6} B  {row['prefix'][:90]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-thread.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="buffy-thread", **report["verdict"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-thread.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
