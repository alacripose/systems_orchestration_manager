"""Measure whether body types move in their own way, not just look different.

Four silhouettes that animate to one rhythm are one body in four costumes. The objective pairs
"body types per civilians" with "motion", so this samples each body's frame repeatedly and reports
the motion's *character*:

  * how much moves (`changed_ratio`) — a hovering drone and a breathing person differ;
  * how fast the picture changes between samples (`flip_rate`) — cadence, not shape;
  * how far the drawn content shifts vertically (`lift_span`).

Pixel counts alone would not settle it: a wide body changes more pixels than a narrow one even at
the same amplitude. Cadence and flip rate are per-frame, so they compare across shapes.

    python probes/body_motion_types.py --samples 8 --interval 0.25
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

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.body-motion-types/1"
CREATE_NO_WINDOW = 0x08000000
WIDTH, HEIGHT = 176, 208


def bodies() -> list[dict]:
    done = subprocess.run([str(DRIVER), "call", "list_windows"], capture_output=True,
                          text=True, timeout=40, creationflags=CREATE_NO_WINDOW)
    try:
        payload = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return []
    out = []
    for row in payload.get("windows") or []:
        bounds = row.get("bounds") or {}
        if (int(bounds.get("width") or 0) == WIDTH
                and int(bounds.get("height") or 0) == HEIGHT):
            out.append({"pid": row.get("pid"),
                        "box": (int(bounds["x"]), int(bounds["y"]),
                                int(bounds["x"]) + WIDTH, int(bounds["y"]) + HEIGHT)})
    return out


def grab(box) -> np.ndarray:
    return np.asarray(ImageGrab.grab(bbox=box).convert("L")).astype(int)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--interval", type=float, default=0.25)
    args = parser.parse_args(argv[1:])

    found = bodies()
    if not found:
        print(json.dumps({"schema": SCHEMA, "refused": "no-body-windows"}, indent=2))
        return 2

    series: dict[int, list[np.ndarray]] = {row["pid"]: [] for row in found}
    for _ in range(args.samples):
        for row in found:
            series[row["pid"]].append(grab(row["box"]))
        time.sleep(args.interval)

    rows = []
    for pid, frames in series.items():
        if len(frames) < 3:
            rows.append({"pid": pid, "state": "too-few-samples"})
            continue
        # Consecutive-frame change: how much the picture differs between adjacent samples.
        deltas = [int((np.abs(frames[index + 1] - frames[index]) > 10).sum())
                  for index in range(len(frames) - 1)]
        # Total change across the whole window: how much the body moves over the sample period.
        spread = int((frames[-1] != frames[0]).sum())
        total = int(frames[0].size)
        # Vertical span of the moving content. Reading "rows with content" off a raw grayscale
        # frame found the background, not the body — every sample reported lift 0 because the
        # topmost non-dark row never changed. The lift is measured instead from the difference
        # between the first and last frame: the rows that actually changed are the part that moved.
        moving = np.abs(frames[-1] - frames[0]) > 10
        moving_rows = np.where(moving.any(axis=1))[0]
        lift_span = int(moving_rows.max() - moving_rows.min()) if len(moving_rows) else 0
        rows.append({
            "pid": pid, "state": "sampled", "samples": len(frames),
            "mean_delta": round(sum(deltas) / len(deltas), 1),
            "max_delta": max(deltas),
            "flip_rate": round(sum(1 for value in deltas if value > 20) / len(deltas), 3),
            "changed_ratio": round(spread / total, 4),
            "lift_span": lift_span,
        })

    sampled = [row for row in rows if row["state"] == "sampled"]
    deltas = [row["mean_delta"] for row in sampled]
    lifts = [row["lift_span"] for row in sampled]
    report = {"schema": SCHEMA, "samples": args.samples, "interval": args.interval,
              "bodies": rows,
              "distinct_cadence": len({round(value, 1) for value in deltas}) == len(deltas),
              "distinct_lift": len(set(lifts)) == len(lifts),
              "note": ("four silhouettes on one rhythm are one body in four costumes")}
    out = OWN / "body-motion-types.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    # cp1252 cannot encode a delta sign, and printing it raised UnicodeEncodeError after the
    # samples had already been taken. ASCII only in the table.
    print(f"  {'pid':>7} {'mean d':>7} {'max d':>6} {'flip':>6} {'changed':>8} {'lift':>5}")
    for row in sampled:
        print(f"  {row['pid']:>7} {row['mean_delta']:>7} {row['max_delta']:>6} "
              f"{row['flip_rate']:>6} {row['changed_ratio']:>8} {row['lift_span']:>5}")
    print(f"\n  distinct_cadence={report['distinct_cadence']} "
          f"distinct_lift={report['distinct_lift']}")
    print(f"  receipt: {out}")
    return 0 if report["distinct_cadence"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
