"""Append section 14, the restore of the three Debian registers, to the audit.

The append goes through the dev kit's file door like every other write of this chat.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

REPORT = "docs/audits/2026-12-11-register-loss.md"

SECTION = """
## 14. The three Debian registers were rebuilt, and what wrote the stubs

### 14.1 The process that wrote the stubs, with receipts

Two writes of the same chat, hours apart, each over the family carrier:

| Time (local) | Process | Output |
|---|---|---|
| 04:01 | `projects/prose-audit/debian_writer.py` | five-line stubs, kept in `projects/prose-audit/debian-writer/*.md`, 73 to 75 bytes |
| 04:17 | `projects/prose-audit/register_writer.py` | four-line stubs, kept in `projects/prose-audit/debian-register/*.md`, 166 to 168 bytes |

The destructive step is `outside_rewrite()` in `debian_writer.py`, lines 42 to 52. It splits the
register at `gate.canon_ranges()` and rebuilds every segment outside the generated blocks through
`gate.rewrite()`. The rewrite kept the heading and the audit heading and dropped every body line, so
each register came out as a title, `## Family project audit` and nothing else. The writer saved that
output, scanned its own saved copy, found nothing to report in a near-empty file, copied the saved
copy to the machine, then compared the machine's sha256 with the saved copy's. Both were the stub,
so the check reported `match=True`. That is the report at 04:08 saying 175 lines and two changed
lines: it measured the register it had read at 04:01 for `popit-shell`, and never measured the file
the machine held afterwards.

At 04:17 `register_writer.py` read those five-line stubs back, added a `**Register digest:**` line
and wrote four-line stubs at 11:17:30, 11:17:31 and 11:17:32 UTC, sha256 `ea339673…`, `c632a6d0…`,
`cf1e041b…`. Those bytes are kept in `evidence/debian-registers/*.AGENTS.md`, with the sha256 read
back from the machine. The four-line shape, the digests `0d366726…`, `f1c2255a…`, `91d65b61…`, and
the local files' own mtimes all agree, so the writer on the machine is named by evidence, not by
inference.

Not one of the four-line stub digests equals the surviving copy's `blake3:2d6db154…`. The stub is a
new, near-empty register. It is not an identity of the text it replaced.

### 14.2 The rebuild, source by source

Every line comes from one quoted source, in this order: the owner text first, then the project's own
section from the surviving copy on this side. Nothing is regenerated here.

| Part | Source |
|---|---|
| Block, lines 1 to 80 | `projects/prose-audit/debian-fixture/debian-popit-shell.md`, lines 1 to 80 |
| A, B, C | that copy already holds the owner text, line for line |
| D | `docs/audits/2026-12-11-block-owner-source.md`, the `<user>` row, 205 bytes |
| Heading | each register's own stub, `# <name>, family project authority` |
| Audit block | that same copy, from its heading to its end |
| `**Header digest:**` | recomputed, BLAKE3 over the block with the digest line replaced by `**Header digest:**` |
| `**Register digest:**` | recomputed with the pinned gate's own rule, as `register_writer.py` applies it |

The header digest rule is checked against an independent measurement. Applied to the untouched copy
it gives `blake3:c607201f…`, which is the value the family's own re-roll recorded at 04:08 for that
text. With part D in the owner's `<user>` form it gives `blake3:a666a18c…`, so the change is the
owner row and nothing else.

### 14.3 What the machine holds now

| Register | Lines | Bytes | SHA-256 on the machine | Equal to local | Parts |
|---|---:|---:|---|---|---|
| debian-popit-shell | 176 | 27,668 | `1ce1c15eb0e48cd9…` | yes | A B C D E present |
| debian-cua-devkit | 176 | 27,667 | `6a0c168986252195…` | yes | A B C D E present |
| debian-popit-driver | 176 | 27,669 | `f7dbc0bde8460a81…` | yes | A B C D E present |

The sha256 was read back from the machine after each write. Owner and group are `alacrity:alacrity`,
and the mode is `-rw-r--r--`. Register digests: `blake3:35fc60bf…`, `blake3:acede05c…`,
`blake3:6e702b48…`. Data: `evidence/debian-registers/restored-frames.tsv`.

The damaged state is kept on the machine too: each stub was copied to `AGENTS.md.stub-20261211T111730`
before the write, so the four-line text can still be read where it was written.

### 14.4 The text this restore replaced, and the one thing still open

At 11:40, when the backup was taken, the machine did not hold the four-line stub. It held a register
of 182 lines and 28,605, 28,604 and 28,606 bytes, with parts A, B, C and D present. Something wrote
it between 11:17 and 11:40, and it was not this chat. Its shape matches the block rebuild ticket
`tickets/FIXTURE-0007.md`: the block carries `blake3:d3536548…`, the roster line reads 56 projects,
the audit block cites canonical digest `blake3:06107000de2f`, and the Debian row reads the account
name again, not `<user>`.

| Difference | That text | This restore |
|---|---|---|
| Part A | the short sentence, plus the two upper-case insertions and the continuation | the full owner paragraph, 639 bytes |
| Parts B and C | present, displaced to lines 27 to 31 | at their owner lines 12 to 13 and 29 to 37 |
| Part D | `alacrity` | `<user>` |
| Audit block | 56 projects, `blake3:06107000de2f` | 55 projects, `blake3:a5bfccd60184` |
| Header digest | `blake3:d3536548…` | `blake3:a666a18c…` |

That text is kept as `evidence/debian-registers/pre-restore-{civilian-restore,cua-devkit,popit-driver}.md`,
28,605, 28,604 and 28,606 bytes, sha256 `a448b248…`, `bb8d31a1…`, `35790a88…`, so the comparison can
be made again. Its audit block is the newer one, and this restore wrote the older one, because the
order for this chat was the owner text and then the surviving copy on this side. **The generated
audit block and the 56-project roster still need the generator's refresh**; that is the generator's
job, not a hand edit here. The owner lines are now the owner's.

### 14.5 The record

| Item | Value |
|---|---|
| Ledger row | `debian-registers-stubbed`, kind `collision`, 2026-12-11T11:42:57Z |
| Ledger | `runlogs/cua-devkit/ledger.jsonl` |
| Owner rule, quoted in the row | "not reaching debian is an abject failure and it needs to be in your prompts" |
| Probe | `probes/2026-12-11-debian-register-restore.py` |
| Ledger probe | `probes/2026-12-11-debian-damage-ledger.py` |

The instruction the row records: a writer that rewrites a register measures the file on the machine
after the write, not its own local copy, and never passes a rewrite that keeps only headings. Not
reaching Debian is an abject failure, so a register task is not done until the sha256 on the machine
is read back and matches.
"""


def main() -> int:
    door = Dispatch(ROOT)
    current = door.call("read_file", {"path": REPORT})
    text = current.get("content") if isinstance(current, dict) else None
    if not text:
        print("read failed", str(current)[:300])
        return 1
    if "## 14. The three Debian registers were rebuilt" in text:
        print("already appended")
        return 0
    answer = door.call("write_file", {"path": REPORT, "content": text.rstrip("\n") + "\n" + SECTION})
    print(f"report {answer.get('bytes')} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
