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

# The brief, with the route named. The read command is quoted in full so there is nothing to infer.
BRIEF = ("Read the family radio handoff through your own kit, not a bare read: "
         "python harness/kit_read.py "
         "F:/Documents/systems_orchestration_manager/projects/family_radio/docs/BUFFY-HANDOFF.md --raw "
         "That path is outside your project root, so a bare read of it is read-outside-devkit per your "
         "AGENTS.md. Then answer the handoff's three questions about the sound library: is the entry "
         "number stable across catalogue edits, will the library ever carry acoustic fields, and does "
         "match ever become non-null.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    import cua
    from cua import UIA
    import comtypes.gen.UIAutomationClient as uiac

    app = cua._uia()
    module = UIA["module"]
    fleet = cua.Fleet(drivers=2)
    report: dict = {"schema": "popit.rebrief-buffy/1", "brief_chars": len(BRIEF), "brief": BRIEF}

    def tree():
        cua.focus("Freebuff")
        window = cua.find_window("Freebuff")
        root = app.ElementFromHandle(window["hwnd"])
        return root.FindAll(module.TreeScope_Descendants, app.CreateTrueCondition())

    def named() -> list[tuple[int, str, str]]:
        found = tree()
        rows = []
        for index in range(found.Length):
            try:
                element = found.GetElement(index)
                rows.append((index, element.CurrentLocalizedControlType or "",
                             (element.CurrentName or "").strip()))
            except Exception:       # noqa: BLE001
                continue
        return rows

    def state() -> dict:
        rows = named()
        names = [name for _, _, name in rows]
        return {"stop_mission": "Stop mission" in names,
                "passes": [name for name in names if name.lower().startswith("pass ")][:2],
                "working": names.count("Working"),
                "mission_radio": any(kind == "radio button" and name == "Mission"
                                     for _, kind, name in rows),
                "brief_in_history": any("BUFFY-HANDOFF" in name for name in names)}

    def composer() -> dict:
        task = fleet.submit([{"action": "composer_read", "window": "Freebuff"}], "cua-chat")
        result = fleet.wait(task["id"], timeout=60)
        for row in (result.get("results") or []):
            reading = row.get("reading") or {}
            if reading:
                return {"chars": reading.get("chars"), "text": reading.get("text") or ""}
        return {"refused": result.get("refusal") or "no reading"}

    before = state()
    report["before"] = before
    print(f"  before: mission_running={before['stop_mission']} passes={before['passes']} "
          f"brief_in_history={before['brief_in_history']}")

    # Stop the running mission first, so the new brief is what runs rather than being queued.
    if before["stop_mission"]:
        rows = named()
        stop = next((index for index, kind, name in rows if name == "Stop mission"), -1)
        if stop >= 0:
            found = tree()
            element = found.GetElement(stop)
            try:
                pattern = element.GetCurrentPattern(10000)      # Invoke
                pattern.QueryInterface(uiac.IUIAutomationInvokePattern).Invoke()
                report["stopped_previous"] = True
                print("  stopped the previous mission")
                time.sleep(1.5)
            except Exception as error:      # noqa: BLE001
                report["stop_error"] = f"{type(error).__name__}: {error}"[:200]
                print(f"  could not stop: {report['stop_error']}")

    # Clear the composer.
    for _ in range(2):
        task = fleet.submit([{"action": "focus"}] + [{"action": "key", "key": "backspace"}
                                                     for _ in range(30)], key="rebrief-clear")
        fleet.wait(task["id"], timeout=60)
    report["cleared"] = composer()
    print(f"  cleared: chars={report['cleared'].get('chars')}")

    # Select the Mission radio — the app writes /mission itself.
    #
    # Ordering matters and the first dry run found it: **stopping a mission resets the composer to 0
    # chars and the Mission radio is no longer found**, so selecting the mode before clearing (or
    # selecting it only once) silently does nothing. The mode is therefore re-selected after the clear,
    # retried, and the composer is re-read between attempts — because the app needs the composer to be
    # empty before it will accept the mode.
    selected = False
    radio = -1
    attempts = []
    for attempt in range(4):
        rows = named()
        radio = next((index for index, kind, name in rows
                      if kind == "radio button" and name == "Mission"), -1)
        attempts.append({"attempt": attempt, "radio_index": radio})
        if radio < 0:
            # The mode strip may need the composer focused before it renders its radios.
            time.sleep(1.0)
            continue
        found = tree()
        element = found.GetElement(radio)
        try:
            pattern = element.GetCurrentPattern(10010)      # SelectionItem
            pattern.QueryInterface(uiac.IUIAutomationSelectionItemPattern).Select()
            selected = True
            break
        except Exception as error:      # noqa: BLE001
            attempts[-1]["error"] = f"{type(error).__name__}: {error}"[:160]
        time.sleep(0.8)
    report["mission_radio_index"] = radio
    report["select_attempts"] = attempts
    report["mission_selected"] = selected
    time.sleep(0.7)
    after_select = composer()
    report["after_select"] = after_select
    mode_ready = (after_select.get("text") or "").strip().startswith("/mission")
    report["mode_ready"] = mode_ready
    print(f"  mission selected={selected}  composer={after_select.get('chars')} "
          f"{after_select.get('text', '')[:20]!r}  mode_ready={mode_ready}")

    if args.dry:
        report["dry_run"] = True
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print("\n  dry run: nothing typed or sent")
        print(f"  digest: {report['digest']}")
        return 0

    # Type in ONE action (measured: one action keeps all characters, per-character drops some).
    task = fleet.submit([{"action": "focus"}, {"action": "type", "text": BRIEF},
                         {"action": "wait", "ms": 1200}], key="rebrief-type")
    fleet.wait(task["id"], timeout=180)
    typed = composer()
    report["typed"] = typed
    fidelity = "kit_read.py" in (typed.get("text") or "")
    report["brief_arrived"] = fidelity
    print(f"  typed: chars={typed.get('chars')} arrived={fidelity}")

    # Send, then wait for the mission to actually start.
    task = fleet.submit([{"action": "focus"}, {"action": "key", "key": "enter"},
                         {"action": "wait", "ms": 1500}], key="rebrief-send")
    fleet.wait(task["id"], timeout=180)

    final = {}
    for attempt in range(6):
        time.sleep(2.5)
        final = state()
        print(f"  +{(attempt + 1) * 2.5:>4.1f}s: running={final['stop_mission']} "
              f"passes={final['passes']} working={final['working']}")
        if final["stop_mission"]:
            break
    report["final"] = final
    report["brief_in_history"] = final["brief_in_history"]

    delivered = final["stop_mission"]
    # **A running mission is not the same as the new mission running.** The first full run reported
    # `delivered: True` while `typed: chars=0 arrived=False` — the composer never held the brief, so the
    # mission that started was the *previous* one resumed, not this one. The verdict therefore requires
    # all three: a mission running, the new route visible in the UI, and the brief having been read back
    # from the composer before ENTER.
    route_present = final["brief_in_history"]
    report["verdict"] = {
        "mission_running": delivered,
        "passes": final["passes"],
        "new_brief_visible": route_present,
        "brief_was_in_composer": fidelity,
        "new_mission_running": bool(delivered and route_present and fidelity),
        "why": ("a Stop mission button, a pass counter and the kit_read route are all present, and the "
                "brief was read back from the composer before ENTER"
                if (delivered and route_present and fidelity) else
                "a mission is running but this probe cannot show it is the new one: "
                + ("the composer never held the brief" if not fidelity else
                   "the new route is not visible in the UI")),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  mission running: {delivered}")
    print(f"  passes: {final['passes']}  new brief visible: {final['brief_in_history']}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/rebrief-buffy.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="rebrief-buffy", delivered=delivered,
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'rebrief-buffy.json'}")
    return 0 if delivered else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

