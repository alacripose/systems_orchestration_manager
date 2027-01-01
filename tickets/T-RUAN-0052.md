# T-RUAN-0052 Signed worktree remove and branch delete

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0052` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0052-signed-remove` |
| Worktree | `lives/ruan/t-ruan-0049-install-route` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0052/record.md` |

## One: governing words and contract

Buffy directed this piece for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: scope and method

`worktree --remove` now requires a signed proof over its claim. The claim names the path, branch, head and ticket.

The new `branch-delete` route deletes one branch under its own signed claim. The claim names the repo, branch, head and ticket.

Both routes refuse an absent proof. They refuse a malformed envelope and a bad signature. They refuse a proof for another claim.

Neither route deletes `main` or `master`.

A branch held by a worktree returns `branch-delete-checked-out`.

Real checks use branch `ruan/nope`. That branch is a stray from a failed probe. They also use test worktree `lives/ruan/t051-deadlock-demo` on branch `ruan/t051-deadlock-demo`.

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0052`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Make `worktree --remove` hold a signed claim. Add a signed `branch-delete` route. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/deadlock-model-forge-bridge`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools (a) | read, list, search, hash, write, prove-write, remove |
| 6. Permitted tools (b) | record, run, ticket, envelope, commit, push, worktree, branch-delete |
| 6. Permitted tools (c) | script, gate, install, drift, cargo, git |
| 7. Source material | Contract, office `AGENTS.md`, door source, Hesper handback, issue #169. |
| 8. Dependencies | Door source, keys, cargo, prose gate writer and runner. |
| 9. Expected changes | `concurrent.rs`, `main.rs` remove and delete arms, ticket, record, selftest log, gate result, commit and push. |
| 10. Acceptance criteria | Both routes hold signed claims and refusals hold. The delete route removes `ruan/nope`. Selftest and gate pass. |
| 11. Tests and probes | Selftest rows cover proof absent, malformed, mismatch, exact match, main refusal and branch absent. |
| 12. Evidence requirements | Selftest log, signed remove answer, delete answer with head, refusals, gate result, commit digest. |
| 13. External side effects | Deletes branch `ruan/nope`. Removes the test worktree. One branch commit and push. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Wrong branch deleted, dirty worktree, proof for another act, stray branches owned by others. |
| 17. Completion and refusal | Complete when both signed routes hold and `ruan/nope` is gone. Refusals hold, gate passes and the branch commits. |

## Four: route contract

| Item | Value |
| --- | --- |
| Remove claim | `worktree-remove` over path, branch, head and ticket. |
| Remove flags | `worktree --remove` with `--ticket` and `--proof`, plus optional `--repo`. |
| Remove refusals | `receipt-absent`, `envelope-absent`, `envelope-malformed`, signature codes, `receipt-not-this-worktree-remove`, `gate-worktree-detached-refused`, `gate-worktree-branch-unlisted`, `worktree-remove-failed` |
| Delete claim | `branch-delete` over repo, branch, head and ticket. |
| Delete flags | `branch-delete` with `--branch`, `--ticket`, `--proof` and optional `--repo`. |
| Delete refusals | `act-not-ticketed`, `receipt-absent`, envelope codes, `branch-delete-branch-absent`, `branch-delete-main-refused`, `branch-delete-repo-not-git`, scope codes, `gate-branch-delete-branch-unlisted`, `receipt-not-this-branch-delete`, `branch-delete-checked-out`, `branch-delete-failed` |

## Five: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.

Other civilians keep their stray branches. Their owners must ask for a delete first.
