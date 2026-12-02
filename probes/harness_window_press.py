"""Press a control in the one window the census found to be trusted and control-rich.

`desktop_census.py` measured every window on this desktop. The finding that matters: `DeepSeek
Harness.exe` holds 163 elements and 46 invokable, and its element tree verifies `satisfied` — a
native, trusted, control-rich window. Every earlier press was aimed at the desk (untrusted), at the
taskbar (18 `NotifyItemIcon` entries that do not act), or at a window with no controls at all.

This presses an invokable control there through the civilian driver lane and asks two questions:

  * did the pressed control's own state change;
  * did the window gain or lose controls.

Both are the pressed control's own evidence, which is the only class of instrument in this session
that has not produced a wrong answer: the every-control comparison caught a clock, and the
vanished-control count caught a taskbar repaint.

    python probes/harness_window_press.py
    python probes/harness_window_press.py --label "Skills"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.harness-window-press/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
STATE_FIELDS = ("enabled", "selected", "value")
SKIP_WORDS = ("close", "quit", "exit", "delete", "remove", "uninstall", "reset", "sign out",
              "log off", "restart", "shutdown",
              # Window-level controls change the window rather than any control in it, and pressing
              # one destroys the surface being measured: `Minimize` reported `changed=True` only
              # because the window disappeared, which says nothing about the control's own effect.
              "minimize", "maximize", "restore", "fullscreen")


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


def target_window() -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        app = str(row.get("app_name") or "")
        if "deepseek" in app.lower() and row.get("is_on_screen"):
            return {"pid": row.get("pid"), "window_id": row.get("window_id"),
                    "app": app, "title": str(row.get("title"))[:44]}
    return {}


def controls(pid: int, window_id: int) -> list[dict]:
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
    parser.add_argument("--label", default="", help="control label; first invokable when omitted")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--settle", type=float, default=1.5)
    args = parser.parse_args(argv[1:])

    window = target_window()
    if not window:
        print(json.dumps({"schema": SCHEMA, "refused": "harness-window-not-found"}, indent=2))
        return 2
    pid, window_id = window["pid"], window["window_id"]

    available = controls(pid, window_id)
    if not available:
        print(json.dumps({"schema": SCHEMA, "refused": "no-invokable-controls",
                          "window": window}, indent=2))
        return 2

    if args.label:
        chosen = [row for row in available if args.label.lower() in row["label"].lower()][:1]
        order = chosen or available[:args.limit]
    else:
        order = available[:args.limit]

    rows = []
    for control in order:
        label = control["label"]
        before = {row["label"]: row["state"] for row in controls(pid, window_id)}
        pressed = press(label, pid, window_id)
        time.sleep(args.settle)
        after = {row["label"]: row["state"] for row in controls(pid, window_id)}
        own_before, own_after = before.get(label), after.get(label)
        own_changed = bool(own_before is not None and own_after is not None
                           and own_before != own_after)
        appeared = sorted(set(after) - set(before))
        vanished = sorted(set(before) - set(after))
        rows.append({"control": label, "role": control["role"],
                     "pressed": bool(pressed.get("ok")), "route": pressed.get("route"),
                     "before": own_before, "after": own_after,
                     "own_changed": own_changed,
                     "appeared": appeared[:6], "vanished": vanished[:6],
                     "changed": own_changed or bool(appeared) or bool(vanished)})
        if rows[-1]["changed"]:
            break

    worked = [row for row in rows if row["changed"]]
    report = {"schema": SCHEMA, "window": window,
              "controls_available": len(available), "rows": rows,
              "controls_tried": len(rows), "responsive": len(worked),
              "winner": worked[0] if worked else {},
              "conclusion": (
                  f"pressing {worked[0]['control']} on {window['app']} changed the window"
                  if worked else
                  f"none of {len(rows)} invokable controls on {window['app']} changed when pressed")}
    out = OWN / "harness-window-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  window {window['app']} — {window['title']}")
    print(f"  {len(available)} invokable controls; trying {len(rows)}")
    for row in rows:
        print(f"  {row['control'][:30]:30s} pressed={str(row['pressed']):5s} "
              f"own_changed={str(row['own_changed']):5s} changed={row['changed']}")
        if row["changed"]:
            print(f"      {json.dumps(row['before'])} -> {json.dumps(row['after'])}")
            if row["appeared"]:
                print(f"      appeared: {row['appeared']}")
            if row["vanished"]:
                print(f"      vanished: {row['vanished']}")
    print(f"\n  responsive={report['responsive']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
