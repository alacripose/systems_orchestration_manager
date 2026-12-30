# T-BUFFY-0054: Read one Freebuff thread through the door, read-only

Status: open. Author Wick. Buffy asked for this ticket.

| Field | Value |
|---|---|
| Branch | `wick/chat-read` |
| Worktree | `lives/wick/chat-read` |
| Opened | `2026-12-29` |
| Contract | Rev `1.2` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0054` on `systems_orchestration_manager`, dated `2026-12-29`. |
| 2. Owner instruction | Buffy asked to find the Freebuff chat store and add a read-only door verb `chat-read` that returns one thread's turns as text, with a ticket and a commons row per read, then prove it on an old thread and an unknown id. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md` and `AGENT-language.md`. Rule of Three verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Objective | Add one read-only door verb `chat-read --chat <id> --ticket <id>` that reads the desktop store's turns and refuses an unknown id by name. No writes to any chat store, no mirror of chat text. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, branch worktree `lives/wick/chat-read`, and the desktop store under `C:/Users/ala/.config/freebuff-desktop`. |
| 6. Permitted tools | Existing office door binary, Rust build with the small profile, and the existing office tooling. No push, no live door overwrite, no paid work. |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/outbox.rs`, the desktop store `C:/Users/ala/.config/freebuff-desktop/projects/*/desktop-v2.db`. |
| 8. Dependencies | The Rust toolchain, the shared target folder, and the existing read-only SQLite DLL `winsqlite3.dll` on Windows. |
| 9. Expected changes | New module `chat_read.rs`, one verb name in `VERBS` and `ARM_NAMES`, one dispatch arm, and selftest rows. |
| 10. Acceptance criteria | `chat-read` returns an old thread's turns as text, refuses an unknown chat id by name, opens every database read-only, and queues one commons row per read. |
| 11. Tests and probes | Selftest rows plus real calls through the built binary for one old thread and one unknown id. |
| 12. Evidence requirements | Ticket digest, real answers quoted, list of stores checked, and digest of the built binary. |
| 13. External side effects | One branch commit under Wick. No push, no live door overwrite, no chat store write. |
| 14. Required approvals | Buffy's brief authorizes this branch work and the ticket. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | The desktop store is not ours. The verb must open SQLite with `SQLITE_OPEN_READONLY` and never write, create, checkpoint or migrate. Cloud-executed threads can have zero local turn rows. |
| 17. Completion and refusal | Done when the verb answers, the old thread and unknown id are proved, and the report names what is local and what is cloud-only. Refuse any write to the store, any chat mirror, any push and any live door overwrite. |
| 18. Links | This ticket, `route/README.md`, and `C:/Users/ala/.config/freebuff-desktop/projects`. |

## Findings

The desktop app keeps per-project SQLite databases at
`C:/Users/ala/.config/freebuff-desktop/projects/<project>/desktop-v2.db`.
The tables are `threads` and `messages`; `messages.parts_json` holds the turn parts. Some old
threads hold local turn rows (for example `shploingus-clean` has 1813 rows, latest 2026-10-28).
Some newer cloud-executed threads hold a `threads` row and zero `messages` rows; the thread
`1fb42ce4-712b-4db5-adc7-54ad44ae2c29` is one of those: `execution_target = cloud`, zero rows.

The cloud-side copy is not another local store. The hosted browser partition holds an IndexedDB
`freebuff-thread-cache` keyed by cloud run ids and heights under the cloud account id; it does not
hold this thread id. The cloud chat API is `GET https://www.codebuff.com/api/v1/cloud/history/chats/<id>`
with a Bearer token the desktop stores encrypted in `state.json.auth-secrets.json`; the door will
not read those secrets and no chat mirror is made.

## Buffy's answers, 2026-12-29

1. Keep refusing cloud-only threads. No cloud route through the app's signed-in session. The door never reads the desktop auth session or the encrypted secrets, and never stores a token.
2. Keep `held: false`, `refusal: "chat-turns-not-local"`.
3. Text and tool markers only. Reasoning parts stay out of the returned text.
4. Page by turns: `--limit` default 20, `--offset` default 0, cap each turn's `text` at 200,000 characters with `truncated` and the true length beside it.
5. Use the verb name `chat-read`.
6. Add `chat-read` to `ANSWER_ROUTE_PROBES`.
7. Commit `tickets/T-BUFFY-0054.md` on branch `wick/chat-read`.

## Outbox lock record, 2026-12-29 20:38 MST

- PID 12468 `devkit-example.exe`, start 19:50:01 MST, age about 48 minutes at check time. Not killed.
- PID 7628 `devkit-example.exe`, start 20:37:20 MST, exited and left `logs/records/commons-outbox.jsonl.lock` at 20:37.
- No flush progress: `commons-outbox.jsonl` 36,623 bytes, mtime 20:36; 57 lines, 57 pending rows, 7 pending `r-chatread-` rows before.
- Lock cleared at 20:38:45 MST. Flush through the built door returned `outbox-load-gate-refused` (`io_some_avg10` 64.71 and 66.55 against limit 40; finished turns last 15m 0), `sent: 0`.
- After: 57 lines, 57 pending rows, 7 pending `r-chatread-` rows. No process killed.

## Rule of Three

Rule of Three verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".
This change adds one new module and one verb; it does not refactor a first or second pattern.
