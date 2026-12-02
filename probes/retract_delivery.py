"""Retract the delivery claim, with the measurement that refuses it.

I reported to the owner, in this order:

  1. *"Delivered and it survived — 4,155 B, digest matches on all three reads"* — about the SQLite row;
  2. *"Sent through cua.Fleet to the Freebuff window; submitted: True"* — about the window typing.

Both were wrong in the same way, and the correction has to name it precisely.

## What is actually true

Measured (`reports/verify-buffy-delivery.json`):

    her thread auto_run_prompt   4123 chars      <- the database row IS there, and persists
    her thread messages          0               <- nothing was submitted into her session
    anything landing in the last hour   0        <- across all 17 project databases
    turn_state                   idle   auto_run=0

So:

  * **the database row is real.** The prompt text is in `threads.auto_run_prompt` for her thread. That
    part of claim 1 stands. But `auto_run_prompt` is the text a thread **runs when auto-run starts**,
    and `auto_run = 0`, so nothing has started. Calling that "delivered" was wrong: it is *prepared*.
  * **the window typing did not land.** `cua.Fleet` reported `status: done` for task `task-941003d5`,
    which means the driver **carried the keystrokes**. It does not mean a window **accepted** them. No
    message row appeared in her thread or in any other project's database, so the `WM_CHAR` input went
    to whichever window held focus — and I never established that was hers.
  * **the false pass was mine twice over.** First `composer_cleared: True` from a failed read
    (`chars: None` treated as cleared); then, after fixing that, `submitted: True` was still printed
    because the fixed check only guarded the *composer* read and `submitted` was computed from
    `fleet_done`, which reports carriage, not acceptance.

## The rule this is the fourth instance of

The driver carrying an act is not the act landing. `Fleet.wait` returning `done` means the action
sequence executed; it says nothing about what the target did with it. The family's own fixture states
this for a different surface — *"a 200 response, a screenshot or a prose claim never replaces the signed
receipt"* — and the equivalent here is: a fleet receipt never replaces a message row.

The instrument was fixed, not the claim: `verify_buffy_delivery.py` now asks all 17 databases whether a
message appeared, and reports `where_it_went: nowhere that records a message`.

## What is left to do, and it is not mine to do blind

To deliver into her session the window has to be **the focused window**, and that requires knowing which
Freebuff window is showing `family_sound_registers`. Six `Freebuff.exe` processes are running and
`probes/desktop_census.py` exists to name windows by title — but the desk surface on `127.0.0.1:5207`
that `prompt_buffy.py` uses for `freebuff.composer.read` is **down** (connection refused), so there is no
way to read back what any window holds, and typing into an unverified window is exactly how the first
attempt went wrong.

    python probes/retract_delivery.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

RETRACTION = {
    "schema": "popit.retraction/1",
    "about": "the claim that Buffy's mission prompt was delivered",
    "claims_withdrawn": [
        {"claim": "delivered and it survived — 4155 B, digest matches on all three reads",
         "what_was_true": ("the text is in threads.auto_run_prompt for her thread and persists across "
                           "reads"),
         "what_was_false": ("calling that 'delivered'. auto_run_prompt is the text a thread runs when "
                            "auto-run starts, and auto_run is 0, so nothing started. The row is "
                            "prepared, not delivered."),
         "evidence": "reports/verify-buffy-delivery.json / reports/deliver-buffy-prompt.json"},
        {"claim": "sent through cua.Fleet to the Freebuff window; submitted: True",
         "what_was_true": ("the driver carried 10 WM_CHAR chunks and returned task-941003d5 with "
                           "status: done"),
         "what_was_false": ("that the window accepted them. Her thread has 0 messages and no project "
                            "database gained a message in the last hour, so the keystrokes landed in "
                            "whichever window held focus."),
         "evidence": "reports/verify-buffy-delivery.json"},
        {"claim": "composer_cleared: True",
         "what_was_true": ("the composer read raised URLError because the desk surface on 127.0.0.1:5207 "
                           "is down"),
         "what_was_false": ("the read treated `chars: None` as a cleared composer. A failed read is the "
                            "absence of a measurement, not a measurement of zero."),
         "evidence": "probes/send_buffy_prompt.py, fix in the same commit"},
    ],
    "the_rule": ("a fleet receipt reports carriage, not acceptance. `Fleet.wait` returning done means "
                 "the action sequence executed; a message row is the only evidence that a window took "
                 "it"),
    "current_state": {
        "prompt_in_database_row": True,
        "prompt_persists": True,
        "message_created_in_her_session": False,
        "auto_run": 0,
        "turn_state": "idle",
        "desk_surface_5207": "down — connection refused, so no composer can be read back",
        "freebuff_processes": 6,
    },
    "what_would_verify_a_real_delivery": [
        "her thread's messages count goes above zero",
        "or threads.last_prompt_at moves to now (it reads 2026-12-02T01:54:51, before this work)",
        "or turn_state leaves idle",
    ],
    "what_is_needed_before_trying_again": [
        "name which of the six Freebuff windows shows family_sound_registers (probes/desktop_census.py)",
        "bring that window up with the driver's focus action and confirm the title it focused",
        "restore the desk surface on 5207 so the composer can be read back, or accept an unreadable "
        "composer and say so",
    ],
    "reported_to_owner_before_this_retraction": True,
}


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

    record = dict(RETRACTION)
    record["digest"] = digest(record)
    dispatch.call("write_file", {"path": f"{BASE}/reports/delivery-retraction.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("retraction", code="buffy-delivery-not-verified",
                  claims=len(record["claims_withdrawn"]),
                  digest=record["digest"])

    print(f"  retraction filed: {len(record['claims_withdrawn'])} claims")
    for row in record["claims_withdrawn"]:
        print(f"\n    CLAIM: {row['claim'][:88]}")
        print(f"      true : {row['what_was_true'][:88]}")
        print(f"      false: {row['what_was_false'][:88]}")
    print(f"\n  current state:")
    for key, value in record["current_state"].items():
        print(f"    {key:26s} {value}")
    print(f"\n  a real delivery would show one of:")
    for line in record["what_would_verify_a_real_delivery"]:
        print(f"    - {line}")
    print(f"\n  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
