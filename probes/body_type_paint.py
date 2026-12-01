"""Prove each body type paints, and paints differently from the others.

A body type that instantiates but draws the same pixels as the sprite is not a type, it is a
label. This renders every type offscreen at the same size and compares their ink coverage and
geometry, so a type that silently fell back to the sprite is visible as a duplicate.

    python probes/body_type_paint.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

from PySide6.QtGui import QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

SCHEMA = "popit.body-type-paint/1"


def main() -> int:
    app = QApplication([])  # noqa: F841
    import family_body as fb  # noqa: PLC0415

    rows = []
    for name in fb.BODY_TYPES:
        body = fb.FamilyBody("lattice", body_type=name)
        body.resize(fb.WIDTH, fb.HEIGHT)
        body.mask()
        body.refresh()
        body.say("", 0)
        body.verbs = []
        image = QImage(fb.WIDTH, fb.HEIGHT, QImage.Format_ARGB32_Premultiplied)
        image.fill(0)
        body.render(image)

        content = 0
        top, bottom, left, right = None, None, None, None
        for y in range(fb.HEIGHT):
            for x in range(fb.WIDTH):
                colour = image.pixelColor(x, y)
                if colour.alpha() < 200:
                    continue
                content += 1
                top = y if top is None else min(top, y)
                bottom = y if bottom is None else max(bottom, y)
                left = x if left is None else min(left, x)
                right = x if right is None else max(right, x)
        rows.append({
            "type": name,
            "content_pixels": content,
            "height": (bottom - top + 1) if top is not None else 0,
            "width": (right - left + 1) if left is not None else 0,
            "top": top, "bottom": bottom,
        })

    # Two types must not be identical in both size and pixel count.
    signatures = {(row["content_pixels"], row["width"], row["height"]) for row in rows}
    report = {"schema": SCHEMA, "rows": rows,
              "distinct": len(signatures) == len(rows),
              "duplicates": [row["type"] for row in rows
                             if [other for other in rows
                                 if other is not row
                                 and (other["content_pixels"], other["width"],
                                      other["height"]) ==
                                 (row["content_pixels"], row["width"], row["height"])]]}
    out = OWN / "body-type-paint.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {row['type']:9s} pixels={row['content_pixels']:>6} "
              f"w={row['width']:>4} h={row['height']:>4} "
              f"rows {row['top']}..{row['bottom']}")
    print(f"\n  distinct={report['distinct']}")
    if report["duplicates"]:
        print(f"  duplicates: {sorted(set(report['duplicates']))}")
    print(f"  receipt: {out}")
    return 0 if report["distinct"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
