"""Append the Debian rows and the 29-root accounting to the audit report, through the door.

Reads the report through the pinned devkit door, adds section 13, and writes it back. Idempotent:
a second run reports that the section is already there.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path("F:/Documents/systems_orchestration_manager")
sys.path.insert(0, str(ROOT))

from devkit.dispatch import Dispatch  # noqa: E402

REPORT = "docs/audits/2026-12-11-register-loss.md"
HEADING = "## 13. Debian was reached, and the 29 roots are accounted for"

SECTION = """
## 13. Debian was reached, and the 29 roots are accounted for

**Debian was reached this session.** The carrier is `popit-shell/debian_view._ssh`:

```
wsl.exe -d Debian -u root -- sh -c "cd /root; ssh -o BatchMode=yes -i m0/id_ed25519 root@<host> '<remote>'"
```

The host answered `cua-driver` as `root`, and all three registers were read. The address comes from
`popit-shell/runlogs/toast/debian-host.txt` and is not written here.

### 13.1 The three Debian registers

| Register | Path | Lines | Bytes | SHA-256 | mtime |
|---|---|---:|---:|---|---|
| debian-popit-shell | `/home/alacrity/civilian-restore/AGENTS.md` | 4 | 167 | `ea339673…` | 2026-12-11 11:17:30 UTC |
| debian-cua-devkit | `/home/alacrity/cua-devkit/AGENTS.md` | 4 | 166 | `c632a6d0…` | 2026-12-11 11:17:31 UTC |
| debian-popit-driver | `/home/alacrity/popit-driver/AGENTS.md` | 4 | 168 | `cf1e041b…` | 2026-12-11 11:17:32 UTC |

All three are four-line stubs written inside two seconds of each other at 04:17 local. Each stub is a
title, a heading, a digest line and a blank:

```
# debian-popit-shell, family project authority

## Family project audit
**Register digest:** `blake3:0d3667262d31b88cadf19e9bb310faa7fed083599dad436aa9b7d91bc61c3866`
```

The bytes are in `evidence/debian-registers/` and in `stub-bytes.tsv`.

### 13.2 What each one carries now, part by part

| Part | debian-popit-shell | debian-cua-devkit | debian-popit-driver |
|---|---|---|---|
| A, Work surface | absent | absent | absent |
| B, system-message example | absent | absent | absent |
| C, honeypot example | absent | absent | absent |
| D, Debian row | absent | absent | absent |
| E, digest line | absent | absent | absent |

So these three did not lose eleven lines. They lost the whole register, including the block.

### 13.3 What debian-popit-shell carried before 11:17

A byte copy of the register was taken at 03:37 local and is kept at
`projects/prose-audit/debian-fixture/debian-popit-shell.md`: 175 lines, 27,582 bytes,
SHA-256 `b36c702bc10ad50334786b6e7244c2962154af9dd1b4ae2f41e183d2152b4036`,
BLAKE3 `blake3:2d6db154ee646ee1d37c1a2d0c89f7176bbcc19e77bc71d5f96764481961db5a`.

| Part | Old line | Bytes | State in that copy |
|---|---:|---:|---|
| A | 4 | 639 | present, the full owner paragraph |
| B | 12 | 39 | present |
| B | 13 | 175 | present |
| C | 29 | 41 | present |
| C | 30 | 8 | present |
| C | 31 | 136 | present |
| C | 33 | 623 | present |
| C | 35 | 555 | present |
| C | 37 | 203 | present |
| D | 73 | 211 | altered: the account name, not `<user>` |
| E | 79 | 92 | present, digest `blake3:cdd54cd…` |

Line by line: `evidence/2026-12-11-register-loss/debian-prior-state.tsv`.

The rebuild writes parts A, B and C into all three, and writes part D in the owner's `<user>` form.

### 13.4 The two registers with no earlier copy

`debian-cua-devkit` and `debian-popit-driver` have no copy on either host. What was probed, by name:

| Place | Result |
|---|---|
| The project directory on Debian | one 4-line stub, no backup |
| `.freebuff` and `runlogs` in each project | no register text |
| `find /home/alacrity -maxdepth 4 -name 'AGENTS*' -size +2k` | one hit, `Documents/income-engine`, that project's own 122-line register dated 2026-11-30 with no part B or C |
| `/root`, `/srv`, `/tmp` | no copy |
| The office evidence, `civilian-restore` runlogs and probes, the popit-shell runlogs | references and digests, no text |

