"""Carry the signed collision row into logs/authority through the kit's write door.

The row is built and signed by probes/prose_pin_row, which verifies both Ed25519 signatures before
it writes. This file only moves those bytes; it holds no rule and signs nothing.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

SOURCE = ROOT / "probes" / "build" / "prose-pin-row" / "row.jsonl"


def main() -> int:
    source = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE
    content = source.read_text(encoding="utf-8")
    row = json.loads(content.strip())
    door = Dispatch(ROOT)
    answer = door.call("write_file", {"path": row["record"], "content": content})
    print(json.dumps({"write": answer, "code": row["code"],
                      "signed_claim_digest": row["signed_claim_digest"],
                      "signers": row["signers"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
