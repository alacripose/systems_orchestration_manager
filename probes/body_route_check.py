"""Does the route matter? Compare an accessibility invoke with a real mouse click.

Every button on the desk surface accepts an accessibility invoke and reports `ok: true`, and not one
of them changes its own state afterwards. Two explanations fit:

  * the controls are inert, so no route would work; or
  * the accessibility Invoke pattern reaches a Chromium-hosted HTML button but does not run the
    page's JS click handler, so the act is delivered and discarded.

The desk window is a `QWebEngineView` — its buttons are HTML. That second explanation is the likely
one, and it is testable: press the same control by its screen coordinates in background delivery
mode, which falls back to `WM_LBUTTONDOWN/UP`, and see whether the state moves.

This probe does both against the same toggle and reports which route produced a change:

    python probes/body_route_check.py --name "MIC ON"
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
SCHEMA = "popit.body-route-check/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
STATE_FIELDS = ("enabled", "selected", "value")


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


def find(name_wanted: str, pid: int, window_id: int) -> dict:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 200, "max_depth": 16})
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if label.lower() == name_wanted.lower():
            frame = node.get("frame") or {}
            return {"found": True,
                    "state": {field: node.get(field) for field in STATE_FIELDS},
                    "frame": frame,
                    "centre": (int(frame.get("x", 0) + frame.get("w", 0) / 2),
                               int(frame.get("y", 0) + frame.get("h", 0) / 2)),
                    "token": node.get("element_token") or "",
                    "snapshot": tree.get("snapshot_id") or ""}
    return {"found": False}


def press_accessibility(pid: int, window_id: int, token: str) -> dict:
    result = driver_tool("click", {"pid": pid, "window_id": window_id,
                                   "element_token": token,
                                   "delivery_mode": "background"})
    return {"route": result.get("route"), "effect": result.get("effect"),
            "refused": bool(result.get("refusal") or result.get("status") == "refused"),
            "raw": result}


def press_pixels(pid: int, window_id: int, centre: tuple[int, int]) -> dict:
    result = driver_tool("click", {"pid": pid, "window_id": window_id,
                                   "x": centre[0], "y": centre[1],
                                   "delivery_mode": "background"})
    return {"route": result.get("route"), "effect": result.get("effect"),
            "refused": bool(result.get("refusal") or result.get("status") == "refused"),
            "raw": result}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lane", default="lattice")
    parser.add_argument("--name", default="MIC ON")
    parser.add_argument("--settle", type=float, default=1.3)
    args = parser.parse_args(argv[1:])

    frame = json.loads((FRAMES / f"{args.lane}.input.json").read_text(encoding="utf-8"))
    window = (frame.get("sight") or {}).get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2

    rows = []

    # Route 1: the accessibility Invoke pattern, on a freshly walked token.
    before = find(args.name, pid, window_id)
    if not before.get("found"):
        print(json.dumps({"schema": SCHEMA, "refused": "control-not-found"}, indent=2))
        return 2
    route1 = press_accessibility(pid, window_id, before["token"])
    time.sleep(args.settle)
    after = find(args.name, pid, window_id)
    rows.append({"route": "accessibility", "press": {k: route1[k] for k in
                                                     ("route", "effect", "refused")},
                 "before": before["state"], "after": after.get("state"),
                 "changed": before["state"] != after.get("state")})

    # Route 2: a real click at the control's own centre, background delivery. This is the path that
    # falls back to WM_LBUTTONDOWN/UP when the accessibility hit-test cannot drive the control.
    before = find(args.name, pid, window_id)
    route2 = press_pixels(pid, window_id, before["centre"])
    time.sleep(args.settle)
    after = find(args.name, pid, window_id)
    rows.append({"route": "pixels+postmessage", "press": {k: route2[k] for k in
                                                          ("route", "effect", "refused")},
                 "before": before["state"], "after": after.get("state"),
                 "changed": before["state"] != after.get("state")})

    winner = next((row for row in rows if row["changed"]), None)
    report = {"schema": SCHEMA, "lane": args.lane, "target": args.name,
              "window": {"pid": pid, "window_id": window_id}, "rows": rows,
              "a_route_works": bool(winner),
              "working_route": winner["route"] if winner else "",
              "host": "QWebEngineView — the controls are HTML, not native widgets",
              "conclusion": (
                  f"the {winner['route']} route changes the control's state" if winner else
                  "neither route changes the control's state on this surface")}
    out = OWN / "body-route-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  target {args.name} on {report['host']}")
    for row in rows:
        print(f"  {row['route']:22s} pressed={not row['press']['refused']!s:5s} "
              f"route={str(row['press']['route']):14s} changed={str(row['changed']):5s}")
        if row["changed"]:
            print(f"      {json.dumps(row['before'])} -> {json.dumps(row['after'])}")
    print(f"\n  a_route_works={report['a_route_works']} "
          f"({report['working_route'] or 'none'})")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