What the audit did record at 02:04 UTC in `civilian-restore/runlogs/audit-full-2026-12-11.json`:

| Register | Digest at 02:04 | State |
|---|---|---|
| debian-popit-shell | `blake3:145dc9a9…` | refused, `auditor-instruction-omitted` |
| debian-cua-devkit | `blake3:69d5dc1f…` | refused, `auditor-instruction-omitted` |
| debian-popit-driver | `blake3:b0d54a96…` | refused, `auditor-instruction-omitted` |

A digest is an identity, not a text. These two registers' text is gone from both hosts.

### 13.5 The restore table now carries Debian

`evidence/2026-12-11-register-loss/restore-table.tsv`: 444 rows, `blake3:3e345c38a77f5e4c270c3035b5cd0a2b1536837c749ab7f17a0a9cdb5cdbbc72`.

| Group | Rows |
|---|---:|
| Desktop registers | 411 |
| Three Debian registers, 11 block lines each | 33 |

A `baseline` column was added: the desktop rows name their commit or the pre-injection block, and the
Debian rows name the popit-shell copy or say there is none.

### 13.6 The owner's Debian row is the `<user>` form

Part D was quoted from the office register, and the office had written the account name into that
line. The owner's line keeps `<user>`, so part D now comes from
`git -C F:/Documents/popit-shell show 59c58d3^:AGENTS.md`, line 73, 205 bytes.

| Item | Value |
|---|---|
| Note | `docs/audits/2026-12-11-block-owner-source.md` |
| Note bytes | 5,870 |
| Note lines | 96 |
| Note digest | `blake3:ad97f9585906089b815c0392208767d3359d5c6e13b196bc3989a6cf33f22e25` |

### 13.7 The 29 roots with no git history

Table: `evidence/2026-12-11-register-loss/no-git-roots.tsv`. Every one of the 29 is named there
with its path, line count, byte count, digest, mtime, the rollout's before and after digest, any
earlier copy, any twin root, and its part state.

| Measure | Value |
|---|---|
| Roots measured | 29 |
| Changed by the rollout | 29 |
| Part state, all 29 | A altered, B absent, C absent, D altered, E present |
| Roots with an earlier copy | 5: `bspt`, `minidoc`, `agent_god_files`, `openlock_modern`, `income-engine` |
| Those copies hold part B or C | 0: four date from 2026-11-20, and `income-engine`'s copy is on Debian dated 2026-11-30 |
| Roots with a twin on another drive | 1: `portal_shell` (C:) against `portal-shell` (F:) |
| Twin files equal | no: two different registers, so neither is the other's earlier copy |
| Roots with no earlier copy anywhere probed | 24 |

The 24 names: `agent_god_build`, `civ_target`, `laya-cua-agent`, `stripe`,
`wayfinder-hand`, `Reduced_CSDK_10_F`, `goose-work`, `gpui-probe`, `mods`, `shploingus-mod-sources`,
`AWSO_BSPT-main`, `Reduced_CSDK_13`, `citadel_compiler`, `Project8_Staging`,
`Reduced_CSDK_10_Staging`, `open_deadlock_core_10_D`, `open_deadlock_core_11_D`, `Reduced_CSDK_10_D`,
`Reduced_CSDK_12_D`, `citadel_lua`, `Community_SDK_11`, `Deadlock_Compiler_Assistant`,
`Reduced_CSDK_12_Downloads`, and `portal_shell` whose twin differs.

For each of the 24 the row names what was probed: the root, `AGENTS-LOG.md`, `AGENTS-INDEX.md`,
`*.bak`, `*.orig`, `docs/history/AGENTS*`, the Debian machine under `/home/alacrity` at depth four,
`/root`, `/srv` and `/tmp`. A row with no earlier copy says so after those probes, not instead of
them.
"""


def main() -> int:
    door = Dispatch(ROOT)
    path = ROOT / REPORT
    before = path.read_bytes()
    text = door.call("read_file", {"path": REPORT})["content"]
    if HEADING in text:
        print(json.dumps({"report": REPORT, "state": "already-present"}))
        return 0
    answer = door.call("write_file", {"path": REPORT, "content": text.rstrip("\n") + "\n" + SECTION})
    after = path.read_bytes()
    import blake3

    print(json.dumps({"report": REPORT, "bytes_before": len(before), "bytes_after": answer.get("bytes"),
                      "digest_before": "blake3:" + blake3.blake3(before).hexdigest(),
                      "digest_after": "blake3:" + blake3.blake3(after).hexdigest()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
