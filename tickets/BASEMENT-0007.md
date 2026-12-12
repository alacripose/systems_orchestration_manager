# BASEMENT-0007: the patched basement chat source, retrieved for Marlowe

Status: done. Perrin carried this ticket.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `BASEMENT-0007`, the office project basement-chat |
| 2. Owner instruction | the delegated owner statement. Marlowe needs the patched source the running binary came from. That source no longer sits on disk. |
| 3. Governing clause | contract clauses `18`, `45` and `46`, against rev 1.0 of the contract, `67,520` bytes, blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43a75060 |
| 4. Exact objective | find every copy of `basement_chat_posix.cpp`. Name the copy the binary came from. Put each copy in the repository as evidence, and record the probe here. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians` |
| 6. Permitted tools | `read`, `list`, `search`, `run`, `hash`, `envelope`, `record`, `write`, `prove-write`, `repo-check`, `commit` |
| 7. Source material | `projects/basement-chat/server/posix/basement_chat_posix.cpp`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. AGENTS.md read | `agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` |

## Boundary

This ticket retrieves and compares. It changes no source, no binary and no Debian file. No agent signs for Ala, and no act runs as root.

## Result

I found the copies in the table. The build report is the last row.

| Copy | Bytes | blake3 |
|---|---|---|
| `projects/basement-chat/probes/2026-12-11-collab-paint/live-cpp-2876dcbe.cpp` | `293,001` | `blake3:7f28dca9` |
| `projects/basement-chat/server/posix/basement_chat_posix.cpp` | `284,340` | `blake3:6909db6e` |
| `projects/basement-chat/probes/2026-12-11-collab-paint/tree-c73fac0.cpp` | `282,737` | `blake3:5f6dbc57` |
| `.publish/fbdh-accounts/server/posix/basement_chat_posix.cpp` | `249,740` | `blake3:0dde6925` |
| `projects/basement-chat/probes/2026-12-10-live-basement_chat_posix.cpp` | `287,101` | `blake3:d517999e` |
| `evidence/2026-12-11-pwa-harness-audit/tree/server/posix/basement_chat_posix.cpp` | `287,101` | `blake3:d517999e` |
| `probes/2026-12-11-name-fix/before.cpp` | `288,026` | `blake3:ccfd26bd` |
| `probes/2026-12-11-name-fix/after.cpp` | `288,009` | `blake3:dcd84215` |

Row one is the build copy. It holds the collab hunks. Its row in `comparison.md` names the insert, the marker and the turn bind.

## Pull path for Marlowe

The delivered file is `built-source-live-2876dcbe.cpp` in the evidence directory. `copies.json` holds its full path.

Every other copy sits beside it. Their bytes and digests are in `copies.json`.

## What changes

| File | Change |
|---|---|
| `evidence/2026-12-12-basement-chat-source/` | the copies, the probe, the comparison and the build report |
| `logs/authority/2026-12-12-basement-chat-source-retrieval.jsonl` | four rows, dual signed |
| `docs/audits/2026-12-12-basement-chat-source.md` | the report |

## Evidence

| Check | Where |
|---|---|
| every searched root with its command and output | `evidence/2026-12-12-basement-chat-source/probe.json` |
| each copy with path, bytes and digest | `evidence/2026-12-12-basement-chat-source/copies.json` |
| the insert, the marker and the build record | `evidence/2026-12-12-basement-chat-source/comparison.md` |
| the running binary strings | not read here. Root on Debian is a Marlowe act. |
