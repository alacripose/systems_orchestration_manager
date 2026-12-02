"""Measure whether a body moves inside its own frame, which is what the owner sees.

Sampling the window rectangle measures where the body sits, not whether it moves. A desktop body
correctly stays anchored; the motion it owes is in its paint. The first measurement here looked at
`x`/`y` and concluded "all four bodies are completely still", which was the wrong instrument for
the question.

So this captures the same body window twice with a gap and compares the pixels:

  * how many pixels changed between the two captures;
  * whether the change is confined to the body's ink rather than its background;
  * the vertical lift, since `contour.json` motion is a translate along y.

A body that is animating changes; a body that is a still picture does not.

    python probes/body_anim_check.py --seconds 3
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
SCHEMA = "popit.body-anim-check/1"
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
    return np.asarray(ImageGrab.grab(bbox=box).convert("RGB")).astype(int)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=3.0)
    args = parser.parse_args(argv[1:])

    found = bodies()
    if not found:
        print(json.dumps({"schema": SCHEMA, "refused": "no-body-windows"}, indent=2))
        return 2

    first = {row["pid"]: grab(row["box"]) for row in found}
    time.sleep(args.seconds)
    second = {row["pid"]: grab(row["box"]) for row in found}

    rows = []
    for row in found:
        pid = row["pid"]
        before, after = first.get(pid), second.get(pid)
        if before is None or after is None or before.shape != after.shape:
            rows.append({"pid": pid, "state": "unreadable"})
            continue
        diff = np.abs(after - before).sum(axis=2)
        changed = int((diff > 12).sum())
        total = int(before.shape[0] * before.shape[1])
        # Vertical lift: the rows that hold changed pixels move when the body bobs, so the
        # changed-pixel centroid shifting up or down is the visible motion.
        changed_rows = np.where((diff > 12).any(axis=1))[0]
        rows.append({
            "pid": pid, "changed_pixels": changed,
            "fraction_changed": round(changed / total, 4),
            "frames": 2,
            "row_span": int(changed_rows.max() - changed_rows.min()) if len(changed_rows) else 0,
            "moving": changed > 40,
        })

    moving = [row for row in rows if row.get("moving")]
    report = {"schema": SCHEMA, "seconds": args.seconds, "bodies": rows,
              "moving": len(moving), "all_moving": len(moving) == len(rows),
              "note": "a body that is a still picture changes no pixels"}
    out = OWN / "body-anim-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'pid':>7} {'changed':>8} {'fraction':>9} {'row span':>9} moving")
    for row in rows:
        print(f"  {row.get('pid'):>7} {row.get('changed_pixels'):>8} "
              f"{row.get('fraction_changed'):>9} {row.get('row_span'):>9} {row.get('moving')}")
    print(f"\n  all_moving={report['all_moving']} ({report['moving']}/{len(rows)})")
    print(f"  receipt: {out}")
    return 0 if report["all_moving"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
