"""Test a press by observing what that control is actually supposed to change.

Pressing `Minimize` reported `pressed: True`, `route: synthetic_events`, and `changed: False` — but
the instrument was looking at the button's own `enabled`/`selected`/`value` fields. A Minimize
button does not change its own state; it changes the **window**. So `native_control_press.py`
concluded "no native control changed state either" from an instrument that could not see what those
controls do.

This probe picks controls whose effect is observable in the window list, presses them, and compares:

  * the window's bounds and `minimized` flag before and after (`Minimize`, `Maximize`, `Restore`);
  * whether the window is still in the same on-screen position.

That is the effect a person would check. If pressing Minimize minimizes a window, the act route
works for native controls and the earlier negative was the instrument's fault, not the driver's.

    python probes/native_window_press.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.native-window-press/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
# Bounds and flags that a window-level control changes.
WINDOW_FIELDS = ("minimized", "width", "height", "x", "y")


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


def window_state(pid: int) -> dict:
    payload = driver_tool("list_windows", {})
    for row in payload.get("windows") or []:
        if int(row.get("pid") or 0) != int(pid):
            continue
        bounds = row.get("bounds") or {}
        return {"minimized": row.get("minimized"), "width": bounds.get("width"),
                "height": bounds.get("height"), "x": bounds.get("x"), "y": bounds.get("y"),
                "is_on_screen": row.get("is_on_screen")}
    return {}


def find_control(pid: int, window_id: int, name: str) -> dict:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 300, "max_depth": 20})
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if label.lower() == name.lower():
            frame = node.get("frame") or {}
            return {"found": True, "token": node.get("element_token") or "",
                    "frame": frame}
    return {"found": False}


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


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--settle", type=float, default=1.6)
    args = parser.parse_args(argv[1:])

    payload = driver_tool("list_windows", {})
    candidates = []
    for row in payload.get("windows") or []:
        if not row.get("is_on_screen") or row.get("minimized"):
            continue
        app = str(row.get("app_name") or "")
        bounds = row.get("bounds") or {}
        if int(bounds.get("width") or 0) < 200:
            continue
        candidates.append({"pid": row.get("pid"), "window_id": row.get("window_id"),
                           "app": app, "title": str(row.get("title"))[:44]})

    rows = []
    for window in candidates[:4]:
        control = find_control(window["pid"], window["window_id"], "Minimize")
        if not control.get("found"):
            rows.append({**window, "state": "no-minimize-control"})
            continue
        before = window_state(window["pid"])
        pressed = press("Minimize", window["pid"], window["window_id"])
        time.sleep(args.settle)
        after = window_state(window["pid"])
        changed = [field for field in WINDOW_FIELDS if before.get(field) != after.get(field)]
        rows.append({**window, "control": "Minimize",
                     "pressed": bool(pressed.get("ok")), "route": pressed.get("route"),
                     "before": before, "after": after, "changed_fields": changed,
                     "state": "changed" if changed else "no-change"})
        if changed:
            # Restore immediately so the next window is measured against a normal desktop.
            press("Maximize", window["pid"], window["window_id"])
            time.sleep(args.settle)
            break

    changed_rows = [row for row in rows if row["state"] == "changed"]
    report = {"schema": SCHEMA, "rows": rows,
              "window_effect_observed": bool(changed_rows),
              "working_window": changed_rows[0]["title"] if changed_rows else "",
              "conclusion": (
                  "pressing Minimize changed the window, so the act route works on native "
                  "controls and the earlier negative came from watching the wrong fields"
                  if changed_rows else
                  "no window changed when Minimize was pressed through either route")}
    out = OWN / "native-window-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'app':16s} {'control':10s} {'pressed':7s} {'route':16s} changed")
    for row in rows:
        if row["state"] == "no-minimize-control":
            print(f"  {str(row.get('app'))[:16]:16s} {'-':10s} {'-':7s} {'-':16s} "
                  f"no Minimize control")
            continue
        print(f"  {row['app'][:16]:16s} {'Minimize':10s} {str(row['pressed']):7s} "
              f"{str(row['route']):16s} {row['changed_fields']}")
    print(f"\n  window_effect_observed={report['window_effect_observed']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
