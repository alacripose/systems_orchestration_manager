# T-RUAN-0074 Crash-survivable issue-comment claim and route self-check

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0074`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25, third piece. Add claim time and claim token to the pending row. Add the route self-check and post closing comments on issues 173 and 174. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Make the write-ahead claim survive a crash with `claimed_at` and `claim_token`. Add an `issue-comment-check` route self-check against a throwaway store. Copy the earlier results into W57 and post closing lines on issues 173 and 174. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office` and the shared candidate target directory |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `replace`, `envelope`, `script` and `gate` routes. Door `issue-comment`, `run`, `drift`, `record`, `commit` and `push` routes. Candidate binary route proof with no GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, earlier ticket and receipts, comment store, and swap runbook |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory. The GitHub token sits in the office secret folder. |
| 10. Expected changes | Add `claimed_at` and `claim_token` to the pending row and keep both on the done row. Add the `issue-comment-check` route and its dispatch entries. Copy the earlier receipts and store into W57 and post two closing comments. |
| 11. Acceptance criteria | Pending rows carry `claimed_at` as RFC 3339 with a Z and a `claim_token`. Done rows keep both fields, and a repeat refuses with `issue-comment-duplicate` while the claim stays pending. Both program table copies stay unchanged. |
| 12. Tests and probes | Build the candidate with the small Rust profile. Run the route self-check against a throwaway store. Prove the pending refusal and the done token in readbacks. |
| 13. Evidence requirements | Keep source digests, build result, candidate digest and marker. Keep self-check receipts, store readback and closing comment receipts. Keep gate, commit, push and Lifestream receipts. |
| 14. External side effects | One branch commit and push on `ruan/t-ruan-0057-llvm-install`. Two closing comments on issues 173 and 174 through the door `issue-comment` route. Gate the prose first, then commit and push. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. The candidate digest moves as routes land. The GitHub token stays out of output and files. |
| 18. Completion and refusal conditions | Complete when the self-check, closing comments and receipts land. Stop on any failed gate. |

## One: docket

The pending store row now carries the body digest and a status. A crash after that write leaves no claim time or token to check. This ticket adds both fields to the pending row.

`claimed_at` holds the UTC time in the RFC timestamp form with a Z suffix. `claim_token` holds a value that the same process writes. The done row carries that same token and keeps `claimed_at`.

The route self-check writes a pending row into a throwaway store and stops. It reads the store back and proves three facts. The row stays pending, its claim time parses, and a repeat refuses by name.

Then the self-check completes the claim and checks the done row. The done row carries the same token and unchanged claim time.

