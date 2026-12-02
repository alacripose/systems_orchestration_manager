"""Find a control whose state actually changes, so the instrument is proven before it is trusted.

`body_control_state.py` reports `dispatched-no-state-change` for the pinned button: the invoke is
delivered by accessibility and the control's `enabled`, `selected`, `value` and frame are identical
afterwards. Before that answer is allowed to stand, the instrument has to be shown to be able to
report a change at all. An instrument that always says "nothing changed" is not evidence.

So this presses each button on the desk surface and records which ones alter their own state or
another control's state. Finding at least one that responds proves the measurement can see a
change; if none respond, the honest conclusion is that this surface's buttons are inert to the
accessibility invoke, not that the measurement worked.

    python probes/desk_state_probe.py --limit 8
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
SCHEMA = "popit.desk-state-probe/1"
STATE_FIELDS = ("enabled", "selected", "value")
SKIP = {"close", "quit", "exit"}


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


def state_map(pid: int, window_id: int) -> dict:
    """Every element's label mapped to its own state fields."""
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 200, "max_depth": 16})
    out = {}
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if not label:
            continue
        out[label] = {field: node.get(field) for field in STATE_FIELDS}
        out[label]["role"] = node.get("role")
    return out


def press(lane: str, pid: int, window_id: int, name: str) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", lane,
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


def diff(before: dict, after: dict) -> list[dict]:
    changes = []
    for label, state in before.items():
        later = after.get(label)
        if later is None:
            changes.append({"label": label, "field": "present", "before": True, "after": False})
            continue
        for field in STATE_FIELDS:
            if state.get(field) != later.get(field):
                changes.append({"label": label, "field": field,
                                "before": state.get(field), "after": later.get(field)})
    for label in after:
        if label not in before:
            changes.append({"label": label, "field": "present", "before": False, "after": True})
    return changes


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lane", default="lattice")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--settle", type=float, default=1.2)
    args = parser.parse_args(argv[1:])

    frame = json.loads((FRAMES / f"{args.lane}.input.json").read_text(encoding="utf-8"))
    window = (frame.get("sight") or {}).get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2

    opening = state_map(pid, window_id)
    buttons = [label for label, state in opening.items()
               if str(state.get("role") or "").lower() in ("button", "pushbutton")
               and label.strip().lower() not in SKIP]
    rows = []
    for name in buttons[:args.limit]:
        before = state_map(pid, window_id)
        pressed = press(args.lane, pid, window_id, name)
        time.sleep(args.settle)
        after = state_map(pid, window_id)
        changes = diff(before, after)
        rows.append({"control": name, "pressed": bool(pressed.get("ok")),
                     "route": pressed.get("route"),
                     "changes": changes, "responded": bool(changes)})
        if changes:
            # Something moved; stop so the next press is not measured against a surface that the
            # previous act already changed.
            break

    responded = [row for row in rows if row["responded"]]
    report = {"schema": SCHEMA, "lane": args.lane, "window": window,
              "buttons_seen": len(buttons), "rows": rows, "tried": len(rows),
              "responded": len(responded),
              "live_control": responded[0]["control"] if responded else "",
              "instrument_proven": bool(responded),
              "conclusion": ("at least one control changed state, so the measurement can see a "
                             "change" if responded else
                             "no control on this surface changed state when invoked through the "
                             "accessibility channel")}
    out = OWN / "desk-state-probe.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'control':24s} {'pressed':7s} {'changes':7s} responded")
    for row in rows:
        print(f"  {row['control'][:24]:24s} {str(row['pressed']):7s} "
              f"{len(row['changes']):>7} {row['responded']}")
        for change in row["changes"][:3]:
            print(f"      {change['label'][:20]:20s} {change['field']}: "
                  f"{change['before']!r} -> {change['after']!r}")
    print(f"\n  instrument_proven={report['instrument_proven']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
