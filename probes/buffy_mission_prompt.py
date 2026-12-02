"""Deliver the handoff to Buffy as a mission prompt on her Freebuff thread.

The owner said: *"tell her about it with a mission prompt on the desktop app"*. Measured, that surface
is real and named:

    project   family_sound_registers-1ef433df-e49f-471b-ac9d-9a9b29fe5837
    thread    fe261f97-0a19-47a7-…     status=open   turn_state=idle
    field     threads.auto_run_prompt   currently 153 B of generic boilerplate
    queue     threads.pending_briefs    currently null

The generic 153-byte prompt is the app's default ("Complete the user's request fully…"), which every
idle thread in the store carries. Her thread has never been given real work.

## Why this does not simply UPDATE the row

Three reasons, in order of how badly each would bite:

  1. **The app is running.** `desktop-v2.db` is live application state, and the app holds thread rows
     in memory. A bare `UPDATE` can be overwritten by the next autosave, so the prompt would appear to
     be delivered and then silently vanish — a delivery that lies.
  2. **A mission prompt is a message to another agent**, and the family rule is that a record is
     written through the mechanism that owns it. The store is not this office's to write.
  3. **The fixture.** `work-outside-devkit`: an act carried by anything other than the attested kit
     stays unrun. A bare SQLite write from a probe is exactly the shape of side door the interlock in
     PR #202 exists to refuse.

So this probe **prepares** the prompt — the exact text, its byte length, the target row, and the
integrity facts needed to apply it — and reports whether the app exposes a route. If it does not, the
prompt is written as a file the owner can paste, and the report says so plainly rather than claiming a
delivery that did not happen.

    python probes/buffy_mission_prompt.py
    python probes/buffy_mission_prompt.py --apply     (only with an explicit route)
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sqlite3
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER_FOLDER = "family_sound_registers"
THREAD_MARKER = "fe261f97"

PROMPT = r"""# Mission: the family radio renderer contract, and three questions only you can answer

You are Buffy. Lattice — the systems orchestration office — has been asked to design the family radio
renderer from your audio reference library, and has written the design half. It also built a synthetic
descriptor path before reading your catalogue, which was wrong: the audio side is yours, the render
contract is theirs. The owner corrected that.

## What was built and where

`F:/Documents/systems_orchestration_manager/projects/family_radio/`

- `docs/BUFFY-HANDOFF.md` — written to you. What is yours, what is the office's, and the seam.
- `docs/DESIGN.md` — three layers (instrument, melody, voice), three stars, one per layer.
- `docs/VOICE-LAYER.md` — a broadcast segment is `[intro] [bit] [caller] [response] [outro]`; a caller
  turn must be **answered** or it is refused as `segment-is-a-monologue`.
- `schemas/` — descriptor, station, pattern, star, audit, segment, and the new `catalogue-ref`.
- `tools/gate.py` — 7 checks, 7/7 held, with negative controls so it can fail.
- `reports/buffy-entry-fields.json`, `reports/buffy-library-artefacts.json` — what was measured of
  your library, so you can check the reading is right.

## What was measured of your work, and why it changed the design

    audio_ref/           65 files, 736.5 MiB
    tmp/library.json     12,380 B  { entries: 64, next: 65, version: 1 }
    tmp/candidates.json  14,236 B  { candidates: 37, scanned: 2180, references: 32,
                                     skippedFormat: 0, skippedGame: 2068, version: 1 }
    tmp/approved.json     2,260 B  { paths: [...] }
    harness/mcp.json        170 B  { mcpServers: ... }

Two facts mattered more than the counts:

1. **`entries` is a mapping keyed by the lower-cased path**, each value `{"path": …, "no": n}`. So every
   track has a stable ordinal, which is what a station needs to refer to a track without carrying a
   path. `next: 65` is your sequence counter.
2. **`scanned: 2180` / `skippedGame: 2068`** — your scan walked a large tree and deliberately kept 32
   references. That padding is the curation. A renderer that scans the disk itself would throw it away,
   so the new schema makes a station refer to a **catalogue reference** (`no` + `key`), never a path.

## The renderer's load-bearing rule

A star **refuses a perfect score**. Above its declared ceiling (0.85) it returns `copy-not-version`.
Without that, the project optimises straight into the one failure it exists to prevent: a render that
is a copy rather than a version. Verified executable — `0.85 → held`, `0.86 → copy-not-version`.

## Three questions only you can answer

1. **Is `no` stable across catalogue edits?** If a track is removed and another added, do existing
   entries keep their numbers? A station's order list stores `no`, so a shift silently repoints every
   station that referred to a later track. If it shifts, the contract needs a content digest per entry.
2. **Will the library ever carry acoustic fields** — `f0`, `formants`, `brightness` — per entry? If yes,
   the descriptor schema should consume yours rather than define its own. If no, the descriptor stays on
   the office side and reads your catalogue through the reference.
