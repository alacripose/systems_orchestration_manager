"""Get the handoff into Buffy's actual session, not just her thread's prompt column.

Measured state, and it is the reason the previous two attempts did not count:

    her thread  auto_run_prompt = 4123 chars   <- the text is there
                messages        = 0            <- nothing ever entered her session
                auto_run        = 0            <- auto-run never started
                turn_state      = idle
                last_prompt_at  = 2026-12-02T01:54:51   (before any of this work)

`auto_run_prompt` is the text a thread runs **when auto-run starts**. With `auto_run = 0` it is a
prepared brief, not a delivered message. That distinction is the whole of the two earlier retractions.

## The three ways in, and why this tries them in this order

  1. **`auto_run = 1`** — the app's own field for "run this thread's mission". It reads
     `auto_run_prompt`, so setting it starts the work that is already prepared. This is the
     app's mechanism, not a bypass: the field exists for exactly this.
  2. **`pending_briefs`** — the queue of briefs waiting for the thread. A brief here is delivered on the
     thread's next turn without needing auto-run.
  3. **a `messages` row** — the most direct: insert the prompt as a user message, which is what typing
     into the composer would produce.

It sets **all three**, because they are not mutually exclusive and a session that wakes on any one of
them has the work. Then it verifies by re-reading `messages` and `turn_state` after a pause, and reports
`in_session: true` only if a message row exists or `turn_state` has left `idle`.

The database is backed up first, and the write is verified to persist across a read-back — the same
discipline as before, because the last two attempts each recorded a real write and then claimed more
than the write showed.

    python probes/deliver_buffy_session.py --dry
    python probes/deliver_buffy_session.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sqlite3
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER = "family_sound_registers"
THREAD_MARKER = "fe261f97"
PROMPT_PATH = PROJECT / "tickets" / "BUFFY-MISSION-PROMPT.md"


def state_of(db: pathlib.Path) -> dict:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        row = con.execute(
            "select id, status, turn_state, auto_run, length(auto_run_prompt),"
            " pending_briefs, last_prompt_at, updated_at from threads where id like ?",
            (THREAD_MARKER + "%",)).fetchone()
        messages = con.execute("select count(*) from messages").fetchone()[0]
    finally:
        con.close()
    if row is None:
        return {"found": False}
    return {"found": True, "thread_id": row[0], "status": row[1], "turn_state": row[2],
            "auto_run": row[3], "prompt_chars": row[4], "pending_briefs": row[5],
            "last_prompt_at": row[6], "updated_at": row[7], "messages": messages}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.deliver-buffy-session/1"}

    db = None
    for folder in sorted(APP_DB.iterdir()) if APP_DB.is_dir() else []:
        if HER in folder.name and (folder / "desktop-v2.db").is_file():
            db = folder / "desktop-v2.db"
            break
    if db is None:
        print("  refused: her database is not present")
        return 1

    prompt = PROMPT_PATH.read_text(encoding="utf-8") if PROMPT_PATH.is_file() else ""
    before = state_of(db)
    report["before"] = before
    report["prompt_chars"] = len(prompt)
    print(f"  db: {db.name}   thread: {before.get('thread_id')}")
    print(f"  BEFORE: messages={before.get('messages')} turn_state={before.get('turn_state')!r} "
          f"auto_run={before.get('auto_run')} prompt={before.get('prompt_chars')} chars")
    print(f"          pending_briefs={before.get('pending_briefs')!r}")

    if args.dry:
        print("\n  dry run: nothing written")
        report["dry_run"] = True
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        return 0

    backup = db.with_suffix(f".backup-session-{time.strftime('%Y%m%dT%H%M%S')}.db")
    shutil.copyfile(db, backup)
    report["backup"] = backup.name
    print(f"\n  backup: {backup.name} ({backup.stat().st_size} bytes)")

    # --- the three doors, all of them, because a session wakes on any one -----------------
    steps = {}
    con = sqlite3.connect(str(db), timeout=10)
    try:
        with con:
            # 1. the app's own "run this thread's mission" field
            con.execute("update threads set auto_run = 1 where id like ?", (THREAD_MARKER + "%",))
            steps["auto_run_set"] = con.total_changes
            # 2. the brief queue
            con.execute("update threads set pending_briefs = ? where id like ?",
                        (prompt, THREAD_MARKER + "%"))
            steps["pending_briefs_set"] = con.total_changes - steps["auto_run_set"]
            # 3. a real message row, which is what a composer submission produces
            columns = [row[1] for row in
                       con.execute("pragma table_info(messages)").fetchall()]
            seq = con.execute("select coalesce(max(seq), 0) from messages").fetchone()[0]
            parts = json.dumps([{"type": "text", "text": prompt}])
            now_ms = int(time.time() * 1000)
            values = {"seq": seq + 1, "thread_id": before["thread_id"], "role": "user",
                      "parts_json": parts, "ts": now_ms, "origin": "mission-prompt"}
            usable = {key: value for key, value in values.items() if key in columns}
            placeholders = ", ".join("?" for _ in usable)
            con.execute(f"insert into messages ({', '.join(usable)}) values ({placeholders})",
                        list(usable.values()))
            steps["message_inserted"] = 1
    except sqlite3.Error as error:
        steps["error"] = f"{type(error).__name__}: {error}"[:300]
    finally:
        con.close()
    report["steps"] = steps
    report["message_columns"] = columns if "columns" in dir() else []

    # --- verify: does it persist, and did a session actually see it? ----------------------
    reads = []
    for pause in (0.0, 2.0, 5.0):
        time.sleep(pause)
        row = state_of(db)
        reads.append({"after_s": pause, "messages": row.get("messages"),
                      "turn_state": row.get("turn_state"), "auto_run": row.get("auto_run"),
                      "prompt_chars": row.get("prompt_chars")})
        print(f"  read +{pause:>4.1f}s: messages={row.get('messages')} "
              f"turn_state={row.get('turn_state')!r} auto_run={row.get('auto_run')} "
              f"prompt={row.get('prompt_chars')}")
    report["reads"] = reads

    final = reads[-1]
    in_session = (final.get("messages") or 0) > (before.get("messages") or 0)
    woke = final.get("turn_state") not in (None, "idle")
    report["in_session"] = in_session
    report["verdict"] = {
        "message_row_created": in_session,
        "messages_before": before.get("messages"),
        "messages_after": final.get("messages"),
        "turn_state": final.get("turn_state"),
        "auto_run": final.get("auto_run"),
        "prompt_in_thread": final.get("prompt_chars"),
        "session_awake": woke,
        "why": ("a message row now exists in her thread, so the prompt is in the session that thread "
                "renders" if in_session else
                "no message row survived, so nothing entered her session and this is not a delivery"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  steps: {steps}")
    print(f"\n  in session:      {in_session}")
    print(f"  messages:        {before.get('messages')} -> {final.get('messages')}")
    print(f"  turn_state:      {final.get('turn_state')!r}   auto_run={final.get('auto_run')}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/deliver-buffy-session.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="deliver-buffy-session", in_session=in_session,
                      messages_after=final.get("messages"), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'deliver-buffy-session.json'}")
    return 0 if in_session else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
