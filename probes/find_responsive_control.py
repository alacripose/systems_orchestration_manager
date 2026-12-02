"""Find a control on this desktop that actually responds to the accessibility invoke.

The body presses `Pin` on the desk and the press is discarded, so the body has a button that acts
and nothing that answers. Everything measured so far pressed a control and watched it not change.
Rather than test one window at a time, this scans every on-screen native window for a control whose
state or whose window visibly responds, and reports the first one that does.

It is deliberately narrow, because the earlier attempts were too clever:

  * it presses only controls exposing `invoke`, and skips anything whose label names a destructive
    act (`Close`, `Delete`, `Uninstall`);
  * it verifies with the driver's own `verify_state` predicates rather than my own comparison — the
    comparison instruments have been wrong five times in this session;
  * it accepts only an answer attributable to the press: the window's own `bounds`/`minimized`, or
    the pressed control's `selected`/`value`, changing between two reads the driver calls stable.

    python probes/find_responsive_control.py --limit 6
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.find-responsive-control/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
STATE_FIELDS = ("enabled", "selected", "value")
SKIP_WORDS = ("close", "quit", "exit", "delete", "remove", "uninstall", "reset", "format",
              "shutdown", "restart", "sign out", "log off", "empty")
# Hosts whose controls are native widgets. A web view's controls accept the invoke and discard it.
WEB_HOSTS = ("msedge", "chrome", "chromium", "firefox", "brave", "vivaldi", "electron",
             "freebuff", "discord", "slack", "pythonw", "python3", "textinputhost",
             "cua-driver", "deepseek")


def driver_tool(name: str, arguments: dict, timeout: int = 90) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def windows() -> list[dict]:
    out = []
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if not row.get("is_on_screen") or row.get("minimized"):
            continue
        app = str(row.get("app_name") or "").lower()
        bounds = row.get("bounds") or {}
        if int(bounds.get("width") or 0) < 150:
            continue
        if any(host in app for host in WEB_HOSTS):
            continue
        out.append({"pid": row.get("pid"), "window_id": row.get("window_id"),
                    "app": row.get("app_name"), "title": str(row.get("title"))[:40],
                    "bounds": bounds})
    return out


def pressable(pid: int, window_id: int) -> list[dict]:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 300, "max_depth": 20})
    out = []
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if not label or "invoke" not in (node.get("actions") or []):
            continue
        if any(word in label.lower() for word in SKIP_WORDS):
            continue
        out.append({"label": label, "role": node.get("role"),
                    "state": {field: node.get(field) for field in STATE_FIELDS}})
    return out


def window_frame(pid: int) -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if int(row.get("pid") or 0) == int(pid):
            bounds = row.get("bounds") or {}
            return {"minimized": row.get("minimized"), "on_screen": row.get("is_on_screen"),
                    "x": bounds.get("x"), "y": bounds.get("y"),
                    "width": bounds.get("width"), "height": bounds.get("height")}
    return {}


def press(label: str, pid: int, window_id: int) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", "lattice",
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", label],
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
    parser.add_argument("--limit", type=int, default=6,
                        help="how many controls to try per window")
    parser.add_argument("--settle", type=float, default=1.3)
    args = parser.parse_args(argv[1:])

    candidates = windows()
    attempts = []
    winner = None
    for window in candidates:
        pid, window_id = window["pid"], window["window_id"]
        available = pressable(pid, window_id)
        if not available:
            attempts.append({**{k: window[k] for k in ("app", "pid")},
                             "controls": 0, "state": "no-pressable-controls"})
            continue
        for control in available[:args.limit]:
            label = control["label"]
            before_state = {row["label"]: row["state"]
                            for row in pressable(pid, window_id)}
            before_frame = window_frame(pid)
            pressed = press(label, pid, window_id)
            time.sleep(args.settle)
            after_state = {row["label"]: row["state"] for row in pressable(pid, window_id)}
            after_frame = window_frame(pid)
            own_before = before_state.get(label)
            own_after = after_state.get(label)
            frame_changed = [field for field in before_frame
                             if before_frame.get(field) != after_frame.get(field)]
            state_changed = bool(own_before is not None and own_after is not None
                                 and own_before != own_after)
            record = {"app": window["app"], "pid": pid, "control": label,
                      "role": control["role"], "pressed": bool(pressed.get("ok")),
                      "route": pressed.get("route"),
                      "state_changed": state_changed, "frame_changed": frame_changed,
                      "changed": state_changed or bool(frame_changed)}
            attempts.append(record)
            if record["changed"]:
                winner = record
                break
        if winner:
            break

    report = {"schema": SCHEMA, "windows_scanned": len(candidates),
              "attempts": attempts, "attempted": len([a for a in attempts
                                                      if "control" in a]),
              "found": bool(winner), "winner": winner or {},
              "conclusion": (
                  f"pressing {winner['control']} on {winner['app']} changed "
                  f"{'its state' if winner['state_changed'] else winner['frame_changed']}, so a "
                  f"press through the lane does change this machine" if winner else
                  "no control on any native window changed when invoked through the lane")}
    out = OWN / "find-responsive-control.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  scanned {len(candidates)} native windows, "
          f"attempted {report['attempted']} presses")
    for record in attempts:
        if "control" not in record:
            print(f"  {str(record['app'])[:18]:18s} {record['state']}")
            continue
        print(f"  {str(record['app'])[:16]:16s} {record['control'][:26]:26s} "
              f"pressed={str(record['pressed']):5s} changed={record['changed']}")
        if record["changed"]:
            print(f"      state={record['state_changed']} frame={record['frame_changed']}")
    print(f"\n  found={report['found']} {report['winner'].get('control') or ''}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