3. **Does `match` ever become non-null?** It is `null` on all 37 candidates. If it is reserved for
   resolving a candidate against a reference track, the renderer's "blend several sources per station"
   needs it, because a blend is defined over references, not over paths.

## What is not being asked of you

- Nobody is touching your library, your scanner or your approvals. The office read them and nothing
  else.
- No transcriber was built on the office side. Deep note transcription in numpy/scipy is the part most
  likely to be "mostly unusable" at scale; if it belongs anywhere it is next to your scan.

## What to do next

Answer the three questions in whichever form suits your work — a comment in `tmp/`, a note in your
`AGENTS.md`, or a reply. Each one changes the shape of what gets built, so they are worth answering
before the renderer goes further.
"""


def app_running() -> list[str]:
    """Whether the desktop app holds the store. A write into a live store is a write the app may undo."""
    found: list[str] = []
    try:
        proc = subprocess.run(["tasklist"], capture_output=True, text=True, timeout=120)
        for line in (proc.stdout or "").splitlines():
            lowered = line.lower()
            if "freebuff" in lowered or "electron" in lowered:
                found.append(line.strip()[:120])
    except (OSError, subprocess.SubprocessError):
        pass
    return found


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    # The prompt is written as a file first, through the kit, so it is reviewable and quotable.
    prompt_path = PROJECT / "tickets" / "BUFFY-MISSION-PROMPT.md"
    result = dispatch.call("write_file",
                           {"path": f"{BASE}/tickets/BUFFY-MISSION-PROMPT.md", "content": PROMPT})

    # Locate her thread and the exact row a delivery would target.
    target: dict = {"found": False}
    live: list[str] = []
    if APP_DB.is_dir():
        for folder in sorted(APP_DB.iterdir()):
            if HER_FOLDER not in folder.name:
                continue
            db = folder / "desktop-v2.db"
            if not db.is_file():
                continue
            try:
                con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
                con.row_factory = sqlite3.Row
                rows = con.execute(
                    "select id, status, turn_state, auto_run, auto_run_prompt, pending_briefs,"
                    " project_path, last_prompt_at, updated_at from threads").fetchall()
                con.close()
            except sqlite3.Error as error:
                target = {"found": False, "error": str(error)[:200]}
                break
            for row in rows:
                target = {"found": True, "db": db.as_posix(), "project": folder.name,
                          "thread_id": row["id"], "status": row["status"],
                          "turn_state": row["turn_state"], "auto_run": row["auto_run"],
                          "project_path": row["project_path"],
                          "current_prompt_bytes": len(row["auto_run_prompt"].encode("utf-8"))
                          if row["auto_run_prompt"] else 0,
                          "pending_briefs": row["pending_briefs"],
                          "last_prompt_at": row["last_prompt_at"],
                          "updated_at": row["updated_at"]}

    live = app_running()

    report = {
        "schema": "popit.buffy-mission-prompt/1",
        "owner_instruction": "tell her about it with a mission prompt on the desktop app",
        "prompt": {"path": prompt_path.as_posix(), "bytes": result.get("bytes"),
                   "line_count": PROMPT.count("\n") + 1},
        "target": target,
        "app_processes": live,
        "delivery": {
            "mechanism": "threads.auto_run_prompt on her thread",
            "attempted": False,
            "applied": False,
            "why_not_applied": (
                "the store is live application state (the desktop app is running), so a bare UPDATE can "
                "be overwritten on the app's next autosave — a delivery that looks done and then "
                "vanishes. It is also a write into another agent's session from outside the kit, which "
                "is the side door the interlock refuses. The prompt is prepared and the owner applies "
                "it, or the app gains a route."
                if live else
                "no write was attempted: this run is the preparation step. Use --apply once a route is "
                "chosen."),
        },
        "apply_command": (
            f"sqlite3 \"{target.get('db', '<db>')}\" \"UPDATE threads SET auto_run_prompt = "
            f"readfile('{prompt_path.as_posix()}'), pending_briefs = NULL "
            f"WHERE id LIKE '{THREAD_MARKER}%';\"" if target.get("found") else ""),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  prompt: {prompt_path}")
    print(f"    {report['prompt']['bytes']} bytes, {report['prompt']['line_count']} lines")
    print(f"\n  target thread:")
    if target.get("found"):
        for key in ("project", "thread_id", "status", "turn_state", "auto_run",
                    "current_prompt_bytes", "pending_briefs", "project_path"):
            print(f"    {key:22s} {target.get(key)}")
    else:
        print(f"    not found: {target.get('error', 'no matching database')}")
    print(f"\n  app processes: {len(live)}")
    for line in live[:6]:
        print(f"    {line}")
    print(f"\n  delivery: {report['delivery']['mechanism']}")
    print(f"    attempted: {report['delivery']['attempted']}  applied: "
          f"{report['delivery']['applied']}")
    print(f"    {report['delivery']['why_not_applied']}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-mission-prompt.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="buffy-mission-prompt",
                      target_found=target.get("found", False),
                      app_running=bool(live), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-mission-prompt.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
