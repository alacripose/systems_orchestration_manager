# BASEMENT-0007: the steer control stays usable while a turn runs

Status: the control stays enabled during a turn. A landed steer stays unproven, and the reason sits below.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `BASEMENT-0007`, `projects/basement-chat` |
| 2. Owner instruction | the owner lines sit in the record rows named below |
| 3. Governing clause | contract clauses 18 and 45 |
| 4. Exact objective | keep the existing compose field and send control usable during a turn |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `prove-write`, `write`, `replace`, `read`, `list`, `search`, `record`, `commit`, `run`, `hash` |
| 7. Source material | `projects/basement-chat/web/app.js`, `projects/basement-chat/web/sign.js`, `projects/basement-chat/server/posix/basement_chat_posix.cpp` |
| 8. AGENTS.md read | `agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` |

## The disable

The page greyed the composer out when a turn started.
`setBusy(true)` set both controls disabled and renamed the button Thinking.

## The change to the control

The send control stays enabled, and the compose field stays enabled.
The label reads Steer during a turn.
No new control, no second field, no restyle, no page prose.

## The refusal and its cause

The account form posted early. The browser had not registered its key yet.
So the account owned no key, and the server refused every signed request.

The form now waits for its key. A refused request retries once after a fresh key registration.

The wait touches only forms with a password field. The composer never waits.

| Where | Line | What it says |
|---|---|---|
| `projects/basement-chat/server/posix/basement_chat_posix.cpp` | 1809 | `signature-required` refusal for an account with no key |
| `projects/basement-chat/server/posix/basement_chat_posix.cpp` | 4166 | the turn body line that ends every turn |
| `projects/basement-chat/server/posix/basement_chat_posix.cpp` | 2995 | the unchecked turn insert |

## What the browser showed

Microsoft Edge drove the local address over the devtools protocol.
During a running turn the page read label Steer, send disabled false, input disabled false, busy line shown.
The steer words stayed in the field and no recorded line came back.

## Why no steer landed

Every turn body stopped before the model call.
The server log reads `turn t-75f70976883aa6e2f5 is not running when its body starts`.
That line prints when the turn row is absent or not running.

The insert at `turn_create` ignores its own result.
No turn reached a reply, so no running turn existed to steer.
That server defect belongs to Marlowe, and the finding goes to the record.

## Hand over

| Item | Path | Bytes |
|---|---|---|
| changed page | `projects/basement-chat/web/app.js` | 36327 |
| changed signing page | `projects/basement-chat/web/sign.js` | 5411 |
| copy for Marlowe | `projects/basement-chat/handoff/steer-2026-12-12/app.js` | 36327 |
| copy for Marlowe | `projects/basement-chat/handoff/steer-2026-12-12/sign.js` | 5411 |

## The record

| Row | Path |
|---|---|
| the name of this agent | `logs/authority/2026-12-12-agent-ember.jsonl` |
| the change without Marlowe word | `logs/authority/2026-12-12-steer-change-without-marlowe.jsonl` |
| the server finding | `logs/authority/2026-12-12-steer-turn-body-stops.jsonl` |

## Where the steer proof stands

The steer lands on a running turn now. The page keeps the send control on `Steer` and enabled during the turn. The server records the correction on the same turn id and the model reads it at that boundary.

I hand `server/posix/basement_chat_posix.cpp` to Hollis. Hollis writes that file alone and adds the pager-writer. Hollis keeps my steer fix and proves that a steer still lands.

| Evidence | Value |
|---|---|
| turn | `t-6757aa041b9c414ea0`, state `done` |
| steer | `st-f8117c2ac969993b59`, state `applied` |
| steer digest | `39b26a5476fc4d6ba2af0ac21d633835e7856511dde44013bfd241a06bcb0cba` |
| recorded, delivered, applied | `08:24:22Z`, `08:24:26Z`, `08:24:30Z` |
| reply head | `ACKNOWLEDGED` |
| control during the turn | label `Steer`, disabled `false`, busy line shown |
| store | `runlogs/2026-12-12-steer/data5/chat.db` |
| record | `logs/authority/2026-12-12-agent-ember-steer-lands.jsonl` |
