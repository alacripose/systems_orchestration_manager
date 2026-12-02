"""Observe a taskbar press the way a person would: by which window comes forward.

The body's chosen target is the taskbar (`explorer.exe`, 18 invokable controls). Pressing a taskbar
button does not change the button's own `selected` field — it brings a window to the front. So
watching the button is the wrong instrument for the third time in this session:

  * watching every control caught a clock ticking and called it a press effect;
  * watching the button alone reports `no change` for a control whose whole job is to change focus.

What a taskbar button changes is the **z-order of the windows**. So this measures that:

  1. read every on-screen window's `z_index` and `minimized` flag;
  2. press a taskbar control that names an application;
  3. read again — the named window should rise, or un-minimize.

The pressed control's label names the application it belongs to, which is what makes the result
attributable: pressing "Microsoft Edge" and seeing Edge rise is evidence about that press.

    python probes/taskbar_press.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.taskbar-press/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"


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


def desktop() -> list[dict]:
    """Every window with the fields a taskbar press would change.

    `z_index` is read from the driver's own key, not from `z`: an earlier version of this probe
    looked for `z`, which the driver does not emit, so every comparison read `None -> None` and the
    probe reported "no window rose" for a measurement it never made.
    """
    out = []
    for row in driver_tool("list_windows", {}).get("windows") or []:
        bounds = row.get("bounds") or {}
        out.append({"pid": row.get("pid"),
                    "app": str(row.get("app_name") or ""),
                    "title": str(row.get("title") or "")[:44],
                    "z": row.get("z_index"),
                    "minimized": row.get("minimized"),
                    "on_screen": row.get("is_on_screen"),
                    "width": bounds.get("width"), "height": bounds.get("height")})
    return out


def invokable(pid: int, window_id: int) -> list[dict]:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 300, "max_depth": 20})
    out = []
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if not label or "invoke" not in (node.get("actions") or []):
            continue
        out.append({"label": label, "role": node.get("role"),
                    "index": node.get("element_index")})
    return out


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


def top_z(windows: list[dict]) -> int:
    values = [int(row["z"]) for row in windows if row.get("z") is not None]
    return max(values) if values else 0


def read_frame(lane: str) -> dict:
    """The body's last frame, tolerating a write in progress.

    A body rewrites its frame on a timer, so a read can land mid-write and a raw `json.loads` raises
    `JSONDecodeError`. Retrying briefly is correct here: the frame exists, it is simply being
    replaced, and a probe that crashes on that is measuring its own bad timing.
    """
    path = pathlib.Path(r"F:/Documents/popit-shell/runlogs/toast/bodies") / f"{lane}.input.json"
    for _ in range(20):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            time.sleep(0.15)
    return {}


def main() -> int:
    frame = read_frame("lattice")
    sight = frame.get("sight") or {}
    window = sight.get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2

    controls = [entry for entry in invokable(pid, window_id)
                if entry["label"] and entry["label"].lower() not in
                ("deepseek harness", "program manager", "windows input experience")]
    before = desktop()
    before_top = top_z(before)

    rows = []
    for control in controls[:5]:
        pressed = press(control["label"], pid, window_id)
        time.sleep(1.8)
        after = desktop()
        after_top = top_z(after)
        # Attribute the change: did a window whose title or app matches this control's label rise?
        wanted = control["label"].lower()
        named_before = next((row for row in before
                             if wanted in row["title"].lower()
                             or wanted in row["app"].lower()), None)
        named_after = next((row for row in after
                            if wanted in row["title"].lower()
                            or wanted in row["app"].lower()), None)
        rose = bool(named_before and named_after
                    and (named_after.get("z") or 0) > (named_before.get("z") or 0))
        unminimized = bool(named_before and named_after
                           and named_before.get("minimized")
                           and not named_after.get("minimized"))
        rows.append({"control": control["label"], "pressed": bool(pressed.get("ok")),
                     "route": pressed.get("route"),
                     "matched_window": (named_before or {}).get("title"),
                     "z_before": (named_before or {}).get("z"),
                     "z_after": (named_after or {}).get("z"),
                     "minimized_before": (named_before or {}).get("minimized"),
                     "minimized_after": (named_after or {}).get("minimized"),
                     "top_z_before": before_top, "top_z_after": after_top,
                     "rose": rose, "unminimized": unminimized,
                     "changed": rose or unminimized or after_top != before_top})
        if rows[-1]["changed"]:
            break
        before, before_top = after, after_top

    worked = [row for row in rows if row["changed"]]
    report = {"schema": SCHEMA, "target_app": sight.get("front_app"),
              "controls_tried": len(rows), "rows": rows,
              "effect_observed": bool(worked),
              "working_control": worked[0]["control"] if worked else "",
              "conclusion": (
                  f"pressing {worked[0]['control']} raised "
                  f"{worked[0]['matched_window'] or 'a window'} (z {worked[0]['z_before']} to "
                  f"{worked[0]['z_after']})" if worked else
                  "no window rose or un-minimized when a taskbar control was pressed")}
    out = OWN / "taskbar-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {str(row['control'])[:26]:26s} pressed={str(row['pressed']):5s} "
              f"rose={str(row['rose']):5s} unmin={str(row['unminimized']):5s} "
              f"z {row['z_before']}->{row['z_after']}")
    print(f"\n  effect_observed={report['effect_observed']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
