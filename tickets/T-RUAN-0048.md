# T-RUAN-0048 Door issue close verb

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0048` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0048-issue-close` |
| Worktree | `lives/ruan/t-ruan-0048-issue-close` |
| Base | `c6362d425bbb31c12ac356356e74153526c04209` |
| Date | 2026-12-24 |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Contract bytes | 85367 |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Worktree AGENTS digest | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/153` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0048/record.md` |

## One: governing words and contract

Ruan directed this piece through Buffy with the green check. Clause 16 governs this piece.

"Every Owner-directed body of work must become a real, evidence-backed devkit ticket before implementation begins."

Clause 17 lists the required ticket fields.

The contract read held at the byte count in the field table. Its digest matched the field table. The office `AGENTS.md` read held in full through the door.

## Two: scope and method

The door `issue` verb creates an issue. Add a signed `issue close` verb with honest close behavior.

The route reads the issue and validates inputs and proof. It writes the close, posts a comment, and reads the issue back.

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0048`, `systems_orchestration_manager` |
| 2. Originating decision | Ruan message of 2026-12-24 through Buffy. |
| 3. Governing contract | Revision 1.2, `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add signed `issue close` with honest comment, already-closed, reason, duplicate-id and readback behavior. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools (a) | read, list, search, hash, write, replace, rename, prove-write |
| 6. Permitted tools (b) | record, run, issue, ticket, envelope, commit, push, stream |
| 6. Permitted tools (c) | lifestream, script, gate, worktree, remove, drift, server, merge, gh, git |
| 7. Source material | Contract, office `AGENTS.md`, language register, T-RUAN-0047 record, door source, issue `#145`. |
| 8. Dependencies | Door source, keys, GitHub token, curl, gh, cargo, stream gate runner, Debian host. |
| 9. Expected changes | Source, selftest rows, ticket, record, evidence, gate result, commit, push and pull request. |
| 10. Acceptance criteria | Route holds, selftest holds, real check recorded, gate passes, lifestream row lands, branch pushes and PR opens. |
| 11. Tests and probes | Selftest rows cover every listed close case. One real live issue pair. |
| 12. Evidence requirements | Selftest log, real issue digests, final state and comment count, gate result, stream log, commit and PR URL. |
| 13. External side effects | One T-RUAN-0048 issue, one probe issue, branch commit and push, pull request, one lifestream row. |
| 14. Human approvals | Ruan instruction of 2026-12-24. |
| 15. Delegation | None. |
| 16. Risks | Reason limits, duplicate id lookup, token absence, door swap window, prose hook path rules. |
| 17. Completion and refusal | Complete when route holds, selftest passes, real check recorded, gate passes, branch pushes and PR opens. |

## Four: route contract

| Item | Value |
| --- | --- |
| Route | issue close --repo owner/name --number n --reason completed or `not_planned` or duplicate --ticket id --proof envelope |
| Comment flags | `--comment <text>` or `--comment-file <path in the worktree>` |
| Duplicate flag | `--duplicate-of <numeric database id>` |
| Claim | issue-close with repo, number, reason, duplicate id, comment digest and ticket |
| Refusals | `issue-close-repo-invalid`, `issue-close-number-invalid`, `issue-close-reason-invalid`, `issue-close-comment-empty`, `issue-close-comment-ambiguous`, `issue-close-comment-file-invalid`, `issue-close-token-absent`, `issue-close-duplicate-id-invalid`, `issue-close-duplicate-lookup-failed`, `issue-close-reason-unchanged`, `issue-close-write-failed`, `issue-close-comment-failed`, `issue-close-readback-mismatch`, `issue-close-actor-unresolved`, `issue-close-issue-read-failed` |
| Comment file types | `.md` and `.log` only |

The route reports an already closed issue with held true and already closed true.

It states whether a comment posted and gives the URL when one posted.

A closed issue with a different reason returns `issue-close-reason-unchanged`. The answer names the current reason.

Duplicate lookup checks the numeric REST database id. A bad value returns `issue-close-duplicate-id-invalid`.

Readback requires state and state reason to match. A mismatch returns `issue-close-readback-mismatch` and fails.

The route accepts only `.md` and `.log` comment files.

## Five: result

Implemented. The route sits in `orchestration-devkit/src/verbs.rs` and dispatches from `orchestration-devkit/src/main.rs`.

The unknown-subcommand answer now includes `issue close`. The full selftest passed with exit zero.

The family prose writers ran on this ticket, the record and the close message. The pinned gate runs through a foreground door stream.

| Result item | Value |
| --- | --- |
| Selftest | `--only issue-close` 8/8 held, full 446/446 held, exit 0 |
| Selftest log | `probes/T-RUAN-0048/evidence/t48-selftest.log`, 60324 bytes, `blake3:23318d07820e8028a92a233e1621441c2008c6825b9ae2b6062827f3d87f2741` |
| Candidate marker | `lives/ruan/build/t48-candidate-marker.json`, `blake3:723197fc2ce98780e12b65454a514038e2fb137321fe0f3eb13ded2e38676baf` |
| Live candidate digest | `blake3:e72538e646ee082fe26ba67e10e048ef6ba953853e29ee0585a8f5162406bf5b` |
| Source digest | `blake3:5c426bb36b805fe0047e50ebfa2faa21c21fd984a68094e8e46a4bb0d287731c` |
| Probe issue | `#155`, opened through the door `issue` route |
| Close answer | `held: true`, `already_closed: true`, `comment_posted: true`, comment id `8031723133`, state `closed`, state reason `completed`, actor `alacripose` |
| Close answer log | `probes/T-RUAN-0048/evidence/t48-probe-close.log`, 890 bytes, `blake3:42b6c701ead306685c43a608a165d99bbba2d223229b083189c37423cf2ddc0a` |
| Double invocation | Two identical comments posted, ids `8031722388` and `8031723133` |
| Close again answer | `held: true`, `already_closed: true`, `comment_posted: false`, `comment_requested: false`, `comment_id: null`, `comment_url: null`, state `closed`, state reason `completed`, actor `alacripose` |
| Close again log | `probes/T-RUAN-0048/evidence/t48-probe-close-again.log`, 727 bytes, `blake3:9b25d6cfb499b3f10fd2e3f7c1a00a00f085f6e28dbe818ba6188fd07ef50b60` |
| Issue readback | `gh issue view 155`: state `CLOSED`, stateReason `COMPLETED`, comments 2, `probes/T-RUAN-0048/evidence/t48-probe-view.log`, `blake3:cf38f621468a59698e80563aa273f8c822a2503e2101a6c2b6c320faa7f13a28` |
| Gate result | `probes/T-RUAN-0048/gate/gate-result.log` |
| Gate call | `probes/T-RUAN-0048/evidence/t48-gate-call.log` |
| Stream log | `lives/ruan/build/t48-stream.log` |
| Breach rows | `probes/T-RUAN-0048/evidence/t48-breaches.log` holds four rows. `probes/T-RUAN-0048/evidence/t48-breaches-extra.log` holds the fifth row, `shell-temp-write`, `blake3:9ce672a4942d592937d508e8253c595a54f3fa9889e661a1104461505d5b3ac0`. |

The record holds the full evidence table and the breach rows.
