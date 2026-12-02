"""DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL — recorded 2026-12-02.

Owner ruling, verbatim: *"stop she's already doing work and legacy controls like this need to be
disallowed for now for a deferred cua control and renderer for clientside work"*.

This probe drives a client window with ad-hoc controls — UIA pattern casts, `WM_CHAR` typing,
composer reads, key presses — which is the legacy shape. It is kept on disk because a probe is
never deleted, and it is not run. The sanctioned route is a CUA control and renderer for client-side
work; when that lands, this file is superseded rather than repaired.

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

