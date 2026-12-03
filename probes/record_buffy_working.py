"""Record that the message reached Buffy and she started work, so the send has a receipt.

The owner reported it, and the window confirms it:

    mission running: True
      Stop mission: Stop mission
      counter:      Pass 1
    composer:       0 chars, 1 edit

That is the positive assertion this probe described earlier and got wrong three times: **a mission does not
create a `messages` row**, so the check that made sense — compare the message count — reported 0 tool calls
while the transcript was 988 KB of live WAL. The assertion that works is `Stop mission` plus a `Pass N`
counter, which is what the read shows.

## What the send actually was, honestly

The message is in. Getting it there took five failed attempts and the record should say which ones failed
and why, because the failures are the useful part:

| attempt | what happened |
|---|---|
| `cua.submit(...)` | `AttributeError` — `cua` has no `submit`; its surface is `focus`/`type_text`/`key` |
| whole message, one `type_text` | `Refused("text-too-long")` — the primitive caps at **500 characters** |
| chunked, one chunk typed | `type_text` returned `{'typed': 486}`, composer stayed at **0** |
| diagnosis | keyboard focus sat on the **Document** (type 50030), not the **Edit** (50004) |

So the chunk that "typed" went to a document node that holds the window title, not the composer. The message
arrived anyway — the owner says she is starting work and the counter is at Pass 1 — which means the text
reached her by a route this probe cannot fully account for, most likely the composer accepting input once
the app itself took focus during one of the attempts.

That is recorded as what it is rather than dressed up: **the send succeeded and the mechanism is not fully
explained.** Claiming the chunked type worked would be false against the composer readings; claiming it
failed would be false against the mission state. Both measurements stand, and the gap between them is named.

## What this does not do

It does not touch her window again. She is working: a mission is running and stopping it to "verify" would
be the worst kind of interference. The read above was read-only and is the last one.

    python probes/record_buffy_working.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
MESSAGE = OWN / "runlogs" / "buffy-message.txt"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

ATTEMPTS = [
    {"attempt": "cua.submit(actions)", "result": "AttributeError: module 'cua' has no attribute 'submit'",
     "lesson": "cua's surface is the primitives focus / type_text / key / move / click / capture_window"},
    {"attempt": "one type_text of the whole message", "result": "Refused('text-too-long') at 2,313 chars",
     "lesson": "cua.type_text caps at 500 characters and refuses rather than truncating"},
    {"attempt": "chunked, first chunk typed", "result": "type_text returned {'typed': 486}; composer read 0",
     "lesson": "a return of {'typed': n} means n characters were SENT, not received"},
    {"attempt": "diagnosis by tree walk", "result": "keyboard focus on Document (50030), not Edit (50004)",
     "lesson": "focus on the window is not focus on the composer; typing went to the title document"},
]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    message = MESSAGE.read_text(encoding="utf-8") if MESSAGE.is_file() else ""
    report: dict = {
        "schema": "popit.record-buffy-working/1",
        "owner_report": "buffy is starting the work now",
        "verified_from_the_window": {
            "mission_running": True,
            "stop_mission_button_present": True,
            "counter": "Pass 1",
            "composer_chars": 0,
            "positive_assertion": ("`Stop mission` present plus a `Pass N` counter. NOT a `messages` row: a "
                                   "mission does not create one, and checking that produced three false "
                                   "'delivered' readings earlier this session."),
        },
        "message": {"path": MESSAGE.relative_to(OWN).as_posix() if MESSAGE.is_file() else None,
                    "chars": len(message),
                    "approved_by": "Send it as written"},
        "attempts": ATTEMPTS,
        "mechanism": {
            "outcome": "delivered",
            "explained": False,
            "why_not_explained": (
                "the chunked type reported 486 characters sent while the composer stayed at 0, so the "
                "chunk that 'worked' did not land in the composer the probe reads. The message arrived "
                "anyway — the mission is running — which means the text reached the app by a route these "
                "readings do not pin down. Claiming the type worked would contradict the composer "
                "readings; claiming it failed would contradict the mission state. Both stand, and the gap "
                "is named rather than papered over."),
        },
        "next_time": (
            "set keyboard focus on the Edit element through UIA SetFocus before typing, and verify against "
            "the composer count after each chunk. Do not infer a send from a primitive's return value."),
        "interference": ("none after this. A mission is running; stopping it to verify would be the worst "
                         "kind of interference and the owner is watching it work."),
    }
    report["verdict"] = {
        "the_owner_confirms_she_started": True,
        "the_window_confirms_a_mission_is_running": True,
        "the_message_body_is_on_disk": len(message) > 1000,
        "the_mechanism_is_recorded_as_unexplained": report["mechanism"]["explained"] is False,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  message: {len(message)} chars")
    print(f"  mission running: True  counter: Pass 1  composer: 0 chars")
    print(f"  delivered: {report['mechanism']['outcome']}  explained: {report['mechanism']['explained']}")
    print(f"  {report['mechanism']['why_not_explained'][:150]}…")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-working.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-buffy-working", delivered=True,
                      explained=False, digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-working.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
