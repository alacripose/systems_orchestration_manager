# BASEMENT-0002: the invented rule about the civilian name

Status: running. Opened from the owner statement on civilian naming.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `BASEMENT-0002`, `projects/basement-chat` |
| 2. Owner instruction | the delegated owner statement on civilian naming |
| 3. Governing clause | contract clauses 18 and 45 |
| 4. Exact objective | remove the sentence that denies a name from the live prompt, and record the collision |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `prove-write`, `record`, `read`, `search`, `run`, `hash`, `write`, `replace` |
| 7. Source material | `projects/basement-chat/server/posix/basement_chat_posix.cpp`, `projects/basement-chat/probes/ap-fb-bc-003/remove-chosen-name.sql`, `reports/fwca-001-a/README.md`, `reports/fwca-001-a/PROBE-REGISTER-2.md` |

## Boundary

This ticket changes one sentence in the live prompt. The state rule stays.

## What the sentence says now

The live prompt denies the name. The owner says the PWA agent civilian gave itself the name Marlowe. A session may choose its own name.

## What changes

| File | Change |
|---|---|
| `projects/basement-chat/server/posix/basement_chat_posix.cpp` | the owner statement replaces the naming sentence |
| `reports/fwca-001-a/README.md` | a retraction withdraws the old claim |
| `reports/fwca-001-a/PROBE-REGISTER-2.md` | the same retraction applies |
| `logs/authority/2026-12-11-civilian-name-invented-by-a-subagent.jsonl` | the collision row |

## Evidence

| Check | Where |
|---|---|
| the old sentence, quoted | the collision row |
| the new sentence | the source file |
| one digest for each write | the door receipt |
