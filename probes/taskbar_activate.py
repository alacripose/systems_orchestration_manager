"""Attribute a taskbar press: did the named window actually come forward?

`trusted_window_press.py` reported `effect-observed` for a press on the taskbar's "DeepSeek Harness"
button, because six controls vanished from the taskbar tree afterwards. A taskbar re-rendering is a
change, but it does not say the press caused it — the shell repaints on its own when anything on the
desktop changes, and this session changes things constantly.

The claim worth testing is narrower and checkable: pressing the taskbar button labelled X raises the
window whose title contains X. So this reads the z-order, presses, reads again, and reports whether
that specific window rose — with the previous top window as the control, so a press that changes
nothing is visible as nothing.

    python probes/taskbar_activate.py --label "DeepSeek Harness"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.taskbar-activate/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"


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


def desktop() -> list[dict]:
    out = []
    for row in driver_tool("list_windows", {}).get("windows") or []:
        bounds = row.get("bounds") or {}
        out.append({"pid": row.get("pid"), "window_id": row.get("window_id"),
                    "app": str(row.get("app_name") or ""),
                    "title": str(row.get("title") or ""), "z": row.get("z_index"),
                    "minimized": row.get("minimized"),
                    "width": int(bounds.get("width") or 0),
                    "height": int(bounds.get("height") or 0)})
    return out


def taskbar() -> dict:
    """The shell window that carries the taskbar.

    Not a thin strip: on this machine the taskbar lives inside `explorer.exe`'s `Program Manager`
    window, which is 1920x1080 like the desktop. A height filter found nothing at all, so the
    search is by host and title instead of by shape.
    """
    for row in desktop():
        app = row["app"].lower()
        title = row["title"].lower()
        if app == "explorer.exe" and ("program manager" in title or title.strip() == ""):
            return row
    for row in desktop():
        if row["app"].lower() == "explorer.exe":
            return row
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


def top_window(windows: list[dict]) -> dict:
    ranked = [row for row in windows if row.get("z") is not None]
    return max(ranked, key=lambda row: row["z"]) if ranked else {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="DeepSeek Harness")
    parser.add_argument("--settle", type=float, default=2.0)
    args = parser.parse_args(argv[1:])

    bar = taskbar()
    if not bar:
        print(json.dumps({"schema": SCHEMA, "refused": "taskbar-not-found"}, indent=2))
        return 2

    before = desktop()
    before_top = top_window(before)
    pressed = press(args.label, bar["pid"], bar["window_id"])
    time.sleep(args.settle)
    after = desktop()
    after_top = top_window(after)

    def find(rows: list[dict]) -> dict:
        wanted = args.label.lower()
        return next((row for row in rows
                     if wanted in row["title"].lower() or wanted in row["app"].lower()), {})

    named_before, named_after = find(before), find(after)
    rose = bool(named_before and named_after
                and (named_after.get("z") or 0) > (named_before.get("z") or 0))
    became_top = bool(named_after and after_top.get("pid") == named_after.get("pid"))
    unminimized = bool(named_before and named_after
                       and named_before.get("minimized")
                       and not named_after.get("minimized"))

    report = {
        "schema": SCHEMA, "label": args.label, "taskbar": bar,
        "press": {"ok": pressed.get("ok"), "route": pressed.get("route")},
        "top_before": {"title": before_top.get("title"), "z": before_top.get("z")},
        "top_after": {"title": after_top.get("title"), "z": after_top.get("z")},
        "named": {"before_z": named_before.get("z"), "after_z": named_after.get("z"),
                  "before_title": named_before.get("title"),
                  "after_title": named_after.get("title")},
        "rose": rose, "became_top": became_top, "unminimized": unminimized,
        "changed": rose or became_top or unminimized,
        "verdict": "activated" if (rose or became_top or unminimized) else "no-activation",
    }
    out = OWN / "taskbar-activate.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  pressing taskbar {args.label!r} (pid {bar['pid']})")
    print(f"  press ok={pressed.get('ok')} route={pressed.get('route')}")
    print(f"  top before: {before_top.get('title')!r} z={before_top.get('z')}")
    print(f"  top after : {after_top.get('title')!r} z={after_top.get('z')}")
    print(f"  {args.label!r}: z {named_before.get('z')} -> {named_after.get('z')}")
    print(f"\n  verdict: {report['verdict']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
