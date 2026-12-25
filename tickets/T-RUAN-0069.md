# T-RUAN-0069 Door turn route for one old chat turn

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0069`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. The orange star marks this piece. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Add the door `turn` route. It reads one old chat turn by thread id and turn id. It returns exact words with a BLAKE3 digest. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope`, `script`, `gate`, `program-refresh`, `run`, `record`, `commit` and `push` routes. GitHub issue comment tool. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | `tickets/T-SABLE-0051.md`, issue `alacripose/systems_orchestration_manager#170`, prior record `probes/T-RUAN-0065/record.md` and the W57 door source. |
| 9. Dependencies | Freebuff cloud history auth on the host, release keys, prose writer and pinned gate. |
| 10. Expected changes | Add the `turn` module, the `main.rs` arm and verb list. Add the Cargo manifest and lock entries, this ticket, probe receipts, the `tickets/T-SABLE-0051.md` update and the issue comment. |
| 11. Acceptance criteria | The candidate door returns old turn `f56de7ea` byte for byte with its BLAKE3 digest. A missing turn returns a named refusal in door shape. The route list names `turn` with `--thread` and `--turn` on one line. |
| 12. Tests and probes | Candidate run on turn `f56de7ea`, a missing turn, a missing thread and the unknown-subcommand route list. The door saves both proof receipts. |
| 13. Evidence requirements | Keep the ticket digest, source digests, build result, both route receipts and candidate digest. Keep the live door digest, gate receipt, commit result and push result. |
| 14. External side effects | One branch commit and push. One comment on GitHub issue `#170`. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door must not move. The cloud auth token stays out of stdout, chat and files. The office shares the candidate target directory at `F:/agent_god_build/targets/office`. |
| 18. Completion and refusal conditions | Complete when the candidate returns the exact turn with its digest and the named refusals. Complete when the ticket and the issue carry updates and the commit lands. Stop on any refusal or failed gate. |

## One: docket

The door cannot read one old chat turn. Sable hit `REFUSED unknown-subcommand` for `chat --id 8b49385a` and `REFUSED flag-not-taken` for `read --path ... --chat 8b49385a`. Six legacy rows stay `owner_verbatim: unread` because of that gap.

This ticket adds one route of its own. It does not add a flag to `read`. It does not add a catch-all matcher.

## Two: route shape

The verb is `turn`. It takes `--thread <id>` and `--turn <id>` as its own flags. Every door act requires the door ticket.

A held read returns JSON with `held`, `route`, `thread`, `turn`, `text`, `bytes`, `digest`, `ticket` and `refusal`. The `text` field carries the exact UTF-8 bytes of the turn words. The `digest` field carries the BLAKE3 digest of those bytes.

A missing thread returns `thread-absent`, a missing turn returns `turn-absent`, and an ambiguous prefix returns `thread-ambiguous` or `turn-ambiguous`. The refusal object keeps the same shape as the door's other refusals.

## Three: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/turn.rs` | New module for cloud history lookup and exact turn read. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Add the arm, the verb name and the route-list usage line. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/Cargo.toml` | Add direct dependencies for the cloud read. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/Cargo.lock` | Lock file update if cargo changes it. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0069.md` | This ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0069/` | Build, proof, gate and record evidence. |
| `tickets/T-SABLE-0051.md` | Add receipt paths and the new candidate door digest. |

## Four: live door

The live door binary stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala says otherwise. This ticket reports the new candidate digest and leaves the swap as Ala's decision.
