"""Check a control's own state before and after pressing it.

Two instruments have now failed to settle whether a press does anything, and both failures are
informative:

  * comparing the whole control tree said `no-visible-effect` — but a button entering its pressed
    or selected state does not add or remove an element, so the tree genuinely does not change;
  * comparing whole-window pixels said `no-visible-effect` too — but the desk surface animates on
    its own (`idle drift 2255 px` against `act change 1257 px`), so that window's own motion drowns
    the signal.

What neither looked at is the thing that would actually change: the pressed element's own state.
The driver reports `enabled`, `selected` and `value` per element. A toggle reports its result there
even when nothing else on the surface moves.

    python probes/body_control_state.py --name Pin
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
SCHEMA = "popit.body-control-state/1"
STATE_FIELDS = ("enabled", "selected", "value", "role", "label", "frame")


def driver_tool(name: str, arguments: dict, timeout: int = 45) -> dict:
    done = subprocess.run(
        [r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe", "call", name],
        input=json.dumps(arguments), capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def find_element(name_wanted: str, pid: int, window_id: int) -> dict:
    """The current row for one named control, with its state fields."""
    state = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                             "max_elements": 200, "max_depth": 16})
    for node in state.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if label.lower() == name_wanted.lower():
            return {"found": True,
                    "state": {field: node.get(field) for field in STATE_FIELDS},
                    "index": node.get("element_index"),
                    "token": node.get("element_token") or "",
                    "snapshot": state.get("snapshot_id") or ""}
    return {"found": False, "elements": len(state.get("elements") or [])}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lane", default="lattice")
    parser.add_argument("--name", default="Pin")
    parser.add_argument("--settle", type=float, default=1.2)
    args = parser.parse_args(argv[1:])

    frame = json.loads((FRAMES / f"{args.lane}.input.json").read_text(encoding="utf-8"))
    window = (frame.get("sight") or {}).get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2

    before = find_element(args.name, pid, window_id)
    if not before.get("found"):
        print(json.dumps({"schema": SCHEMA, "refused": "control-not-found",
                          "elements": before.get("elements")}, indent=2))
        return 2

    # Press through the civilian driver lane, which re-walks the tree and retries on a stale token.
    # Pressing directly with the token read above is refused (`stale_element_token`) because the
    # element cache is per window and this probe's own read replaces the snapshot it came from.
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", args.lane,
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", args.name],
        capture_output=True, text=True, timeout=120, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        summary = {}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if receipt.is_file():
        payload = json.loads(receipt.read_text(encoding="utf-8"))
        pressed = payload.get("reading") or {}
    else:
        pressed = {"refused": "lane-receipt-absent"}
    time.sleep(args.settle)
    after = find_element(args.name, pid, window_id)

    changed_fields = []
    if after.get("found"):
        for field in STATE_FIELDS:
            if before["state"].get(field) != after["state"].get(field):
                changed_fields.append({"field": field, "before": before["state"].get(field),
                                       "after": after["state"].get(field)})
    refused = bool(pressed.get("refused") or pressed.get("refusal")
                   or pressed.get("status") == "refused")
    report = {
        "schema": SCHEMA, "lane": args.lane, "target": args.name,
        "window": {"pid": pid, "window_id": window_id},
        "press": {"ok": not refused, "route": pressed.get("route"),
                  "effect": pressed.get("effect"), "result": pressed},
        "before": before.get("state"), "after": after.get("state"),
        "changed_fields": changed_fields,
        "state_observed": bool(changed_fields),
        "verdict": ("state-changed" if changed_fields
                    else ("dispatched-no-state-change" if not refused else "refused")),
    }
    out = OWN / "body-control-state.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"target": args.name, "route": pressed.get("route"),
                      "ok": not refused, "verdict": report["verdict"]}, indent=2))
    print(f"  before: {json.dumps(before.get('state'))[:150]}")
    print(f"  after : {json.dumps(after.get('state'))[:150]}")
    for entry in changed_fields:
        print(f"    {entry['field']}: {entry['before']!r} -> {entry['after']!r}")
    print(f"\n  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
