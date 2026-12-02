"""Restore a window this session minimized while measuring the press route.

Probing whether a press works minimized Microsoft Edge: `native_window_press.py` shows the window
went `minimized: false -> true` with its bounds collapsing to a taskbar icon. That is the evidence
the act route works, and it also means this session left a window of the owner's in a state it did
not choose.

Restoring it needs care that the measurement did not: a minimized window has no on-screen tree, so
`get_window_state` and an element press both fail on it. The restore has to go through a tool that
operates on the window itself.

    python probes/restore_window.py --pid 15356
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parent
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.restore-window/1"
# Tools that act on a window rather than on an element inside it, most likely first.
WINDOW_TOOLS = ("bring_to_front", "restore_window", "show_window", "unminimize_window")


def driver_tool(name: str, arguments: dict, timeout: int = 45) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    text = (done.stdout or "").strip()
    try:
        outer = json.loads(text or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape", "detail": text[:160],
                "stderr": (done.stderr or "")[:160]}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def state(pid: int) -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if int(row.get("pid") or 0) == int(pid):
            bounds = row.get("bounds") or {}
            return {"minimized": row.get("minimized"), "on_screen": row.get("is_on_screen"),
                    "bounds": [bounds.get("x"), bounds.get("y"),
                               bounds.get("width"), bounds.get("height")],
                    "title": str(row.get("title"))[:50]}
    return {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pid", type=int, required=True)
    args = parser.parse_args(argv[1:])

    before = state(args.pid)
    attempts = []
    for tool in WINDOW_TOOLS:
        answer = driver_tool(tool, {"pid": args.pid})
        attempts.append({"tool": tool, "answer": answer})
        after = state(args.pid)
        if after and not after.get("minimized"):
            report = {"schema": SCHEMA, "pid": args.pid, "before": before, "after": after,
                      "attempts": attempts, "restored": True, "tool": tool}
            out = OWN / "restore-window.json"
            out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"restored": True, "tool": tool, "before": before,
                              "after": after}, indent=2))
            print(f"  receipt: {out}")
            return 0

    report = {"schema": SCHEMA, "pid": args.pid, "before": before, "after": state(args.pid),
              "attempts": attempts, "restored": False,
              "note": ("no window-level tool restored it; the owner may need to click the taskbar "
                       "icon, and this is recorded rather than left silent")}
    out = OWN / "restore-window.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("restored", "note", "before")}, indent=2))
    print(f"  receipt: {out}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
