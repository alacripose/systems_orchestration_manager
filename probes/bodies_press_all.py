"""Press the pinned button from every body, and prove each press landed on a control.

The press was measured for one lane. The objective asks for bodies per civilian, so a press that
only works for Lattice is a body type that cannot act for the others. This runs the same act
through each lane's own civilian identity and reports, per lane, what it pressed, the route the
driver took, and the receipt it wrote.

`effect: unverifiable` is passed through unchanged. The driver confirms it dispatched an Invoke
through the accessibility channel; it does not confirm the button's handler ran, and this does not
upgrade that.

    python probes/bodies_press_all.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
LANES = ("lattice", "buffy", "qwen", "alacrity")
SCHEMA = "popit.bodies-press-all/1"


def main() -> int:
    rows = []
    for name in LANES:
        frame_path = FRAMES / f"{name}.input.json"
        row = {"civilian": name}
        if not frame_path.is_file():
            row["state"] = "no-frame"
            rows.append(row)
            continue
        frame = json.loads(frame_path.read_text(encoding="utf-8"))
        sight = frame.get("sight") or {}
        window = sight.get("window") or {}
        if not window.get("pid") or not window.get("window_id"):
            row["state"] = "no-window"
            rows.append(row)
            continue
        done = subprocess.run(
            [sys.executable, str(OWN / "civilian_driver.py"),
             "--civilian", name, "--task", "press",
             "--pid", str(window["pid"]), "--window-id", str(window["window_id"]),
             "--role", "Button", "--name", "Pin"],
            capture_output=True, text=True, timeout=120, cwd=str(OWN))
        try:
            summary = json.loads(done.stdout or "{}")
        except json.JSONDecodeError:
            row["state"] = "lane-unreadable"
            rows.append(row)
            continue
        receipt = pathlib.Path(str(summary.get("receipt") or ""))
        if not receipt.is_file():
            row["state"] = "no-receipt"
            rows.append(row)
            continue
        payload = json.loads(receipt.read_text(encoding="utf-8"))
        reading = payload.get("reading") or {}
        pressed = reading.get("pressed") or {}
        row.update({
            "state": "pressed" if reading.get("ok") else "refused",
            "role": pressed.get("role"), "name": pressed.get("name"),
            "index": pressed.get("index"),
            "route": reading.get("route"), "delivery": reading.get("delivery"),
            "effect": reading.get("effect"),
            "digest": str(payload.get("reading_digest"))[:24],
            "receipt": receipt.name,
            "named_the_body": payload.get("driver") == name,
        })
        rows.append(row)

    good = [row for row in rows if row.get("state") == "pressed"
            and str(row.get("role") or "").lower() == "button"
            and row.get("route") == "accessibility" and row.get("named_the_body")]
    report = {"schema": SCHEMA, "rows": rows, "lanes": len(LANES),
              "pressed": len(good), "all_pressed": len(good) == len(LANES)}
    out = OWN / "bodies-press-all.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'civilian':10s} {'state':8s} {'pressed':16s} {'route':14s} effect")
    for row in rows:
        pressed = f"{row.get('role')} · {row.get('name')}" if row.get("role") else "-"
        print(f"  {row['civilian']:10s} {row['state']:8s} {pressed:16s} "
              f"{str(row.get('route')):14s} {row.get('effect')}")
    print(f"\n  pressed {report['pressed']}/{report['lanes']}")
    print(f"  receipt: {out}")
    return 0 if report["all_pressed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
