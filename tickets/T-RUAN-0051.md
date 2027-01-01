# T-RUAN-0051 Worktree repo selector

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0051` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0051-worktree-repo-selector` |
| Worktree | `lives/ruan/t-ruan-0049-install-route` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0051/record.md` |

## One: governing words and contract

Buffy directed this piece for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: scope and method

The `worktree` route gains an optional `--repo` selector. An empty selector keeps the office repository.

A named repository passes through the scope gate. The gate also requires a `.git` directory.

Both add modes now run against the selected repository. The new-branch add uses it. The sparse `--use` add uses it too.

A refusal names the repository in the answer.

Real check uses `F:/Documents/deadlock-model-forge-bridge`. It adds branch `ruan/t051-deadlock-demo` at `lives/ruan/t051-deadlock-demo`.

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0051`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add a repo selector to `worktree`. A civilian can then branch a non-office project. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/deadlock-model-forge-bridge`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools (a) | read, list, search, hash, write, prove-write, remove |
| 6. Permitted tools (b) | record, run, ticket, envelope, commit, push, worktree, branch-delete |
| 6. Permitted tools (c) | script, gate, install, drift, cargo, git |
| 7. Source material | Contract, office `AGENTS.md`, door source, `T-RUAN-0049` ticket, Hesper handback. |
| 8. Dependencies | Door source, keys, cargo, prose gate writer and runner. |
| 9. Expected changes | `main.rs` selector and answer fields, ticket, record, selftest log, gate result, commit and push. |
| 10. Acceptance criteria | Selector holds on a real outside repository. Refusals and selftest hold. Gate passes and the branch commits. |
| 11. Tests and probes | Selftest rows cover repo-not-git, scope refusal, missing ticket and the default office repo. |
| 12. Evidence requirements | Selftest log, real add answer, refusals, gate result, commit digest. |
| 13. External side effects | One branch commit and push. One test worktree under `lives/ruan/`. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Full disk, outside repository scope, dirty test checkout, stale branch name. |
| 17. Completion and refusal | Complete when the selector holds on a real project. Refusals hold, gate passes and the branch commits. |

## Four: route contract

| Item | Value |
| --- | --- |
| Flag | `worktree --repo` on the new-branch add and on `--use`. |
| Default | No `--repo` keeps the office repository. |
| Scope refusal | `ticket-does-not-name-the-project`, `scope-out` or `temp-path-refused` from the scope gate. |
| Not a repository | A selected path with no `.git` returns `gate-worktree-repo-not-git`. |
| Answer fields | `repo` joins `worktree`, `branch` and the existing result fields. |

## Five: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.
