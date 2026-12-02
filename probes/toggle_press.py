"""Press a toggle and check the toggle's own `selected` state.

Eleven toggle controls exist on this desktop, and until now the lane could not name any of them: it
collected only elements whose actions included `invoke`. The driver's own markdown shows the shape
that was missed — `Button "Start" [id=StartButton actions=[toggle]]` — and
`probes/action_census.py` measured 11 of them.

A toggle is the honest test for the press. Unlike a taskbar button it has state of its own, and
unlike a window-level control its effect does not destroy the surface being measured. If a press
through the lane can flip a `selected` flag anywhere on this machine, this is where it will show.

The reading is the toggle's own `selected` before and after, and the toggle must still be present
afterwards — a control that left the tree is a failed walk, not an effect.

    python probes/toggle_press.py --name "MIC ON"
    python probes/toggle_press.py --name "LIVE"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.toggle-press/1"


def driver_tool(name: str, arguments: dict, timeout: int = 90) -> dict:
    done = subprocess.run([DRIVER, "call", name],
                          input=json.dumps(arguments).encode("utf-8"),
                          capture_output=True, timeout=timeout)
    text = (done.stdout or b"").decode("utf-8", errors="replace")
    try:
        outer = json.loads(text or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def desk() -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if "popit" in str(row.get("title") or "").lower():
            return {"pid": row.get("pid"), "window_id": row.get("window_id"),
                    "app": row.get("app_name"), "title": str(row.get("title"))[:40]}
    return {}


def toggle_state(pid: int, window_id: int, label: str) -> dict:
    """The named control's own state, or absent if it is not in the tree."""
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 250, "max_depth": 18})
    for node in tree.get("elements") or []:
        name = str(node.get("label") or node.get("name") or "").strip()
        if name.lower() == label.lower():
            return {"present": True, "selected": node.get("selected"),
                    "value": node.get("value"), "enabled": node.get("enabled"),
                    "actions": node.get("actions")}
    return {"present": False}


def press(label: str, pid: int, window_id: int) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", "lattice",
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", label],
        capture_output=True, timeout=120, cwd=str(OWN))
    text = (done.stdout or b"").decode("utf-8", errors="replace")
    try:
        summary = json.loads(text or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "refused": "lane-unreadable"}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"ok": False, "refused": "lane-receipt-absent"}
    return json.loads(receipt.read_text(encoding="utf-8")).get("reading") or {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="MIC ON")
    parser.add_argument("--settle", type=float, default=1.6)
    parser.add_argument("--restore", action="store_true", default=True,
                        help="press again afterwards so the toggle ends where it started")
    args = parser.parse_args(argv[1:])

    window = desk()
    if not window:
        print(json.dumps({"schema": SCHEMA, "refused": "desk-not-found"}, indent=2))
        return 2
    pid, window_id = window["pid"], window["window_id"]

    before = toggle_state(pid, window_id, args.name)
    if not before.get("present"):
        print(json.dumps({"schema": SCHEMA, "refused": "toggle-not-found",
                          "target": args.name}, indent=2))
        return 2
    if "toggle" not in (before.get("actions") or []):
        print(json.dumps({"schema": SCHEMA, "refused": "not-a-toggle",
                          "target": args.name, "actions": before.get("actions")}, indent=2))
        return 2

    pressed = press(args.name, pid, window_id)
    time.sleep(args.settle)
    after = toggle_state(pid, window_id, args.name)

    # The effect claim: the toggle was present both times and its `selected` flag moved. A control
    # that vanished is a failed walk, and a flag that did not move is a press that did nothing.
    flipped = bool(after.get("present")
                   and before.get("selected") != after.get("selected"))
    report = {
        "schema": SCHEMA, "window": window, "target": args.name,
        "actions": before.get("actions"),
        "press": {"ok": pressed.get("ok"), "route": pressed.get("route"),
                  "effect": pressed.get("effect"),
                  "receipt": pressed.get("receipt")},
        "before": before, "after": after,
        "selected_flipped": flipped,
        "verdict": ("effect-observed" if flipped else
                    ("dispatched-no-state-change" if after.get("present")
                     else "control-left-the-tree")),
        "note": ("a toggle is the honest test: it has state of its own, and its effect does not "
                 "destroy the surface being measured"),
    }

    # Put the switch back where it was found. Flipping a family control and walking away would leave
    # the owner's desk in a state this probe chose.
    if flipped and args.restore:
        time.sleep(0.4)
        press(args.name, pid, window_id)
        time.sleep(args.settle)
        report["restored_to"] = toggle_state(pid, window_id, args.name)
        report["restored"] = report["restored_to"].get("selected") == before.get("selected")

    out = OWN / "toggle-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {args.name!r} on {window['app']} · actions {before.get('actions')}")
    print(f"  press ok={pressed.get('ok')} route={pressed.get('route')}")
    print(f"  before selected={before.get('selected')}  after selected={after.get('selected')}")
    print(f"  present after: {after.get('present')}")
    if report.get("restored_to"):
        print(f"  restored: {report.get('restored')} "
              f"(selected={report['restored_to'].get('selected')})")
    print(f"\n  verdict: {report['verdict']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
