"""Press the body's own pinned button and prove the act goes out through the driver.

The body draws `contour.json` `controls.plus` as `#dpi-up`. This probe exercises the path the mouse
would take: build the body, read the target it would press from its last sight, dispatch the act on
the worker pool, and read the receipt it wrote.

It is deliberately not a click on the Qt widget. A synthetic `mousePressEvent` would prove the
signal fires; what needs proving is that the act reaches the attested driver and leaves a receipt,
because that is the difference between a body that probes Windows and a drawing of a button.

    python probes/body_press_check.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(OWN))

from PySide6.QtWidgets import QApplication  # noqa: E402

SCHEMA = "popit.body-press-check/1"
ACTS = ROOT / "runlogs" / "toast" / "bodies" / "acts.jsonl"


def main() -> int:
    app = QApplication([])  # noqa: F841
    import family_body as fb  # noqa: PLC0415

    body = fb.FamilyBody("lattice")
    body.resize(fb.WIDTH, fb.HEIGHT)
    # Give the desktop read a moment: the target comes from what the body saw, not from a guess.
    body.request_windows()
    deadline = time.time() + 30
    while time.time() < deadline and not (body.sight.get("invokable") or []):
        app.processEvents()
        time.sleep(0.2)

    target = body.invokable_target()
    report = {"schema": SCHEMA,
              "sight": {"count": body.sight.get("count"),
                        "front": body.sight.get("front"),
                        "elements": body.sight.get("elements"),
                        "invokable": len(body.sight.get("invokable") or [])},
              "target": target,
              "pinned": {"selector": "#dpi-up",
                         "from": "contour.json controls.plus",
                         "radius": fb.pinned(body.shape).get("radius")}}
    if not target:
        report["press"] = {"refused": "no-invokable-target",
                           "why": "pressing with no verified element would be a blind click"}
        out = OWN / "body-press-check.json"
        out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 2

    before = ACTS.read_text(encoding="utf-8").count("\n") if ACTS.is_file() else 0
    started = body.press_pinned()
    report["queued"] = started
    deadline = time.time() + 60
    while time.time() < deadline and body.act_busy:
        app.processEvents()
        time.sleep(0.2)
    receipt = body.last_act or {}
    # The press goes through the civilian driver lane, so the answer arrives as `lane` with the
    # route and effect on it. Reporting only the old raw-driver keys printed nulls for a press
    # that had in fact reached the accessibility channel.
    lane = receipt.get("lane") or {}
    report["receipt"] = {"ok": receipt.get("ok"), "effect": receipt.get("effect"),
                         "route": receipt.get("route"),
                         "delivery": lane.get("delivery"),
                         "lane_receipt": receipt.get("lane_receipt"),
                         "reading_digest": receipt.get("reading_digest")}
    report["result"] = lane.get("result")
    after = ACTS.read_text(encoding="utf-8").count("\n") if ACTS.is_file() else 0
    report["acts_recorded"] = after - before
    report["pressed_through_driver"] = bool(receipt) and after > before
    out = OWN / "body-press-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2)[:1600])
    print(f"\n  pressed_through_driver={report['pressed_through_driver']}")
    print(f"  receipt: {out}")
    return 0 if report["pressed_through_driver"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
