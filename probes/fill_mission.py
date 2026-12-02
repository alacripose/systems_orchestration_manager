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

# Short enough to arrive intact. The route is named in one clause so it survives truncation.
BRIEF = ("Read the family radio handoff through your kit, not a bare read: "
         "python harness/kit_read.py "
         "F:/Documents/systems_orchestration_manager/projects/family_radio/docs/BUFFY-HANDOFF.md --raw "
         "then answer its three questions on the sound library.")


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
    report: dict = {"schema": "popit.fill-mission/1", "brief": BRIEF, "brief_chars": len(BRIEF)}

    def tree():
        cua.focus("Freebuff")
        window = cua.find_window("Freebuff")
        root = app.ElementFromHandle(window["hwnd"])
        return root.FindAll(module.TreeScope_Descendants, app.CreateTrueCondition())

    def rows() -> list[tuple[int, str, str]]:
        found = tree()
        out = []
        for index in range(found.Length):
            try:
                element = found.GetElement(index)
                out.append((index, element.CurrentLocalizedControlType or "",
                            (element.CurrentName or "").strip()))
            except Exception:       # noqa: BLE001
                continue
        return out

    def composer() -> dict:
        task = fleet.submit([{"action": "composer_read", "window": "Freebuff"}], "cua-chat")
        result = fleet.wait(task["id"], timeout=60)
        for row in (result.get("results") or []):
            reading = row.get("reading") or {}
            if reading:
                return {"chars": reading.get("chars"), "text": reading.get("text") or ""}
        return {"chars": None, "text": "", "refused": result.get("refusal") or "no reading"}

    def invoke(index: int, pattern_id: int = 10000) -> bool:
        found = tree()
        element = found.GetElement(index)
        pattern = element.GetCurrentPattern(pattern_id)
        if pattern_id == 10000:
            pattern.QueryInterface(uiac.IUIAutomationInvokePattern).Invoke()
        else:
            pattern.QueryInterface(uiac.IUIAutomationSelectionItemPattern).Select()
        return True

    def clear() -> int:
        for _ in range(3):
            task = fleet.submit([{"action": "focus"}]
                                + [{"action": "key", "key": "backspace"} for _ in range(30)],
                                key="fill-mission-clear")
            fleet.wait(task["id"], timeout=60)
        return composer().get("chars") or 0

    def running() -> dict:
        current = rows()
        names = [name for _, _, name in current]
        return {"stop": "Stop mission" in names,
                "passes": [name for name in names if name.lower().startswith("pass ")][:2]}

    steps: list[dict] = []

    # 1. clear
    cleared = clear()
    steps.append({"step": "clear", "chars": cleared})
    print(f"  1 clear   -> {cleared} chars")

    # 2. select Mission mode
    radio = next((index for index, kind, name in rows()
                  if kind == "radio button" and name == "Mission"), -1)
    selected = False
    if radio >= 0:
        try:
            selected = invoke(radio, 10010)
        except Exception as error:      # noqa: BLE001
            steps.append({"step": "select", "error": f"{type(error).__name__}: {error}"[:160]})
    time.sleep(0.9)
    mode = composer()
    mode_ready = (mode.get("text") or "").strip().startswith("/mission")
    steps.append({"step": "select_mission", "radio": radio, "selected": selected,
                  "composer_chars": mode.get("chars"), "mode_ready": mode_ready})
    print(f"  2 mission -> radio={radio} selected={selected} "
          f"composer={mode.get('chars')} mode_ready={mode_ready}")

    if args.dry:
        report["steps"] = steps
        report["dry_run"] = True
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print("\n  dry run: nothing typed")
        return 0

    # 3. type the brief in ONE action
    task = fleet.submit([{"action": "focus"}, {"action": "type", "text": BRIEF},
                         {"action": "wait", "ms": 1400}], key="fill-mission-type")
    fleet.wait(task["id"], timeout=180)
    typed = composer()
    arrived = BRIEF[:50] in (typed.get("text") or "")
    steps.append({"step": "type", "composer_chars": typed.get("chars"), "arrived": arrived,
                  "head": (typed.get("text") or "")[:120]})
    print(f"  3 type    -> {typed.get('chars')} chars arrived={arrived}")

    if not arrived:
        report["steps"] = steps
        report["verdict"] = {
            "filled": False,
            "why": (f"the composer did not accept the brief ({typed.get('chars')} chars). Nothing was "
                    "sent, because sending a brief that is not there is what produced the earlier "
                    "false 'mission running' report."),
        }
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print(f"\n  REFUSED: {report['verdict']['why']}")
        if args.receipt:
            ledger = Ledger(OWN)
            dispatch = Dispatch(OWN, ledger)
            dispatch.call("write_file", {"path": f"{BASE}/reports/fill-mission.json",
                                         "content": json.dumps(report, indent=2) + "\n"})
            ledger.record("act", code="fill-mission", filled=False, digest=report["digest"])
        return 1

    # 4. send, then require the mission
    task = fleet.submit([{"action": "focus"}, {"action": "key", "key": "enter"},
                         {"action": "wait", "ms": 1500}], key="fill-mission-send")
    fleet.wait(task["id"], timeout=180)
    final = {}
    for _ in range(6):
        time.sleep(2.5)
        final = running()
        print(f"     +2.5s stop={final['stop']} passes={final['passes']}")
        if final["stop"]:
            break
    steps.append({"step": "send", "stop": final.get("stop"), "passes": final.get("passes")})
    report["steps"] = steps
    report["final"] = final

    # 5. the route must be in the transcript as well as the UI
    names = [name for _, _, name in rows()]
    route_visible = any("kit_read.py" in name for name in names)

    delivered = bool(arrived and final.get("stop") and route_visible)
    report["verdict"] = {
        "filled": arrived,
        "mission_running": final.get("stop"),
        "route_visible": route_visible,
        "passes": final.get("passes"),
        "delivered": delivered,
        "why": ("the brief was read back from the composer, a mission started, and the kit_read route "
                "is visible in the transcript" if delivered else
                "not proven: "
                + ", ".join(part for part, ok in
                            (("brief missing", arrived), ("no mission", final.get("stop")),
                             ("route not visible", route_visible)) if not ok)),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  filled={arrived} running={final.get('stop')} route_visible={route_visible}")
    print(f"  delivered: {delivered}  passes={final.get('passes')}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/fill-mission.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fill-mission", delivered=delivered, digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'fill-mission.json'}")
    return 0 if delivered else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

