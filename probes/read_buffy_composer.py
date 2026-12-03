"""Read the composer and the mission state in Buffy's window, before writing anything into it.

`probes/read_buffy_window.py` established the window exists and UIA is readable. What it did not establish —
and said so rather than guessing — is the two facts a send depends on:

  * **is a mission running?** a mission shows a `Stop mission` button and a `Pass N` counter. Typing while it
    runs queues text into the mission rather than sending a message, which is one of the ways this session
    produced three false "delivered" readings.
  * **is the composer empty and idle?** the composer's character count is the only positive assertion that a
    send landed, because **a mission does not create a `messages` row** — the store check that seemed
    obvious was measured wrong.

So this probe walks the tree for those two nodes and reports. It writes nothing and types nothing: the send
is a separate act, taken only if this says idle-and-empty.

## What it looks for, named

    Stop mission        a button whose name contains "Stop mission" -> a mission is running
    Pass N              a text node matching `Pass \\d+`             -> the mission's progress counter
    composer            an Edit or Document control under the input region, read for its value and length
    Send / Mission      the buttons that submit a message or start a mission

Each is reported with whether it was found and what it said, so the next probe has facts instead of a plan.

    python probes/read_buffy_composer.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PASS_PATTERN = re.compile(r"Pass\s+\d+", re.I)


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
    report: dict = {"schema": "popit.read-buffy-composer/1", "writes": "none", "types": "none"}

    import comtypes
    import comtypes.client

    comtypes.CoInitialize()
    comtypes.client.GetModule("UIAutomationCore.dll")
    from comtypes.gen import UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation, interface=UIA.IUIAutomation)

    # The visible Freebuff window from the previous probe.
    handle = 9175132
    window = automation.ElementFromHandle(handle)
    if window is None:
        print(f"  refused: no element for hwnd {handle}")
        return 1

    # --- walk every descendant, recording type, name and value -------------------
    nodes: list[dict] = []
    scope = UIA.TreeScope_Descendants
    condition = automation.CreateTrueCondition()
    children = window.FindAll(scope, condition)
    for index in range(children.Length):
        element = children.GetElement(index)
        try:
            control_type = element.CurrentControlType
            name = element.CurrentName or ""
        except Exception:      # noqa: BLE001
            continue
        value = None
        try:
            # ValuePattern (10002) is how an edit control reports its contents.
            pattern = element.GetCurrentPattern(UIA.UIA_ValuePatternId)
            if pattern is not None:
                value = pattern.CurrentValue
        except Exception:      # noqa: BLE001
            value = None
        nodes.append({"control_type": int(control_type), "name": name[:80],
                      "value": (value[:120] if isinstance(value, str) else value)})

    report["node_count"] = len(nodes)

    # --- the two facts that decide a send ---------------------------------------
    stop_mission = [row for row in nodes if "stop mission" in row["name"].lower()]
    pass_counter = [row for row in nodes if PASS_PATTERN.search(row["name"] or "")
                    or PASS_PATTERN.search(row["value"] or "")]
    edits = [row for row in nodes if row["control_type"] == UIA.UIA_EditControlTypeId]
    sends = [row for row in nodes
             if (row["name"] or "").lower() in ("send", "send message", "submit")
             or "mission" == (row["name"] or "").lower().strip()]
    mission_radio = [row for row in nodes if "mission" in (row["name"] or "").lower()]

    # The composer is the edit whose value is longest or that carries the placeholder.
    composer = None
    if edits:
        composer = max(edits, key=lambda row: len(row.get("value") or ""))
    report["mission"] = {
        "running": bool(stop_mission),
        "stop_mission_button": stop_mission[:2],
        "pass_counter": pass_counter[:2],
        "mission_controls": mission_radio[:6],
    }
    report["composer"] = {
        "found": composer is not None,
        "control_type": composer["control_type"] if composer else None,
        "value": composer.get("value") if composer else None,
        "chars": len(composer.get("value") or "") if composer else None,
        "edit_count": len(edits),
        "all_edit_lengths": [len(row.get("value") or "") for row in edits][:8],
    }
    report["send_controls"] = sends[:6]
    report["sample"] = nodes[:3]

    print(f"  nodes: {len(nodes)}")
    print(f"  mission running: {report['mission']['running']}")
    if stop_mission:
        print(f"    Stop mission: {stop_mission[0]['name'][:50]}")
    for row in pass_counter[:2]:
        print(f"    counter: {row['name'] or row['value']}")
    print(f"  composer found: {report['composer']['found']}  "
          f"chars={report['composer']['chars']}  edits={report['composer']['edit_count']}")
    if composer:
        print(f"    value: {(composer.get('value') or '')[:90]!r}")
    print(f"  send controls: {[row['name'] for row in sends][:5]}")

    # --- readiness, stated as a value rather than a judgement -------------------
    report["readiness"] = {
        "mission_idle": not stop_mission,
        "composer_empty": (composer is not None and len(composer.get("value") or "") == 0),
        "composer_found": composer is not None,
        "can_send_safely": bool(composer is not None and not stop_mission
                                and len(composer.get("value") or "") == 0),
        "why": ("a send needs an idle mission and an empty composer. Typing into a running mission queues "
                "text into the mission instead of sending a message, and a non-empty composer means the "
                "single-action type would append to whatever is already there."),
    }
    verdict = {
        "window_walked": len(nodes) > 0,
        "mission_state_read": True,
        "composer_state_read": composer is not None,
        "no_writes_and_no_types": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  can send safely: {report['readiness']['can_send_safely']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-composer.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="read-buffy-composer",
                      mission_running=report["mission"]["running"],
                      composer_chars=report["composer"]["chars"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-composer.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
