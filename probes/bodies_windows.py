"""List the body windows on the real desktop, with their geometry and stacking order.

Four bodies are running; this confirms they are four separate windows on the screen rather than
four processes writing frames while only one is visible. That distinction matters because the
frames come from the body's own writes, while the window list comes from the driver's view of the
desktop — so agreement between them is evidence the bodies really exist as surfaces.

    python probes/bodies_windows.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
OWN = pathlib.Path(__file__).resolve().parent
CREATE_NO_WINDOW = 0x08000000
WIDTH, HEIGHT = 176, 208


def main() -> int:
    done = subprocess.run([str(DRIVER), "call", "list_windows"], capture_output=True,
                          text=True, timeout=45, creationflags=CREATE_NO_WINDOW)
    payload = json.loads(done.stdout or "{}")
    rows = payload.get("windows") or []
    bodies = []
    for row in rows:
        bounds = row.get("bounds") or {}
        if not str(row.get("app_name", "")).startswith("python"):
            continue
        if int(bounds.get("width") or 0) != WIDTH or int(bounds.get("height") or 0) != HEIGHT:
            continue
        bodies.append({"pid": row.get("pid"), "title": row.get("title"),
                       "x": bounds.get("x"), "y": bounds.get("y"),
                       "w": bounds.get("width"), "h": bounds.get("height"),
                       "z": row.get("z_index"), "on_screen": row.get("is_on_screen")})

    # Two bodies at the same coordinates would stack invisibly on top of each other.
    positions = [(row["x"], row["y"]) for row in bodies]
    report = {"schema": "popit.bodies-windows/1", "bodies": bodies,
              "count": len(bodies), "positions": positions,
              "overlapping": len(positions) != len(set(positions)),
              "all_on_screen": all(row.get("on_screen") for row in bodies),
              "expected": 4}
    out = OWN / "bodies-windows.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  body windows on the desktop: {len(bodies)}")
    for row in bodies:
        print(f"    pid={str(row['pid']):>7}  {row['w']}x{row['h']} at "
              f"({row['x']},{row['y']})  z={row['z']}  {row['title']}")
    print(f"\n  overlapping={report['overlapping']}  all_on_screen={report['all_on_screen']}")
    print(f"  receipt: {out}")
    return 0 if len(bodies) >= 4 else 1


if __name__ == "__main__":
    raise SystemExit(main())
