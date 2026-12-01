"""Body types: one shape per civilian lane, all cut from the same contour.

The objective, verbatim: *"you could always have body types per civilians like drones"*.

A body type is not a second body. It is the same `FamilyBody` with a different silhouette, so the
contour, the pinned button and the motion token stay the authorities and only the proportions
change. That is what makes a drone look like a drone and a courier look like a courier while both
still read as family surfaces.

Each type is expressed as proportions of the ink box, never as pixel coordinates, because the ink
box is what the contour publishes and a fixed pixel would cross the frame at another size.

    python probes/body_types.py            list the types and their proportions
    python probes/body_types.py --draw     render one of each offscreen and measure the ink
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(OWN))

SCHEMA = "popit.body-types/1"

# Proportions of the ink box. `head` and `torso` are fractions of the ink height; `width` is a
# fraction of the ink width; `legs` is the fraction of remaining height given to legs.
TYPES = {
    # The office's own body: a person-shaped sprite with a head, torso, pin and legs.
    "sprite": {"head": 0.30, "torso": 0.42, "width": 0.55, "legs": 0.22,
               "pin_size": 0.62, "eyes": True, "label": "civilian sprite"},
    # A drone: no head, a wide flattened hull and four short legs. It reads as a machine on the
    # desk rather than a person, which is what a read-only prober should look like.
    "drone": {"head": 0.0, "torso": 0.30, "width": 0.86, "legs": 0.16,
              "pin_size": 0.42, "eyes": False, "label": "probe drone",
              "hull": 0.34, "struts": 4},
    # A courier: taller and thinner, carrying a package card. For the lane that moves receipts
    # between projects.
    "courier": {"head": 0.22, "torso": 0.50, "width": 0.42, "legs": 0.26,
                "pin_size": 0.50, "eyes": True, "label": "courier",
                "packet": True},
    # An ear: a low sitting shape with a wide dish, for the lane that only listens.
    "ear": {"head": 0.0, "torso": 0.26, "width": 0.78, "legs": 0.10,
            "pin_size": 0.36, "eyes": False, "label": "ear",
            "dish": True},
}

# Which lane gets which body. A civilian not named here falls back to `sprite`, so a new name
# still has a body instead of refusing.
LANE = {
    "lattice": "sprite",
    "buffy": "courier",
    "qwen": "ear",
    "alacrity": "drone",
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--draw", action="store_true")
    args = parser.parse_args(argv[1:])

    report = {"schema": SCHEMA, "types": TYPES, "lane": LANE,
              "default": "sprite",
              "authorities": {"contour": "contour.json", "button": "#dpi-up",
                              "motion": "ui/controls.css"}}
    if args.draw:
        from PySide6.QtWidgets import QApplication  # noqa: PLC0415
        app = QApplication([])  # noqa: F841
        import family_body as fb  # noqa: PLC0415
        rendered = []
        for name, spec in TYPES.items():
            body = fb.FamilyBody("lattice", body_type=name)
            body.resize(fb.WIDTH, fb.HEIGHT)
            body.mask()
            rendered.append({"type": name, "ink": [round(v, 2) for v in body.ink],
                             "spec": spec})
        report["rendered"] = rendered
    out = OWN / "body-types.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for name, spec in TYPES.items():
        print(f"  {name:9s} head={spec['head']:<5} torso={spec['torso']:<5} "
              f"width={spec['width']:<5} legs={spec['legs']:<5} {spec['label']}")
    print(f"\n  lane: {json.dumps(LANE)}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
