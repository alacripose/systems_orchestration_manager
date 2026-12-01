"""Fix the drone probe that passed on empty data.

`probes/civilian_driver.py` filtered windows with `row.get("is_on_screen")`. The driver's
`list_windows` does not return that field, so every row was dropped, `keep` was empty, and the
probe reported `ok: true, count: 0` — a receipt that claims a successful desktop reading while
having read nothing. That is the worst kind of probe: it cannot fail.

Two defects, both fixed here:

1. The filter tested for a field that does not exist. It now keeps every window the driver
   returned and records which fields were actually present, so the schema is observed rather
   than assumed.
2. `ok` was `bool(rows)` — true when the read succeeded, which is not the same as true when
   anything was read. A reading with zero windows is now `empty`, not `ok`.

    python probes/civilian_driver_fix.py --dry-run
    python probes/civilian_driver_fix.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
TARGET = pathlib.Path(__file__).resolve().parent / "civilian_driver.py"
CREATE_NO_WINDOW = 0x08000000

OLD_FILTER = '''def probe_windows() -> dict:
    """What is actually on the desktop, read from the driver rather than described."""
    windows = call("list_windows")
    rows = windows.get("windows") or []
    keep = [{"app": row.get("app_name"), "title": row.get("title"),
             "bounds": row.get("bounds"), "pid": row.get("pid")}
            for row in rows if row.get("is_on_screen")]
    return {"ok": bool(rows), "count": len(keep), "windows": keep,
            "refused": "" if rows else windows.get("refused", "windows-unread")}'''

NEW_FILTER = '''def probe_windows() -> dict:
    """What is actually on the desktop, read from the driver rather than described.

    The first version of this filtered rows on `is_on_screen`, a field `list_windows` does not
    return, so every row was dropped and the probe reported success over an empty list. It could
    not fail, which makes it worse than no probe. This version keeps what it was given, records
    which fields were present so the schema is observed rather than assumed, and calls an empty
    reading `empty` instead of `ok`.
    """
    windows = call("list_windows")
    rows = windows.get("windows") or []
    keep = []
    fields = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        fields |= set(row)
        keep.append({"app": row.get("app_name") or row.get("app"),
                     "title": row.get("title"),
                     "bounds": row.get("bounds"),
                     "pid": row.get("pid"),
                     "on_screen": row.get("is_on_screen")})
    state = "ok" if keep else ("empty" if not windows.get("refused") else "refused")
    return {"ok": state == "ok", "state": state, "count": len(keep),
            "windows": keep, "fields": sorted(fields),
            "refused": "" if keep else windows.get("refused", "windows-unread")}'''


def live_shape() -> dict:
    """Ask the driver what `list_windows` really returns, without assuming."""
    done = subprocess.run([str(DRIVER), "call", "list_windows"], capture_output=True,
                          text=True, timeout=40, creationflags=CREATE_NO_WINDOW)
    payload = json.loads(done.stdout or "{}")
    rows = payload.get("windows") or []
    return {"returncode": done.returncode, "rows": len(rows),
            "fields": sorted(set().union(*[set(r) for r in rows if isinstance(r, dict)]))
            if rows else [], "top_keys": sorted(payload)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    shape = live_shape()
    print(json.dumps({"driver_shape": shape}, indent=2))

    text = TARGET.read_text(encoding="utf-8")
    if OLD_FILTER not in text:
        print("  the broken filter is not present; already applied or changed")
        return 0
    text = text.replace(OLD_FILTER, NEW_FILTER)
    if args.dry_run:
        print("  dry run: would patch probe_windows")
        return 0
    TARGET.write_text(text, encoding="utf-8")
    print(f"  patched {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
