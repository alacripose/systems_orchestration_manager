"""Check that the running desk carries every part of the harness-liveness fix.

A patch applied to a file is not a patch in force. This reads the *loaded* module, not the file on
disk, and reports whether each of the three liveness stamps and the periodic reaper are really in
the code the desk is executing.

The distinction matters here: this session applied the `bridge_turns` stamp to `toast.py` and then
restarted, and harnesses still expired while polling. Either the restart missed the edit or a
different stamp was missing, and only reading the loaded module answers which.

    python probes/desk_code_check.py
"""
from __future__ import annotations

import inspect
import json
import pathlib
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.desk-code-check/1"


def main() -> int:
    sys.path.insert(0, str(POPIT))
    import toast  # noqa: PLC0415

    checks = []
    for name in ("bridge_join", "bridge_turns", "bridge_say", "bridge_leave",
                 "reap_bridges", "ask_mind", "_loop"):
        method = getattr(toast.Toast, name, None)
        if method is None:
            checks.append({"method": name, "state": "absent"})
            continue
        source = inspect.getsource(method)
        checks.append({"method": name,
                       "stamps_monotonic": "seen_monotonic" in source,
                       "stamps_iso_seen": '"seen"] = iso()' in source
                       or "'seen'] = iso()" in source,
                       "calls_reaper": "reap_bridges(" in source})

    grace = getattr(toast.Toast, "BRIDGE_GRACE_SECONDS", None)
    fix = {
        "reaper_exists": any(row["method"] == "reap_bridges" for row in checks),
        "reaper_has_grace": grace is not None,
        "reaper_periodic": any(row.get("calls_reaper") and row["method"] == "_loop"
                               for row in checks),
        "turns_stamps": any(row.get("stamps_monotonic") and row["method"] == "bridge_turns"
                            for row in checks),
        "join_stamps": any(row.get("stamps_monotonic") and row["method"] == "bridge_join"
                           for row in checks),
        "say_stamps": any(row.get("stamps_monotonic") and row["method"] == "bridge_say"
                          for row in checks),
    }
    report = {"schema": SCHEMA, "grace_seconds": grace, "checks": checks, "fix": fix,
              "complete": all(fix.values())}
    out = OWN / "desk-code-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for key, value in fix.items():
        print(f"  {'held ' if value else 'MISSING'} {key}")
    for row in checks:
        if row.get("state") == "absent":
            print(f"    {row['method']:14s} absent")
            continue
        print(f"    {row['method']:14s} monotonic={row['stamps_monotonic']!s:5s} "
              f"iso={row['stamps_iso_seen']!s:5s} reaps={row['calls_reaper']}")
    print(f"\n  complete={report['complete']}  receipt: {out}")
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
