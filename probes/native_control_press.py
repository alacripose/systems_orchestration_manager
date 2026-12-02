"""Is a press observable on a *native* control, unlike the web-hosted ones?

`docs/2026-12-01-why-the-pinned-press-does-nothing.md` established that every control on the desk
surface accepts an accessibility invoke and changes nothing, because the desk is a
`QWebEngineView` and Chromium discards injected events as untrusted. That leaves a question the
body depends on: can a press change state anywhere?

This asks it on native windows, where the controls are real Win32/UIA widgets rather than HTML:

  * find an on-screen window that is not a web view;
  * walk its tree for a control with observable state (`selected`, `value`, or `enabled`);
  * press it through the same civilian driver lane;
  * compare its state directly.

The instrument is the one that already works — the control's own state fields — so a change proves
the act route functions when the host is native, and no change is reported as exactly that.

    python probes/native_control_press.py --limit 3
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.native-control-press/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
STATE_FIELDS = ("enabled", "selected", "value")
# Hosts whose controls are native widgets rather than a web view. The desk and any browser are
# excluded on principle: this probe exists to test the native case.
WEB_HOSTS = ("msedge", "chrome", "firefox", "brave", "opera", "pythonw", "python3")
SKIP_WORDS = ("close", "quit", "exit", "delete", "remove", "uninstall", "reset")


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


def native_windows() -> list[dict]:
    payload = driver_tool("list_windows", {})
    out = []
    for row in payload.get("windows") or []:
        if not row.get("is_on_screen") or row.get("minimized"):
            continue
        app = str(row.get("app_name") or "").lower()
        if any(host in app for host in WEB_HOSTS):
            continue
        bounds = row.get("bounds") or {}
        if int(bounds.get("width") or 0) < 120:
            continue
        out.append(row)
    return out


def stateful_controls(pid: int, window_id: int) -> list[dict]:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 300, "max_depth": 20})
    found = []
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        actions = node.get("actions") or []
        has_state = any(node.get(field) is not None for field in STATE_FIELDS)
        if not label or not has_state or "invoke" not in actions:
            continue
        if any(word in label.lower() for word in SKIP_WORDS):
            continue
        found.append({"label": label, "role": node.get("role"),
                      "state": {field: node.get(field) for field in STATE_FIELDS},
                      "index": node.get("element_index")})
    return found


def press(name: str, pid: int, window_id: int) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", "lattice",
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", name],
        capture_output=True, text=True, timeout=120, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "refused": "lane-unreadable"}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"ok": False, "refused": "lane-receipt-absent"}
    return json.loads(receipt.read_text(encoding="utf-8")).get("reading") or {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--settle", type=float, default=1.2)
    args = parser.parse_args(argv[1:])

    candidates = native_windows()
    rows = []
    for window in candidates:
        pid = window.get("pid")
        window_id = window.get("window_id")
        controls = stateful_controls(pid, window_id)
        if not controls:
            rows.append({"window": str(window.get("title"))[:40], "pid": pid,
                         "app": window.get("app_name"), "controls": 0,
                         "state": "no-stateful-controls"})
            continue
        for control in controls[:args.limit]:
            before = stateful_controls(pid, window_id)
            prior = next((item for item in before if item["label"] == control["label"]), None)
            if prior is None:
                continue
            pressed = press(control["label"], pid, window_id)
            time.sleep(args.settle)
            after = stateful_controls(pid, window_id)
            later = next((item for item in after if item["label"] == control["label"]), None)
            changed = bool(later) and prior["state"] != later["state"]
            rows.append({
                "window": str(window.get("title"))[:40], "app": window.get("app_name"),
                "pid": pid, "control": control["label"], "role": control["role"],
                "pressed": bool(pressed.get("ok")), "route": pressed.get("route"),
                "before": prior["state"], "after": (later or {}).get("state"),
                "changed": changed, "state": "changed" if changed else "no-change",
            })
            if changed:
                break

    changed_rows = [row for row in rows if row.get("changed")]
    report = {"schema": SCHEMA, "windows_seen": len(candidates), "rows": rows,
              "changed": len(changed_rows),
              "native_press_observable": bool(changed_rows),
              "working_control": changed_rows[0]["control"] if changed_rows else "",
              "conclusion": (
                  "a press is observable on a native control, so the act route works and the "
                  "web view was the obstacle" if changed_rows else
                  "no native control changed state either, so the obstacle is not only the web view")}
    out = OWN / "native-control-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  native windows with stateful controls: {len(candidates)}")
    for row in rows:
        if "control" not in row:
            print(f"  {str(row.get('app'))[:18]:18s} {str(row.get('window'))[:30]:30s} "
                  f"{row['state']}")
            continue
        print(f"  {str(row.get('app'))[:14]:14s} {row['control'][:26]:26s} "
              f"pressed={str(row['pressed']):5s} route={str(row['route']):14s} "
              f"changed={row['changed']}")
        if row["changed"]:
            print(f"      {json.dumps(row['before'])} -> {json.dumps(row['after'])}")
    print(f"\n  native_press_observable={report['native_press_observable']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
