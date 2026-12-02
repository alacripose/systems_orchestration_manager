"""Read every body frame and report what each body can currently see and press.

Each body writes `popit.body-input/1` to `runlogs/toast/bodies/<civilian>.input.json`. This reads
them all and prints one row per lane, so a body that has gone blind is visible as a zero rather
than assumed healthy because its process is alive.

    python probes/bodies_report.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
OWN = pathlib.Path(__file__).resolve().parent
LANES = ("lattice", "buffy", "qwen", "alacrity")


def main() -> int:
    rows = []
    for name in LANES:
        path = FRAMES / f"{name}.input.json"
        if not path.is_file():
            rows.append({"civilian": name, "state": "no-frame"})
            continue
        try:
            frame = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            rows.append({"civilian": name, "state": f"unreadable: {error}"[:80]})
            continue
        sight = frame.get("sight") or {}
        rows.append({
            "civilian": name,
            "state": "framed",
            "at": frame.get("at"),
            "controller": frame.get("controller"),
            "verbs": len(frame.get("verbs") or []),
            "sight": sight.get("count"),
            "refused": sight.get("refused"),
            "front": sight.get("front"),
            "front_app": sight.get("front_app"),
            "elements": sight.get("elements"),
            "invokable": len(sight.get("invokable") or []),
            "body_type": frame.get("body_type"),
        })
    out = OWN / "bodies-report.json"
    out.write_text(json.dumps({"rows": rows}, indent=2) + "\n", encoding="utf-8")
    print(f"  {'civilian':10s} {'sight':>5} {'elem':>5} {'invok':>5} {'refused':14s} front")
    for row in rows:
        if row["state"] != "framed":
            print(f"  {row['civilian']:10s} {row['state']}")
            continue
        print(f"  {row['civilian']:10s} {str(row.get('sight')):>5} "
              f"{str(row.get('elements')):>5} {str(row.get('invokable')):>5} "
              f"{str(row.get('refused'))[:14]:14s} {str(row.get('front_app'))[:18]}")
    blind = [row["civilian"] for row in rows if not row.get("sight")]
    print(f"\n  frames: {sum(1 for row in rows if row['state'] == 'framed')}/{len(LANES)}"
          f"   blind: {blind or 'none'}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
