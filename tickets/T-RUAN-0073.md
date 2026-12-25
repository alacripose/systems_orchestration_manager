# T-RUAN-0073 Door issue-comment write-ahead claim and fresh-process duplicate proof

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0073`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25, second piece. Commit receipts and store, update runbook, prove fresh-process refusal, and add the write-ahead claim. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Make `issue-comment` claim the body digest before the post. Copy the earlier receipts and store into W57. Update the runbook to the newest candidate, prove fresh duplicate refusal, and note the unsourced number. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, and the shared candidate target directory |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `replace`, `envelope`, `script`, `gate`, `issue`, `run`, `drift`, `record`, `commit` and `push` routes. Candidate binary route proof. No GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, earlier ticket and receipts, comment store, and swap runbook |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory |
| 10. Expected changes | Add a pending store row before the post and a done mark after success. Add this ticket, probe receipts, the store, the runbook update and the commit. |
| 11. Acceptance criteria | The store keeps the body digest with the comment id and survives a fresh process. A repeat with the same body digest refuses with `issue-comment-duplicate`, and both table copies keep digest `blake3:ce615e1035b3feea6e161afc6499b32d9774692aaba7c991ccda2ae4bee19f25`. The runbook names the newest candidate and says routes move it. |
| 12. Tests and probes | Build the candidate with the small Rust profile. Read the store back and run the same body in a fresh process. Capture the refusal, gate the tickets and runbook, then commit and push. |
| 13. Evidence requirements | Keep source digests, build result, candidate digest, marker, store readback and fresh refusal. Keep runbook gate, commit, push and Lifestream receipts. |
| 14. External side effects | One branch commit and push on `ruan/t-ruan-0057-llvm-install`. One GitHub issue through the door issue route. A repeat call only with no new GitHub comment and no live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. The candidate digest moves as routes land. The GitHub token stays out of output and files. |
| 18. Completion and refusal conditions | Complete when the store and receipts land. Complete when the fresh process refuses by name. Stop on any failed gate. |

## One: docket

The issue-comment route records a body digest in the store after a successful post. A crash between the post and the store write leaves no record. A retry could then post a second comment.

This ticket changes the route to record a pending claim before the post. A successful post marks that row done. A repeat call sees the pending or done row and refuses with `issue-comment-duplicate`.

The branch also carries the earlier receipts and the comment store. The runbook names the newest candidate and explains how the candidate moves.

## Two: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/verbs.rs` | Add the write-ahead claim and done mark to the issue comment verb. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | Name the newest candidate and explain that the candidate moves. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/github/issue-comments.json` | Carry the durable comment store on the branch. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0072/` | Carry the earlier commit and push receipts. |
| `tickets/T-RUAN-0072.md` | Add one line for the unsourced number. |
| `probes/T-RUAN-0073/` | Build, store readback, fresh refusal, gate, commit and push receipts. |
| `tickets/T-RUAN-0073.md` | Office copy of this ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0073.md` | Branch copy of this ticket. |

## Three: route shape

The route takes `--repo`, `--issue`, `--body`, `--ticket` and `--proof`. The route writes a pending row with the repo, issue and body digest before the HTTP POST. It marks that row done with the comment id and URL after the post returns a comment.

A duplicate row in either state refuses with `issue-comment-duplicate`. A failed post leaves the pending claim in the store, so a later call does not post again.

## Four: results

The issue-comment route now records a pending body digest row before the HTTP post. A successful post marks that row done with the comment id and URL. Source `verbs.rs` digest is `blake3:d5f0fe0a380a9369afde6f39038e2acf1c3b5048d06bdbd6b1654baf113bf271`.

The small Rust profile build held with exit zero. The newest candidate digest is `blake3:ea11877ba61720d5c10f02031d89e11e5c562b1111cc94774a5b4180f26dd4f5`. Fresh marker digest `blake3:cd855271d6fe67aa1c38894726f995a7061fd3d5e199cb03578b6d3f05a3a66c` sits in the probe folder.

The runbook now names the newest candidate and says the candidate moves as routes land. Its digest is `blake3:13757f3a46e4b5973d518fa077e3318fe8aae3eb69d7b6c0fa69af3e10beb7ca`. Both office and branch copies match.

The store readback digest is `blake3:240c66dda6e04cef28a74b246dbb2677b2b2622c064f3fecb86c5ad6bafe5ca0`. A fresh process ran the same body and refused with `issue-comment-duplicate` and the existing comment id. The refusal receipt `fresh-process-refusal.json` sits in the probe folder with digest `blake3:cb3b4c450ba336b180b78ad6240775be3c201863fc7ea119e0c2a6872fc9086e`.

The store digest stayed identical after the fresh refusal. The refused call posted nothing, and the store still carries one entry. The earlier ticket now names the unsourced number in its clause table.

The door issue route opened the GitHub ticket for this piece with receipt digest `blake3:e3340a812c836da13432df8f4675b12f48587848d8e153b498d547bc5d6b8eaf`. Both Lifestream check-in attempts refused with `lifestream-not-answering`. Their refusal receipts sit in the probe folder with digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149`.