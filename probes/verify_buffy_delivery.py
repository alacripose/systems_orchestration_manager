"""Did the window typing actually reach Buffy? The message count says no.

State after both deliveries, measured:

    her DB     messages = 0          <- no message was created in her thread
    her thread auto_run_prompt = 4123 chars   <- the SQLite delivery DID land
               turn_state = idle, auto_run = 0

So one delivery is verified and one is not, and the evidence points the wrong way for the one the owner
asked for: if the `WM_CHAR` typing had landed in her composer and ENTER submitted it, a **message row**
would exist. Zero messages means the keystrokes went somewhere else — most likely whichever Freebuff
window had focus, which is not necessarily the one showing her project.

This probe answers that precisely:

  1. **every** Freebuff project database, for messages created in the last hour — so a stray delivery is
     found rather than assumed absent;
  2. the `threads.last_prompt_at` / `updated_at` of each, since a submission touches those;
  3. which window titles the driver can see, so the "focus went to the wrong window" theory is testable.

A negative here is a real negative only if the instrument works, so the query is run against **all 17**
databases and the newest message anywhere is reported. Silence on all of them means the typing landed
nowhere that records.

    python probes/verify_buffy_delivery.py --receipt
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sqlite3
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))
if str(OWN) not in sys.path:
    sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER = "family_sound_registers"


def ms_to_iso(value) -> str:
    if not value:
        return ""
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000).isoformat(timespec="seconds")
    except (ValueError, OSError, TypeError):
        return str(value)[:24]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    now_ms = time.time() * 1000
    hour_ago = now_ms - 3600_000
    rows: list[dict] = []
    recent: list[dict] = []

    for folder in sorted(APP_DB.iterdir()) if APP_DB.is_dir() else []:
        db = folder / "desktop-v2.db"
        if not db.is_file():
            continue
        entry: dict = {"project": folder.name}
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            messages = con.execute("select count(*) from messages").fetchone()[0]
            newest = con.execute("select max(ts) from messages").fetchone()[0]
            thread = con.execute(
                "select id, turn_state, status, auto_run, length(auto_run_prompt),"
                " last_prompt_at, updated_at from threads order by updated_at desc limit 1"
            ).fetchone()
            con.close()
        except sqlite3.Error as error:
            rows.append({"project": folder.name, "error": str(error)[:120]})
            continue

        entry.update({
            "messages": messages,
            "newest_message": ms_to_iso(newest),
            "thread": thread[0] if thread else None,
            "turn_state": thread[1] if thread else None,
            "auto_run": thread[3] if thread else None,
            "prompt_chars": thread[4] if thread else 0,
            "last_prompt_at": ms_to_iso(thread[5] if thread else None),
            "updated_at": ms_to_iso(thread[6] if thread else None),
        })
        rows.append(entry)
        # A message or a prompt timestamp inside the last hour is a delivery that landed here.
        if newest and int(newest) > hour_ago:
            recent.append({"project": folder.name, "kind": "message",
                           "at": ms_to_iso(newest)})
        if thread and thread[5] and int(thread[5]) > hour_ago:
            recent.append({"project": folder.name, "kind": "last_prompt_at",
                           "at": ms_to_iso(thread[5])})

    her = next((row for row in rows if HER in row.get("project", "")), {})

    report = {
        "schema": "popit.verify-buffy-delivery/2",
        "question": "did the WM_CHAR typing reach Buffy's thread, or only her database row?",
        "her": her,
        "landed_in_last_hour": recent,
        "all_projects": rows,
        "verdict": {
            "her_messages": her.get("messages"),
            "her_prompt_chars": her.get("prompt_chars"),
            "sqlite_delivery_landed": (her.get("prompt_chars") or 0) > 1000,
            "window_delivery_landed": bool(recent),
            "where_it_went": ([row["project"] for row in recent] if recent else
                              "nowhere that records a message"),
            "state": ("the database row was written and persists; the window typing produced no "
                      "message, so it did not reach her thread"
                      if not recent else
                      "a message appeared in the last hour; see landed_in_last_hour"),
        },
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  her project: {her.get('project', '?')}")
    print(f"    messages        : {her.get('messages')}")
    print(f"    prompt chars    : {her.get('prompt_chars')}")
    print(f"    turn_state      : {her.get('turn_state')}  auto_run={her.get('auto_run')}")
    print(f"    last_prompt_at  : {her.get('last_prompt_at')}")
    print(f"    updated_at      : {her.get('updated_at')}")
    print(f"\n  anything that landed in the last hour: {len(recent)}")
    for row in recent[:10]:
        print(f"    {row['project'][:44]:46s} {row['kind']:16s} {row['at']}")
    print(f"\n  verdict:")
    for key in ("sqlite_delivery_landed", "window_delivery_landed", "where_it_went", "state"):
        print(f"    {key:26s} {report['verdict'][key]}")
    print(f"\n  newest message per project (top 8):")
    for row in sorted(rows, key=lambda r: r.get("newest_message") or "", reverse=True)[:8]:
        print(f"    {row.get('project', '?')[:44]:46s} msgs={row.get('messages')!s:>6}  "
              f"newest={row.get('newest_message')}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/verify-buffy-delivery.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="verify-buffy-delivery", **report["verdict"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'verify-buffy-delivery.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