## Two: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/verbs.rs` | Add `claimed_at` and `claim_token` to the pending row and the done mark. Add the `issue-comment-check` route logic. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Add the `issue-comment-check` dispatch arm and both verb list entries. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | Name the newest candidate and keep earlier candidates listed as superseded. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0073/` | Carry the earlier commit and push result copies. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/github/issue-comments.json` | Carry the store with the two closing comment rows. |
| `probes/T-RUAN-0074/` | Build, self-check, closing comment, gate, commit and push receipts. |
| `tickets/T-RUAN-0074.md` | Office copy of this ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0074.md` | Branch copy of this ticket. |

## Three: route shape

A pending row carries `status`, `claimed_at`, `claim_token`, `repo`, `issue`, `body_digest` and `ticket`. The route writes `claimed_at` as the UTC time with a Z suffix. The route makes `claim_token` from the body digest, ticket, time and process id.

The done mark finds the pending row by `claim_token` and refuses an invalid claim time. It adds the comment id and URL and keeps `claimed_at`.

The route self-check runs the claim half against a throwaway store and reads it back. It refuses a repeat while the claim stays pending. Then it marks the claim done and checks the token.

Every store write in the self-check goes through the door. The throwaway store lives under the probe folder and never replaces the real store.

## Four: results

The pending row now carries `claimed_at` with a Z suffix and a `claim_token` from the same process. The done mark finds that row by `claim_token`, keeps `claimed_at`, and adds the comment id and URL. Source `verbs.rs` digest is `blake3:d0fcb0bcaf3ba98b9615d2df5c96157f856981cdf5c3cc7a08e29a8b9ac72147` and `main.rs` digest is `blake3:b5067e81aed1a5225ff150de743d471e71b6fca8e64dea06a98e8faeede92430`.

The small Rust profile build held with exit zero, and the build receipt digest is `blake3:8f6310c83c3d9e89042dfbb115c3c9e71b4837f5c3d9c8c2193d112ce4f677b4`. The newest candidate digest is `blake3:7a5188716ff5ef1df2f5b418a5b8cf63b5a306cbafe0d4d747a12b1236569001`. Marker digest `blake3:8fb61afb6f60ae6bc4f77fc0923780648c5a6b97488d8cfcce0f5e70928d4ce7` sits in the probe folder.

The route self-check ran the claim half in one process against a throwaway store. It stopped at the pending row.

A door readback showed `status` pending and a parseable `claimed_at`. A fresh process ran the same body through `issue-comment` and refused with `issue-comment-duplicate` while the row stayed pending.

Then the verify step proved the pending row, the claim time parse and the named refusal. The complete step proved the done row carries the same `claim_token` and keeps `claimed_at`. The single-process `all` run repeated the same checks.

The candidate posted one closing line on each of the two open issues. Both receipts sit in the probe folder, and the store now holds three done rows.

The runbook now names the newest candidate digest and keeps the earlier candidates listed. Both office and branch copies match at digest `blake3:556ba76793317202da478a88f919b383016e5b6fb5c548cec6863612fea84a8b`.

The branch copies of the earlier ticket commit and push results now sit in W57. Their digests are `blake3:bf23950005b44b9e80f01cbf344f2dd74ce95a4b7d95d9a4766f8a86e96d301d` and `blake3:f5fc5afefcc07eadcff68108a3b2a844f2c4501baeaeb2dc29a735823983eef0`. Both Lifestream check-in attempts refused with `lifestream-not-answering`.

A bad splice briefly emptied `main.rs` and `verbs.rs`. Door remove and restore receipts record the repair. The final digests cover the rebuilt source.

The ticket, comment bodies and runbook pass the pinned gate with zero findings.

| Receipt item | Value |
| --- | --- |
| Issue 173 comment | id `8063288749`, claim token `claim-f8a2e2bdff15e36e2f0bcc8a925a4436`, claimed at `2026-12-25T10:17:26Z`, receipt digest `blake3:000276cec14ca23fcc2a6d72f695be2d009ae7920954a28c65a3de0c12998518` |
| Issue 174 comment | id `8063289073`, claim token `claim-5553e94cc304a1266dda787ff22e0c04`, claimed at `2026-12-25T10:17:27Z`, receipt digest `blake3:61ce39696430d7d50e8a8fb7d99f594dff36d0042326d1a9c36c42baf40be6b9` |
| Self-check claim | `probes/T-RUAN-0074/receipt-claim.json`, digest `blake3:beb99c4a89695a55313ad46fcce8cab995c38abdb5e8ca4f366821975913c400` |
| Self-check duplicate refusal | `probes/T-RUAN-0074/receipt-duplicate.json`, digest `blake3:e919439b8e2be285577cca87baccdfec2a71beb529e0e0c1a0d70a7ad2e043fa` |
| Self-check verify | `probes/T-RUAN-0074/receipt-verify.json`, digest `blake3:fa03e6d4a862a972aab890062dedfbd33723427b2f72d3a517528a3be769d62a` |
| Self-check complete | `probes/T-RUAN-0074/receipt-complete.json`, digest `blake3:abd00c6a8e74f4924affdc9860e3aab4fd0958b9a3844b6915390ef400327b46` |
| Self-check all | `probes/T-RUAN-0074/receipt-all.json`, digest `blake3:fe04ad14f7cba8adf2af46c41f8d309a7468b2f219bf82ecd222c2cc15b5fb0b` |
| Pending store readback | `probes/T-RUAN-0074/receipt-store-pending.json`, digest `blake3:d385a3b3e8ae491c6cb923fee55f2ad5fccf35a05cb506790e6259c1bfa0a802` |
| Store after duplicate | `probes/T-RUAN-0074/receipt-store-after-duplicate.json`, digest `blake3:d385a3b3e8ae491c6cb923fee55f2ad5fccf35a05cb506790e6259c1bfa0a802` |
| Done store readback | `probes/T-RUAN-0074/receipt-store-done.json`, digest `blake3:29077ae437ee5115ed197400c035449fb4f98b24f70913748edc1cf8864a5103` |
| Store after comments | `probes/github/issue-comments.json`, digest `blake3:aa9a2ddc6b194f436dfec6cbc078866b51b5f8f41afe27797aa56fb92ad199b0` |
| Closing comment gate | `probes/T-RUAN-0074/gate-comment-bodies.json`, digest `blake3:1cc2506436f5789c24276d5782a2ec7c42a8c02095949f5e23157cfb918e2f9d` |
| Lifestream refusal | `probes/T-RUAN-0074/checkin-lifestream-marlowe-refusal.json`, digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |
