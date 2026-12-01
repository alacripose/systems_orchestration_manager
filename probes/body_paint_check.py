"""Render a family body offscreen and assert its content is inside its ink box.

A body that is masked but paints nothing looks identical to a body that is not running: the
owner sees a frame with an empty interior. This probe renders the widget to an image on the
real code path and measures where the pixels actually land, so "the body draws" is a
measurement rather than a claim.

    python probes/body_paint_check.py
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

from PySide6.QtGui import QImage, QPainter  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

SCHEMA = "popit.body-paint-check/1"


def main() -> int:
    app = QApplication([])  # noqa: F841 - required before any widget
    import family_body as fb  # noqa: PLC0415

    body = fb.FamilyBody("lattice")
    body.resize(fb.WIDTH, fb.HEIGHT)
    body.mask()
    body.refresh()
    body.say("Lattice - systems orchestration", 400)
    body.verbs = ["greet", "taunt", "answer", "name-care"]

    image = QImage(fb.WIDTH, fb.HEIGHT, QImage.Format_ARGB32_Premultiplied)
    image.fill(0)
    # render(target: QPaintDevice, ...) drives the widget's own paintEvent, so this measures
    # the real code path. The painter overload needs a targetOffset, which is easy to get
    # wrong, so render straight onto the image instead.
    body.render(image)

    ink_x, ink_y = body.ink
    inner = (int(ink_x) + 1, int(ink_y) + 1,
             fb.WIDTH - int(ink_x) - 1, fb.HEIGHT - int(ink_y) - 1)

    painted = 0
    rows_hit: set[int] = set()
    gold = 0
    # The ink box is where *content* goes. The frame stroke is a separate layer that traces
    # the clip, by design outside the ink, so it is not counted as overflow. True overflow is
    # bright content outside the ink box but still inside the clip, eroded past the stroke:
    # that is content that would be cut by the contour.
    from PySide6.QtCore import QPointF  # noqa: PLC0415
    # A stroke is antialiased, so its last solid pixel can sit a pixel inside the ink line.
    # The tolerance is stated as a number rather than hidden: two pixels, which is inside the
    # 1.0 frame stroke plus its antialias fringe.
    stroke_band = 4.0
    tolerance = 2
    content_outside = 0
    content_total = 0
    for y in range(fb.HEIGHT):
        for x in range(fb.WIDTH):
            colour = image.pixelColor(x, y)
            if colour.alpha() < 8:
                continue
            painted += 1
            rows_hit.add(y)
            bright = (colour.red() + colour.green() + colour.blue()) / 3.0
            if colour.red() > 150 and colour.green() > 110 and colour.blue() < 130:
                gold += 1
            # Content is a *solid* ink pixel: the bone or gold palette drawn opaque. The
            # material wash is the same palette at alpha 12 and the frame stroke is the
            # primary brown at ~48% alpha, so an opaque test separates them cleanly. Testing
            # brightness alone made the wash read as content and produced a false overflow.
            if colour.alpha() < 200:
                continue
            content_total += 1
            is_gold_local = (colour.red() > 150 and colour.green() > 110
                             and colour.blue() < 130)
            if inner[0] - tolerance <= x <= inner[0] + inner[2] + tolerance \
                    and inner[1] - tolerance <= y <= inner[1] + inner[3] + tolerance:
                continue
            near_edge = any(
                not body.clip_path.contains(QPointF(x + dx, y + dy))
                for dx, dy in ((-stroke_band, 0), (stroke_band, 0),
                               (0, -stroke_band), (0, stroke_band))
            )
            if not near_edge and body.clip_path.contains(QPointF(x, y)):
                content_outside += 1
            del is_gold_local

    # The figure should occupy the middle band, which is exactly the part that was blank.
    middle = [y for y in rows_hit if 50 <= y <= fb.HEIGHT - 60]
    report = {
        "schema": SCHEMA,
        "size": [fb.WIDTH, fb.HEIGHT],
        "ink_inset": [round(ink_x, 2), round(ink_y, 2)],
        "painted_pixels": painted,
        "content_pixels": content_total,
        "content_outside_ink": content_outside,
        "rows_with_content": len(rows_hit),
        "middle_rows_with_content": len(middle),
        "gold_pixels": gold,
        "checks": {
            "paints-something": painted > 500,
            "paints-the-middle": len(middle) > 20,
            "content-inside-the-ink": content_outside == 0,
            "has-the-accent": gold > 0,
        },
    }
    report["passed"] = all(report["checks"].values())
    out = OWN / "body-paint.json"
    import json
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
