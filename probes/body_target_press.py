"""Press a control in the window the body now targets, and check the machine changed.

The body used to aim at the desk, whose controls are HTML in a web view and cannot respond, then at
`TextInputHost.exe` (zero elements), then at a sibling body window (one element). It now aims at
`explorer.exe` — 22 elements, 18 invokable, native Win32 controls.

This is the measurement that decides whether the retargeting helped: take a control from that
window, press it through the civilian driver lane, and compare the control's own state and the
window's bounds. The instrument is the one that already works — the control's `selected`/`value`
fields, plus window geometry for a window-level control.

    python probes/body_target_press.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
SCHEMA = "popit.body-target-press/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
STATE_FIELDS = ("enabled", "selected", "value")
# Pressing these would close or remove something of the owner's; they are skipped by name.
SKIP = ("close", "quit", "exit", "delete", "remove", "uninstall", "reset", "empty")


def driver_tool(name: str, arguments: dict, timeout: int = 60) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def stateful(pid: int, window_id: int) -> list[dict]:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 300, "max_depth": 20})
    out = []
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        actions = node.get("actions") or []
        if not label or "invoke" not in actions:
            continue
        if any(word in label.lower() for word in SKIP):
            continue
        out.append({"label": label, "role": node.get("role"),
                    "state": {field: node.get(field) for field in STATE_FIELDS},
                    "index": node.get("element_index")})
    return out


def window_bounds(pid: int) -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if int(row.get("pid") or 0) == int(pid):
            bounds = row.get("bounds") or {}
            return {"minimized": row.get("minimized"), "x": bounds.get("x"),
                    "y": bounds.get("y"), "width": bounds.get("width"),
                    "height": bounds.get("height")}
    return {}


def press(name: str, pid: int, window_id: int) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", "lattice",
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", name],
        capture_output=True, text=True, timeout=120, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"ok": False}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"ok": False}
    return json.loads(receipt.read_text(encoding="utf-8")).get("reading") or {}


def main() -> int:
    frame = json.loads((FRAMES / "lattice.input.json").read_text(encoding="utf-8"))
    sight = frame.get("sight") or {}
    window = sight.get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2

    controls = stateful(pid, window_id)
    if not controls:
        report = {"schema": SCHEMA, "window": window, "controls": 0,
                  "refused": "no-stateful-controls-in-target"}
        (OWN / "body-target-press.json").write_text(json.dumps(report, indent=2) + "\n",
                                                   encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 2

    rows = []
    for control in controls[:4]:
        before_controls = {entry["label"]: entry["state"]
                           for entry in stateful(pid, window_id)}
        before_window = window_bounds(pid)
        pressed = press(control["label"], pid, window_id)
        time.sleep(1.5)
        after_controls = {entry["label"]: entry["state"] for entry in stateful(pid, window_id)}
        after_window = window_bounds(pid)
        # Compare the PRESSED control only. Comparing every control caught a taskbar clock ticking
        # over and reported it as the press's effect — `changed ['Clock 7:19 PM ...']` for a button
        # that had no state of its own. A clock is not evidence about a press.
        own_before = before_controls.get(control["label"])
        own_after = after_controls.get(control["label"])
        state_changed = bool(own_before is not None and own_after is not None
                             and own_before != own_after)
        window_changed = [field for field in before_window
                          if before_window.get(field) != after_window.get(field)]
        rows.append({"control": control["label"], "role": control["role"],
                     "pressed": bool(pressed.get("ok")), "route": pressed.get("route"),
                     "state_changed": state_changed, "window_changed": window_changed,
                     "changed": state_changed or bool(window_changed),
                     "before_state": own_before, "after_state": own_after})
        if rows[-1]["changed"]:
            break

    worked = [row for row in rows if row["changed"]]
    report = {"schema": SCHEMA, "target_app": sight.get("front_app"),
              "target_title": sight.get("front"), "window": window,
              "controls_available": len(controls), "rows": rows,
              "effect_observed": bool(worked),
              "working_control": worked[0]["control"] if worked else "",
              "conclusion": (
                  f"pressing {worked[0]['control']} on {sight.get('front_app')} changed "
                  f"{worked[0]['state_changed'] or worked[0]['window_changed']}, so the body's "
                  f"chosen target is one where a press does something"
                  if worked else
                  "no control in the body's chosen target changed when pressed")}
    out = OWN / "body-target-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  target {sight.get('front_app')} — {sight.get('front')}")
    print(f"  controls available: {len(controls)}")
    for row in rows:
        print(f"  {row['control'][:26]:26s} pressed={str(row['pressed']):5s} "
              f"route={str(row['route']):16s} changed={row['changed']}")
        if row["changed"]:
            print(f"      state {row['state_changed']} window {row['window_changed']}")
    print(f"\n  effect_observed={report['effect_observed']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
