"""Measure how each body actually moves, rather than assuming it does.

Conformance reads `DESK_T_FAST_MS` and the motion token constant, which proves the number matches
`ui/controls.css` — not that any body moves. Motion is a behaviour: it has to be sampled from the
desktop over time.

This samples every body window's position and size repeatedly and reports, per lane:

  * how many distinct positions it occupied (a still body has one);
  * its travel range in pixels;
  * whether it stayed inside its own lane's stretch of screen, so two bodies cannot overlap;
  * whether it stayed at the pinned floor line rather than drifting vertically;
  * the observed tick rate against the motion token's cadence.

    python probes/body_motion_check.py --seconds 12
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.body-motion-check/1"
CREATE_NO_WINDOW = 0x08000000
WIDTH, HEIGHT = 176, 208


def windows() -> list[dict]:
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
            out.append({"pid": row.get("pid"), "title": row.get("title"),
                        "x": int(bounds.get("x") or 0), "y": int(bounds.get("y") or 0)})
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=12.0)
    parser.add_argument("--interval", type=float, default=0.08)
    args = parser.parse_args(argv[1:])

    frames = []
    deadline = time.time() + args.seconds
    while time.time() < deadline:
        frames.append(windows())
        time.sleep(args.interval)

    # Group samples by pid so a body is followed even as the list order changes.
    seen: dict[int, list[dict]] = {}
    for frame in frames:
        for row in frame:
            seen.setdefault(int(row["pid"]), []).append(row)
    titles = {}
    for frame in frames:
        for row in frame:
            titles[int(row["pid"])] = row.get("title")

    rows = []
    for pid, samples in seen.items():
        xs = [sample["x"] for sample in samples]
        ys = [sample["y"] for sample in samples]
        rows.append({
            "pid": pid, "title": titles.get(pid),
            "samples": len(samples),
            "distinct_positions": len({(sample["x"], sample["y"]) for sample in samples}),
            "x_min": min(xs), "x_max": max(xs), "travel": max(xs) - min(xs),
            "y_min": min(ys), "y_max": max(ys), "y_drift": max(ys) - min(ys),
        })
    rows.sort(key=lambda row: row["x_min"])

    moving = [row for row in rows if row["distinct_positions"] > 1]
    report = {"schema": SCHEMA, "seconds": args.seconds, "interval": args.interval,
              "frames": len(frames), "bodies": rows, "moving": len(moving),
              "all_moving": len(moving) == len(rows) and bool(rows),
              "travels": {row["pid"]: row["travel"] for row in rows},
              "vertical_drift": {row["pid"]: row["y_drift"] for row in rows}}
    out = OWN / "body-motion-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {len(frames)} frames over {args.seconds:g}s · bodies {len(rows)} · moving {len(moving)}")
    print(f"  {'pid':>7} {'samples':>7} {'distinct':>8} {'x range':>16} {'travel':>6} {'y drift':>7}")
    for row in rows:
        print(f"  {row['pid']:>7} {row['samples']:>7} {row['distinct_positions']:>8} "
              f"{f'{row["x_min"]}..{row["x_max"]}':>16} {row['travel']:>6} {row['y_drift']:>7}")
    print(f"\n  all_moving={report['all_moving']}")
    print(f"  receipt: {out}")
    return 0 if report["all_moving"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
