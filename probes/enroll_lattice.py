"""Enroll Lattice on the family dial-in roster and publish its package.

Runs inside F:/Documents/popit-shell so the project's own modules do the writing.
Never plays audio, never writes outside the desk's runlogs directory.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))

import dialin  # noqa: E402

DESK = ROOT / "runlogs" / "toast"

def main() -> int:
    desk = dialin.CivilianDialin(DESK, play=False)
    before = {row["id"] for row in desk.rows}
    row = desk.enroll(
        "Lattice",
        role="orchestrator",
        identity="civilian:lattice",
        kind="agent",
        culture="systems",
    )
    print("enrolled:", json.dumps({k: row.get(k) for k in
                                   ("id", "name", "role", "kind", "number",
                                    "number_proof", "identity")}, indent=2))
    dialled = desk.dial(dict(row))
    print("packaged:", json.dumps({k: dialled.get(k) for k in
                                   ("package", "package_digest", "package_identity",
                                    "tone_state", "verified", "verified".upper())}, indent=2))
    after = {r["id"] for r in desk.rows}
    print("added:", sorted(after - before))
    print("total civilians:", len(desk.rows))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
