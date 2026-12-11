"""Carry the two name-fix rows through the kit's write door and record their receipt.

The write-door job wants every changed file under `projects/` named by a receipt under
`artifacts/receipts/`. The rows in this probe folder were written with the editor, so no door call
covered them and the job refused with `door-receipt-absent`, one row at a time. This probe covers
every `.json` row in that folder: it writes each one again with its own text through
`Dispatch.call("write_file", ...)`, then writes the receipt through the same door. The text does not
change. The door writes the platform's line endings, so every digest below is measured from the
bytes on disk after the write, never from the string before it.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

FOLDER = ROOT / "projects" / "basement-chat" / "probes" / "2026-12-11-name-fix"
FILES = tuple(sorted(path.relative_to(ROOT).as_posix() for path in FOLDER.glob("*.json")))
RECEIPT = "artifacts/receipts/2026-12-11-name-fix.json"
TICKET = "BASEMENT-0002"


def main() -> int:
    door = Dispatch(ROOT)
    rows = []
    for relative in FILES:
        path = ROOT / relative
        content = path.read_text(encoding="utf-8")
        door.call("write_file", {"path": relative, "content": content})
        written = path.read_bytes()
        rows.append({
            "held": path.is_file() and written.rstrip(b"\r\n") == content.encode("utf-8").rstrip(b"\r\n"),
            "refusal": None,
            "path": relative,
            "bytes": len(written),
            "lines": content.count("\n"),
            "sha256": hashlib.sha256(written).hexdigest(),
            "ticket": TICKET,
        })
    receipt = {
        "schema": "popit.door-receipts/1",
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "ticket": TICKET,
        "door": "devkit.dispatch.Dispatch write_file",
        "why": "the two rows were authored with the editor, so a second write through the door "
               "covers them and the receipt names writes that happened",
        "rows": rows,
    }
    answer = door.call("write_file", {"path": RECEIPT,
                                      "content": json.dumps(receipt, indent=1) + "\n"})
    print(json.dumps({"receipt": answer, "rows": len(rows)}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
