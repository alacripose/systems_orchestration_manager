"""Find which controls on the desk surface actually respond, by observation.

Pressing `Pin` had no visible effect: the control tree digest was byte-identical before and after
(`probes/body_effect_check.py` → `no-visible-effect`). That is not a measurement failure — it says
the control did nothing. The question then is which controls do.

This walks the invokable controls, presses each one through the civilian driver lane, and compares
the tree digest around it. A control that changes the tree responded; one that leaves it identical
did not. Nothing is assumed about which are live.

Only one act is attempted per control and the tree is allowed to settle, because several presses in
quick succession would attribute one control's effect to the next.

    python probes/desk_controls_live.py --limit 8
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
SCHEMA = "popit.desk-controls-live/1"


def lane(*args: str, timeout: int = 120) -> dict:
    done = subprocess.run([sys.executable, str(OWN / "civilian_driver.py"), *args],
                          capture_output=True, text=True, timeout=timeout, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "lane-unreadable"}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"refused": "lane-receipt-absent"}
    payload = json.loads(receipt.read_text(encoding="utf-8"))
    return {**(payload.get("reading") or {}), "receipt": str(receipt)}


def fingerprint(reading: dict) -> str:
    rows = sorted([[entry.get("index"), str(entry.get("role") or ""),
                    str(entry.get("name") or "")]
                   for entry in reading.get("invokable") or []],
                  key=lambda row: (row[0] if row[0] is not None else -1))
    return "blake3:" + hashlib.blake2b(json.dumps(rows, sort_keys=True).encode("utf-8"),
                                       digest_size=32).hexdigest()[:24]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lane", default="lattice")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--settle", type=float, default=1.0)
    args = parser.parse_args(argv[1:])

    frame_path = FRAMES / f"{args.lane}.input.json"
    frame = json.loads(frame_path.read_text(encoding="utf-8"))
    window = (frame.get("sight") or {}).get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2

    state = lane("--civilian", args.lane, "--task", "state",
                 "--pid", str(pid), "--window-id", str(window_id))
    candidates = [entry for entry in (state.get("invokable") or [])
                  if str(entry.get("role") or "").lower() == "button"
                  and str(entry.get("name") or "").strip()]
    # Skip a control whose press would close the desk out from under the measurement.
    skip = {"close", "quit", "exit"}
    candidates = [entry for entry in candidates
                  if str(entry.get("name")).strip().lower() not in skip][:args.limit]

    rows = []
    for entry in candidates:
        name = str(entry.get("name")).strip()
        before = fingerprint(lane("--civilian", args.lane, "--task", "state",
                                  "--pid", str(pid), "--window-id", str(window_id)))
        pressed = lane("--civilian", args.lane, "--task", "press",
                       "--pid", str(pid), "--window-id", str(window_id),
                       "--role", "Button", "--name", name)
        time.sleep(args.settle)
        after_state = lane("--civilian", args.lane, "--task", "state",
                           "--pid", str(pid), "--window-id", str(window_id))
        after = fingerprint(after_state)
        changed = before != after
        rows.append({"name": name, "index": entry.get("index"),
                     "pressed": bool(pressed.get("ok")),
                     "route": pressed.get("route"),
                     "tree_changed": changed,
                     "verdict": "responds" if changed else "no-visible-effect",
                     "controls_after": len(after_state.get("invokable") or [])})
        # A control that changed the surface may have opened a page or moved focus; stop here so the
        # next press is not measured against a different surface.
        if changed:
            break

    responded = [row for row in rows if row["tree_changed"]]
    report = {"schema": SCHEMA, "lane": args.lane, "window": window,
              "rows": rows, "tried": len(rows), "responded": len(responded),
              "live_control": responded[0]["name"] if responded else "",
              "note": ("the driver cannot confirm a handler ran; comparing the control tree "
                       "before and after says whether the act changed the surface")}
    out = OWN / "desk-controls-live.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'control':22s} {'pressed':7s} {'route':14s} {'changed':7s} verdict")
    for row in rows:
        print(f"  {row['name'][:22]:22s} {str(row['pressed']):7s} "
              f"{str(row['route']):14s} {str(row['tree_changed']):7s} {row['verdict']}")
    print(f"\n  responded {report['responded']}/{report['tried']} · "
          f"live control: {report['live_control'] or 'none found'}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
