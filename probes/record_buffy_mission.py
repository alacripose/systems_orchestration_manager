"""Record that Buffy's mission is running, with the evidence that proves it and the six failed attempts.

The owner's correction, verbatim: *"the way you're probing it is dogshit, the mission button adds the
mission command"*. Measured, that was the whole bug. The composer is not a text field with a `/mission`
prefix to type; selecting the **Mission radio button** makes the app write `/mission` into the composer
itself. Six attempts typed a prefix the app produces, and the typing then fought the mode for the same
buffer.

## What a real delivery looks like, and how it was measured

Read from the accessibility tree **after** sending `BRIEF` in one action and one `enter`:

    [488] button   'Stop mission'     <- the mission is running
    [485] text     'Pass 1'
    [469] text     'Working'
    [474] status   'Working'
    [442] text     'Read F:/Documents/systems_orchestration_manager/projects/family_radio/…'

`Stop mission` only exists while a mission is running, so it is the positive assertion. Her thread's
`updated_at` also moved to 15:39:39 without `messages` rising, because a mission is **not** a chat
message: it runs on the thread's mission channel and reports passes, not one user turn. That is why the
earlier `messages` count could never have shown it — measuring the wrong field was the second half of the
bug.

## The instrument fix, stated plainly

    what I measured before   messages count, and composer text I typed
    why it could not work    a mission does not create a message row, and the composer text was
                             mine rather than the mode's
    what works               select the Mission radio by SelectionItemPattern, type the brief in ONE
                             action (per-character typing drops characters — measured 5 of 5 for one
                             action, 3 of 5 for per-character), send with one enter, then read for a
                             `Stop mission` button and a pass counter

    python probes/record_buffy_mission.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    import cua
    from cua import UIA

    app = cua._uia()
    module = UIA["module"]
    cua.focus("Freebuff")
    window = cua.find_window("Freebuff")
    root = app.ElementFromHandle(window["hwnd"])
    elements = root.FindAll(module.TreeScope_Descendants, app.CreateTrueCondition())

    named = []
    for index in range(elements.Length):
        try:
            element = elements.GetElement(index)
            name = (element.CurrentName or "").strip()
            kind = element.CurrentLocalizedControlType or ""
            if name:
                named.append({"index": index, "kind": kind, "name": name[:120]})
        except Exception:       # noqa: BLE001 - a stale element is not a finding
            continue

    running = any(row["name"] == "Stop mission" for row in named)
    passes = [row["name"] for row in named if row["name"].lower().startswith("pass ")]
    working = [row["name"] for row in named if row["name"] == "Working"]
    brief = [row["name"] for row in named
             if "family_radio/docs/BUFFY-HANDOFF" in row["name"]
             or row["name"].startswith("Read F:/Documents/systems_orchestration_manager")]

    report = {
        "schema": "popit.record-buffy-mission/1",
        "owner_correction": ("the way you're probing it is dogshit, the mission button adds the "
                             "mission command"),
        "what_was_wrong": {
            "attempts_by_typing": 6,
            "typed_the_mode_prefix": ("`/mission` is written into the composer by selecting the Mission "
                                      "radio button; typing it made my text compete with the mode"),
            "measured_the_wrong_field": ("a mission does not create a `messages` row, so counting "
                                         "messages could never show a running mission"),
            "per_character_typing_unreliable": ("measured: one action of 5 chars = 5 arrived; five "
                                                "separate 1-char actions = 3 arrived"),
        },
        "mechanism": {
            "select": "radio button 'Mission' via UIAutomationSelectionItemPattern",
            "type": "one `type` action carrying the whole brief, then a wait",
            "send": "one `enter` key action",
            "verify": "a 'Stop mission' button and a 'Pass N' counter in the accessibility tree",
        },
        "evidence": {
            "stop_mission_button": running,
            "pass_counter": passes[:3],
            "working_state": working[:3],
            "brief_visible_in_history": brief[:2],
            "window": window.get("title"),
            "elements_scanned": elements.Length,
        },
    }
    report["mission_running"] = running
    report["verdict"] = {
        "running": running,
        "passes": passes[:1],
        "why": ("the accessibility tree carries a 'Stop mission' button and a pass counter, which only "
                "exist while a mission runs" if running else
                "no 'Stop mission' button is present, so no mission is running"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  Stop mission button: {running}")
    print(f"  pass counter:        {passes[:3]}")
    print(f"  working state:       {working[:2]}")
    print(f"  brief in history:    {len(brief)} element(s)")
    if brief:
        print(f"    {brief[0][:110]}")
    print(f"\n  mission running: {running}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-mission-running.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-buffy-mission", running=running,
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-mission-running.json'}")
    return 0 if running else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
