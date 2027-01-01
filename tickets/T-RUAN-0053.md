# T-RUAN-0053 Shared write digest check

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0053` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0053-shared-write-cas` |
| Worktree | `lives/ruan/t-ruan-0049-install-route` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0053/record.md` |

## One: governing words and contract

Buffy directed this piece for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: scope and method

The `write` and `prove-write` routes gain an optional `--if-digest` flag.

A shared register now requires that digest. The roster file is that shared register.

A write with no digest returns `write-if-digest-required`.

A stale digest returns `write-digest-changed`. The answer names both digests.

The file stays unchanged on either refusal.

A private file still writes without a digest.

This guard is the compare-and-swap rule the handback asked for. Two writers cannot then erase a row.

The test scratch file lives under `probes/work/t51-cas/orchestration-devkit/roster.json`.

This ticket only reads the office roster for its digest. It never changes the office roster.

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0053`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add a compare-and-swap digest guard to shared-file writes. Give clear refusal codes. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools (a) | read, list, search, hash, write, prove-write, remove |
| 6. Permitted tools (b) | record, run, ticket, envelope, commit, push |
| 6. Permitted tools (c) | script, gate, install, drift, cargo |
| 7. Source material | Contract, office `AGENTS.md`, door source, issue #169, Nell and Hesper handbacks. |
| 8. Dependencies | Door source, keys, cargo, prose gate writer and runner. |
| 9. Expected changes | `act.rs` shared guard, `main.rs` flag on write and prove-write, ticket, record, selftest log, gate result and commit. |
| 10. Acceptance criteria | Missing and moved digests refuse with clear codes. Matching digest writes the scratch row. Gate passes. |
| 11. Tests and probes | Selftest rows cover required digest, changed digest, matching digest and private file. |
| 12. Evidence requirements | Selftest log, refusal answers, accepted write digest, roster digest before and after, gate result, commit digest. |
| 13. External side effects | One scratch file under `probes/work/`. One branch commit and push. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Stale digest from a race, shared file outside the roster rule, proof bound to exact bytes. |
| 17. Completion and refusal | Complete when the guard holds on a real write and refusals are clear. The scratch row lands, gate passes and the branch commits. |

## Four: route contract

| Item | Value |
| --- | --- |
| Flag | `write` and `prove-write` accept `--if-digest` with a blake3 digest or the word absent. |
| Shared path rule | A target whose path ends `orchestration-devkit/roster.json` is a shared register. |
| Missing digest | Returns `write-if-digest-required` and names the flag. |
| Changed digest | Returns `write-digest-changed` with `expected` and `current`. |
| Absent digest | The word `absent` matches a file that does not exist yet. |
| Matching digest | The write proceeds through the existing proof and gate path. |
| Private file | A path outside the shared rule needs no digest. |

## Five: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.
