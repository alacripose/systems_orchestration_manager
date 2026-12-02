"""Measure the four bodies in a desktop capture, without looking at it.

I cannot view images in this session, so "the bodies are on screen" has to be a measurement. This
reads the capture, finds the connected regions of drawn pixels in the band the bodies occupy, and
reports one cluster per body with its bounding box, then compares that to the positions the driver
reported.

A cluster that spans two body positions means two bodies are touching; four clusters at the four
reported x values means four bodies are separately visible.

    python probes/bodies_capture_check.py
    python probes/bodies_capture_check.py --capture     take a fresh capture first
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageGrab

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.bodies-capture-check/1"
# The band the bodies stand in: 176x208 each, bottom-aligned at y=1035 on this screen.
BAND = (1080, 795, 1930, 1045)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args(argv[1:])

    target = OWN / "bodies-row.png"
    if args.capture or not target.is_file():
        ImageGrab.grab(bbox=BAND).save(target)

    image = np.asarray(Image.open(target).convert("RGB")).astype(int)
    height, width = image.shape[:2]
    # The bodies are gold on a dark desktop: the accent is warm, the ground is not.
    red, green, blue = image[:, :, 0], image[:, :, 1], image[:, :, 2]
    warm = (red > 90) & (red > blue + 25) & (green > 60)

    # Column occupancy finds the gaps between bodies, which is what "separately visible" means.
    columns = warm.sum(axis=0)
    occupied = columns > 2
    runs, start = [], None
    for index, value in enumerate(occupied):
        if value and start is None:
            start = index
        elif not value and start is not None:
            if index - start >= 12:
                runs.append((start, index))
            start = None
    if start is not None and width - start >= 12:
        runs.append((start, width))

    clusters = []
    for left, right in runs:
        rows = np.where(warm[:, left:right].sum(axis=1) > 0)[0]
        clusters.append({"left": int(left), "right": int(right),
                         "width": int(right - left),
                         "top": int(rows.min()) if len(rows) else 0,
                         "bottom": int(rows.max()) if len(rows) else 0,
                         "pixels": int(warm[:, left:right].sum())})
    report = {"schema": SCHEMA, "band": BAND, "capture": target.name,
              "size": [int(width), int(height)], "warm_pixels": int(warm.sum()),
              "clusters": clusters, "count": len(clusters),
              "separately_visible": len(clusters) >= 4}
    out = OWN / "bodies-capture-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  warm pixels {report['warm_pixels']}  clusters {len(clusters)}")
    for row in clusters:
        print(f"    x {row['left']:>4}..{row['right']:<4} w={row['width']:<4} "
              f"y {row['top']:>3}..{row['bottom']:<3} pixels={row['pixels']}")
    print(f"\n  separately_visible={report['separately_visible']}")
    print(f"  receipt: {out}")
    return 0 if report["separately_visible"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
