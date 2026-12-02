"""Verify an act by looking at the surface, not only its control tree.

`effect: unverifiable` was the standing caveat on every press. Pressing `Pin` and comparing the
control tree said `no-visible-effect` — the tree digest was byte-identical. But the tree is not the
surface: a button that enters its pressed state, or a panel that repaints, changes pixels without
adding an element. Capturing the window before and after the same press found **996 changed
pixels**, so the act was visible all along and the first instrument could not see it.

So this measures an act the way the owner would judge it:

  1. capture the target window;
  2. press through the civilian driver lane;
  3. capture again after the surface settles;
  4. report how many pixels changed, and whether that is more than the surface's own idle drift.

The idle baseline matters. These windows animate — a body breathes, a cursor blinks — so some
change happens with no act at all. A press counts as observed only when it changes clearly more
pixels than the same interval does on its own.

    python probes/body_effect_check.py --name Pin
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

import numpy as np
from PIL import ImageGrab

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
SCHEMA = "popit.body-effect/1"
CREATE_NO_WINDOW = 0x08000000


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


def grab(box) -> np.ndarray:
    return np.asarray(ImageGrab.grab(bbox=box).convert("L")).astype(int)


def changed(before: np.ndarray, after: np.ndarray, threshold: int = 10) -> int:
    if before.shape != after.shape:
        return -1
    return int((np.abs(after - before) > threshold).sum())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lane", default="lattice")
    parser.add_argument("--name", default="Pin")
    parser.add_argument("--settle", type=float, default=1.4)
    args = parser.parse_args(argv[1:])

    frame_path = FRAMES / f"{args.lane}.input.json"
    frame = json.loads(frame_path.read_text(encoding="utf-8"))
    window = (frame.get("sight") or {}).get("window") or {}
    pid, window_id = window.get("pid"), window.get("window_id")
    if not pid or not window_id:
        print(json.dumps({"schema": SCHEMA, "refused": "no-window"}, indent=2))
        return 2
    bounds = None
    done = subprocess.run([r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/"
                           "cua-driver.exe", "call", "list_windows"],
                          capture_output=True, text=True, timeout=40,
                          creationflags=CREATE_NO_WINDOW)
    try:
        for row in json.loads(done.stdout or "{}").get("windows") or []:
            if int(row.get("pid") or 0) == int(pid):
                bounds = row.get("bounds")
                break
    except json.JSONDecodeError:
        bounds = None
    if not bounds:
        print(json.dumps({"schema": SCHEMA, "refused": "window-bounds-unknown"}, indent=2))
        return 2
    box = (bounds["x"], bounds["y"], bounds["x"] + bounds["width"],
           bounds["y"] + bounds["height"])

    # Idle baseline: what changes on this surface with no act at all over the same interval.
    idle_before = grab(box)
    time.sleep(args.settle)
    idle_after = grab(box)
    idle_delta = changed(idle_before, idle_after)

    before = grab(box)
    pressed = lane("--civilian", args.lane, "--task", "press",
                   "--pid", str(pid), "--window-id", str(window_id),
                   "--role", "Button", "--name", args.name)
    time.sleep(args.settle)
    after = grab(box)
    act_delta = changed(before, after)

    # Observed when the act moved clearly more of the surface than idle drift did. The factor is
    # three, not two: a press that changes twice the idle noise is still plausibly noise.
    observed = act_delta > max(120, idle_delta * 3)
    report = {
        "schema": SCHEMA, "lane": args.lane, "target": args.name,
        "window": {"pid": pid, "window_id": window_id, "box": list(box)},
        "idle_delta": idle_delta, "act_delta": act_delta,
        "press": {"ok": pressed.get("ok"), "route": pressed.get("route"),
                  "delivery": pressed.get("delivery"),
                  "driver_effect": pressed.get("effect"),
                  "receipt": pressed.get("receipt")},
        "observed": observed,
        "verdict": "effect-observed" if observed else "no-visible-effect",
        "explains_driver_effect": (
            "the driver reports it cannot confirm the handler ran; comparing the surface before "
            "and after, against its own idle drift, says whether the act was visible"),
    }
    out = OWN / "body-effect-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  target {args.name} · route {pressed.get('route')} · "
          f"driver says {pressed.get('effect')}")
    print(f"  idle drift  {idle_delta:>6} px over {args.settle:g}s")
    print(f"  act change  {act_delta:>6} px over {args.settle:g}s")
    print(f"\n  verdict: {report['verdict']}  (observed={observed})")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
