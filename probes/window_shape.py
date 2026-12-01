"""Read the desktop through the driver and print exactly what each window reports.

`probes/civilian_driver.py` produced a receipt with `count: 0` while reporting `ok: true`. Before
patching anything, this prints the raw rows so the cause is observed rather than guessed: which
fields exist, what `is_on_screen` actually holds, and which rows survive the filter the probe
applies.

    python probes/window_shape.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
CREATE_NO_WINDOW = 0x08000000


def main() -> int:
    done = subprocess.run([str(DRIVER), "call", "list_windows"], capture_output=True,
                          text=True, timeout=45, creationflags=CREATE_NO_WINDOW)
    payload = json.loads(done.stdout or "{}")
    rows = payload.get("windows") or []
    print(f"returncode {done.returncode}  rows {len(rows)}")
    print(f"top keys: {sorted(payload)}")
    if rows:
        print(f"fields  : {sorted(rows[0])}")
    survivors = 0
    for row in rows:
        keep = bool(row.get("is_on_screen"))
        survivors += 1 if keep else 0
        print(f"  keep={keep!s:5s} on_screen={row.get('is_on_screen')!s:5s} "
              f"min={row.get('minimized')!s:5s} layer={row.get('layer')!s:4s} "
              f"app={str(row.get('app_name'))[:16]:18s} title={str(row.get('title'))[:30]}")
    print(f"\n  the probe's filter keeps {survivors} of {len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
