"""Record the Debian register damage and the restore in the authority log.

One collision row, through the dev kit's own ledger door, with the owner's rule quoted verbatim.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

DETAIL = (
    "On 2026-12-11 at 04:01 the family writer projects/prose-audit/debian_writer.py replaced each of the three "
    "Debian registers with a five-line stub: its outside_rewrite() rebuilt the text outside the generated blocks "
    "from gate.rewrite() and kept only the heading and the audit heading. It then verified its own local output "
    "against the file it had just copied, so the check agreed with itself, and it measured only the register it "
    "had read, never the one on the machine. At 04:17 projects/prose-audit/register_writer.py read those five-line "
    "stubs, appended a Register digest line and wrote four-line stubs of 167, 166 and 168 bytes to "
    "/home/alacrity/civilian-restore/AGENTS.md, /home/alacrity/cua-devkit/AGENTS.md and "
    "/home/alacrity/popit-driver/AGENTS.md at 11:17:30 to 11:17:32 UTC, sha256 ea339673, c632a6d0 and cf1e041b. "
    "The 175-line text survived only as the 03:37 copy projects/prose-audit/debian-fixture/debian-popit-shell.md "
    "(27,582 bytes, sha256 b36c702b). Restored at 11:40 UTC from that copy: block lines 1 to 80 with part D "
    "returned to the owner form home/<user>, the audit block from the same copy, and both digests recomputed by "
    "the family's own rules, giving 176 lines, 27,668, 27,667 and 27,669 bytes, sha256 1ce1c15e, 6a0c1689 and "
    "f7dbc0bd, sha256 equal on both sides, owner alacrity:alacrity. The 28,605-byte text found on the machine at "
    "11:40, a later regeneration that still carried the injected Work surface lines and the localized Debian row, "
    "is kept as evidence/debian-registers/pre-restore-*.md."
)
INSTRUCTION = (
    "A writer that rewrites a register must measure the file on the machine after the write, not its own local "
    "copy, and must never pass a rewrite that keeps only headings. Not reaching Debian is an abject failure: a "
    "register task is not done until the sha256 on the machine is read back and matches."
)
OWNER_VERBATIM = "not reaching debian is an abject failure and it needs to be in your prompts"


def main() -> int:
    door = Dispatch(ROOT)
    answer = door.call("ledger_record", {
        "code": "debian-registers-stubbed",
        "kind": "collision",
        "detail": DETAIL,
        "instruction": INSTRUCTION,
        "owner_verbatim": OWNER_VERBATIM,
    })
    print(json.dumps(answer, indent=1)[:600])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
