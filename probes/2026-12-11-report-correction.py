"""Append the correction and the two new artifacts to the audit report, through the door.

The report at `docs/audits/2026-12-11-register-loss.md` was written before two facts were measured:

  * 39 registers lost block lines, not 40. 40 registers show missing lines because `popit-blender`
    lost 28 lines that moved to its own log, and those are not block lines.
  * The prose pin is a CRLF digest of the pinned commit, and the gate file on disk is a later,
    uncommitted version, so the office hook refuses every document commit.

This runner reads the report through the door, adds one section, and writes it back. Digest before
and after, one act, no register touched.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

REPORT = "docs/audits/2026-12-11-register-loss.md"

SECTION = """
## 12. Correction, the owner source, and the pin fault

**The count is 39, not 40.** 39 registers lost 411 block lines. 40 registers show missing lines,
because `popit-blender` lost 28 lines that moved to its own log. A moved line is not a lost line.

### The owner source

The block rebuild can take its text from a file that comes from one commit, not from a later edit:

| Item | Value |
|---|---|
| Path | `docs/audits/2026-12-11-block-owner-source.md` |
| Commit | `e6f8b5be20f2121749a49a32cbef704ead4608fe`, parent of |
| Command | `git show e6f8b5b^:AGENTS.md` |
| Lines in that file | 502 |
| Digest of that file | `blake3:023859db2ec835aee10706514109bf40b13c2d1f678ae2997f226f35c52bd652` |
| Note bytes | 5,616 |
| Note lines | 93 |
| Note digest | `blake3:a0687ffcbbeab3d20feca7f3763be9ccb0bdc9077ee5c2834742870e61883edc` |

Part A is line 4. Part B is lines 12 and 13. Part C is lines 29 to 37, blank lines included. Part D
is line 73. Part E is line 79, the header digest, which the rebuild recomputes and never copies.
Every line carries its own BLAKE3 digest in the note.

### The restore table

`evidence/2026-12-11-register-loss/restore-table.tsv` holds 411 rows, one per missing block line:

| Column | What it holds |
|---|---|
| `project`, `root` | the register and its declared root |
| `old_line` | the line number before the 03:02 write |
| `restore_at` | the line number the rebuilt block must carry it at |
| `part` | which quotation in the note the text comes from |
| `text_digest` | BLAKE3 of that register's own old line, so a row checks itself |
| `note_ref`, `bytes` | the reference and the byte count |

| Part | Rows | What it is |
|---|---:|---|
| A | 39 | the 639-byte Work surface paragraph |
| B | 78 | the two system-message lines |
| C | 234 | the six honeypot lines |
| D | 7 | the Debian row as `<user>` |
| E | 39 | the digest line, recomputed |
| F | 14 | lines a prose rewrite altered in `ala_civ_bots_prototype` |

Bytes 59,861. Digest `blake3:6ebffe46d70514722845a19d583a41f13c1375ea73b2acd7a23bc3371415339e`.

### The pin fault

The office hook cannot run, so a document commit fails with `prose-pin-mismatch`. The pin is right
for the committed gate. The gate file on disk is a later, uncommitted version.

| Item | Value |
|---|---|
| Office pin, `tools/prose_check.py` line 19 | `3baf13626bab9e9925fa696782cf90b631ee97bf98bb8a5735880afe4a0b2dd9` |
| What that digest is | `d38f1e8:tools/family_prose_gate.py` with CRLF line endings, 967 lines |
| Gate file on disk | `3ccba83ea946f1b6b6113418d48e58cff0c0b4697f32ce870434736de943a7d0` |
| Gate file now | 1,021 lines |
| Its own repository | `F:/Documents/prose-fundamentals`, file shows `M`, 57 insertions and 3 deletions, uncommitted |

The pin is not edited here. A pin that is moved to match whatever a file says is not a pin.
`tickets/FIXTURE-0006.md` stays untracked until the office pin matches again, and that is named as
the reason rather than bypassed with a flag.
"""


def digest(data: bytes) -> str:
    import blake3

    return "blake3:" + blake3.blake3(data).hexdigest()


def main() -> int:
    door = Dispatch(ROOT)
    path = ROOT / REPORT
    before = path.read_bytes()
    text = door.call("read_file", {"path": REPORT})["content"]
    if "## 12. Correction, the owner source, and the pin fault" in text:
        print(json.dumps({"report": REPORT, "state": "already-corrected"}))
        return 0
    answer = door.call("write_file", {"path": REPORT, "content": text.rstrip("\n") + "\n" + SECTION})
    after = path.read_bytes()
    print(json.dumps({"report": REPORT, "bytes_before": len(before), "bytes_after": answer.get("bytes"),
                      "digest_before": digest(before), "digest_after": digest(after)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
