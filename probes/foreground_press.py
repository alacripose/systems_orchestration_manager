"""Does foreground delivery succeed where background is discarded?

Background delivery uses the UIA Invoke pattern: no cursor move, no focus stolen, and — measured —
no effect on any web-hosted control. Chromium treats injected events as untrusted, so the page's
`addEventListener("click")` never runs.

Foreground delivery moves the real cursor and sends real button input, which the OS marks as
trusted. If the mechanism is what this document says it is, foreground should work on the desk where
background cannot. If neither works, the controls are simply inert and the mechanism story is
incomplete — which is worth knowing either way.

The cursor is put back where it was found, because this probe borrows the owner's pointer.

    python probes/foreground_press.py --name "MIC ON"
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
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.foreground-press/1"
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
                    "centre": [int(frame.get("x", 0) + frame.get("w", 0) / 2),
                               int(frame.get("y", 0) + frame.get("h", 0) / 2)],
                    "token": node.get("element_token") or ""}
    return {"found": False}


def press(lane: str, pid: int, window_id: int, name: str, delivery: str) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", lane,
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", name, "--delivery", delivery],
        capture_output=True, text=True, timeout=120, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "refused": "lane-unreadable"}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"ok": False, "refused": "lane-receipt-absent"}
    return json.loads(receipt.read_text(encoding="utf-8")).get("reading") or {}


def cursor() -> dict:
    answer = driver_tool("get_cursor_position", {})
    if isinstance(answer, dict) and "x" in answer:
        return {"x": answer.get("x"), "y": answer.get("y")}
    return {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lane", default="lattice")
    parser.add_argument("--name", default="MIC ON")
    parser.add_argument("--settle", type=float, default=1.4)
    args = parser.parse_args(argv[1:])

    frame = {}
    path = ROOT / "runlogs" / "toast" / "bodies" / f"{args.lane}.input.json"
    for _ in range(20):
        try:
            frame = json.loads(path.read_text(encoding="utf-8"))
            break
        except (OSError, json.JSONDecodeError):
            time.sleep(0.15)
    # Aim at the desk explicitly, whatever the body currently targets: the desk is the surface that
    # background delivery provably cannot drive, so it is the place this comparison belongs.
    payload = driver_tool("list_windows", {})
    desk = next((row for row in payload.get("windows") or []
                 if "popit" in str(row.get("title") or "").lower()), None)
    if desk is None:
        print(json.dumps({"schema": SCHEMA, "refused": "desk-window-not-found"}, indent=2))
        return 2
    pid, window_id = desk.get("pid"), desk.get("window_id")

    original = cursor()
    rows = []
    for delivery in ("background", "foreground"):
        before = find(args.name, pid, window_id)
        if not before.get("found"):
            rows.append({"delivery": delivery, "refused": "control-not-found"})
            continue
        pressed = press(args.lane, pid, window_id, args.name, delivery)
        time.sleep(args.settle)
        after = find(args.name, pid, window_id)
        own_after = (after or {}).get("state")
        changed = bool(after.get("found") and before["state"] != own_after)
        rows.append({"delivery": delivery, "pressed": bool(pressed.get("ok")),
                     "route": pressed.get("route"),
                     "effect": pressed.get("effect"),
                     "before": before["state"], "after": own_after,
                     "changed": changed})

    # Put the pointer back. Foreground delivery moves it, and leaving it somewhere new is a side
    # effect this probe has no business leaving behind.
    if original.get("x") is not None:
        driver_tool("move_cursor", {"x": original["x"], "y": original["y"]})

    winner = next((row for row in rows if row.get("changed")), None)
    report = {"schema": SCHEMA, "lane": args.lane, "target": args.name,
              "window": {"pid": pid, "window_id": window_id},
              "cursor_restored": original, "rows": rows,
              "foreground_works": bool(winner and winner["delivery"] == "foreground"),
              "any_works": bool(winner),
              "conclusion": (
                  f"{winner['delivery']} delivery changed the control, so the delivery mode is "
                  f"what decides whether a web-hosted control acts" if winner else
                  "neither delivery mode changed the control, so this surface's controls are "
                  "inert whatever the input route")}
    out = OWN / "foreground-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  target {args.name} on the desk (pid {pid})")
    for row in rows:
        if "delivery" in row and "changed" not in row:
            print(f"  {row['delivery']:12s} {row.get('refused')}")
            continue
        print(f"  {row['delivery']:12s} pressed={str(row['pressed']):5s} "
              f"route={str(row['route']):18s} changed={row['changed']}")
        if row["changed"]:
            print(f"      {json.dumps(row['before'])} -> {json.dumps(row['after'])}")
    print(f"\n  any_works={report['any_works']} foreground_works={report['foreground_works']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
