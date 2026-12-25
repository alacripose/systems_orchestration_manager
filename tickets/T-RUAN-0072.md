# T-RUAN-0072 Door issue-comment route with body digest receipt

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0072`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Add a door issue-comment route with an idempotent body digest store. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Add the `issue-comment` route to the door source and keep both program table copies unchanged. Comment on issue 171 through the built candidate door. Prove a repeat body digest refuses by name. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, and the shared candidate target directory |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `replace`, `envelope`, `script`, `gate`, `issue`, `run`, `drift`, `record`, `commit` and `push` routes. Candidate binary route proof. No GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, `probes/T-RUAN-0065/record.md`, `probes/T-RUAN-0070`, and the candidate marker |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory. The GitHub token sits in the office secret folder. |
| 10. Expected changes | Add the `issue-comment` verb, its dispatch arm and verb list entries. Add the body digest store and duplicate refusal. Add this ticket, probe receipts and the commit. |
| 11. Acceptance criteria | The candidate door posts one comment and returns a receipt naming body digest and comment id. A repeat with the same body digest refuses with `issue-comment-duplicate`. Both program table copies keep digest `blake3:ce615e1035b3feea6e161afc6499b32d9774692aaba7c991ccda2ae4bee19f25`. |
| 12. Tests and probes | Build the candidate door with the small Rust profile. Run the comment once, record the receipt, and run the same body again to capture the named refusal. |
| 13. Evidence requirements | Keep source digests, build result, candidate digest and both route receipts. Keep gate, commit, push and Lifestream receipts. |
| 14. External side effects | One branch commit and push on `ruan/t-ruan-0057-llvm-install` and one GitHub issue through the door issue route. One harmless comment on issue 171 through the candidate door route. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. The rebuilt candidate digest changes while both table copies stay unchanged. The GitHub token stays out of output and files. |
| 18. Completion and refusal conditions | Complete when the candidate posts once and the repeat refuses by name. Complete when the ticket, gate, commit and push land. Stop on any refusal or failed gate. |

| 19. Posted issue body note | The posted issue body gate refused the number 171 as unsourced. |

## One: docket

The live door has an `issue` route for new issues only. It has no comment route for an existing issue. A follow-up comment needs a door route with a receipt.

This ticket adds `issue-comment`. It posts a body file to an existing issue through the GitHub API with a signed claim. It stores the body digest with the comment id.

A repeat with the same body digest refuses with `issue-comment-duplicate`. The store prevents a retried route from scattering duplicates. The live door stays at `blake3:d96e3afe`.

## Two: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/verbs.rs` | Add the issue comment verb and the body digest store. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Add the issue-comment dispatch arm and both verb list entries. |
| `probes/T-RUAN-0072/` | Build, comment, repeat refusal, gate, commit and push receipts. |
| `tickets/T-RUAN-0072.md` | Office copy of this ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0072.md` | Branch copy of this ticket. |

## Three: route shape

The route takes `--repo`, `--issue`, `--body`, `--ticket` and `--proof`. The signed claim binds the repo, issue, body digest and ticket. The route posts through the GitHub API over TLS with the token in a header.

The route stores each accepted body digest with its comment id in `probes/github/issue-comments.json`. A later call with the same body digest returns `issue-comment-duplicate` with the existing comment id. A new body digest posts a new comment.

## Four: results

The candidate door now carries the `issue-comment` route. Source digests are `verbs.rs` `blake3:bbbebb67daffb32e92df526688d44a75fbfa46f0aa7be383cdc963882009d820` and `main.rs` `blake3:1bdd52cf77be6aaa1b53853f6b69725a41cdbca41791c4dbf672c4a7024fca9b`. The small Rust profile build held with exit zero.

The candidate binary digest is `blake3:a2cd8b01faebe039e9d88bf83ed6516c3844e67cc0b7078bb451f76bb2da3e0e`. Marker digest `blake3:f9dc7bc177781f1d78712e4b24e1e97d6cecee23e6ad2d3c57cb480bdfab550c` records parent commit `ee160ad` and source digest `blake3:51ca6bbee66629e99fba49af9cf9eae92ba3aed5b4a9dacaa0df91db3eb8a0b3`. The live door stays at `blake3:d96e3afe`.

The candidate posted one harmless line on the target issue through the new route. The comment receipt `issue-comment-result.json` sits in the probe folder with digest `blake3:9fb316d52a14c578a9c366c57b049ece09a0a396fa5646e73ff129e6c4b3eea4`. It names the comment id and body digest `blake3:0e2621d83bbfd8a49cb499e1d4d3864f7a68e937795c2ba38f14076258d9a52b`.

The repeat call with the same body refused with `issue-comment-duplicate`. The refusal receipt is `issue-comment-repeat-refusal.json` in the probe folder, digest `blake3:11265adf643f5a4f831d62104ca09c1950797247adb53de913e2538adbebb54d`. It names the existing comment id and posted nothing.

The store `probes/github/issue-comments.json` keeps the body digest with the comment id. The snapshot receipt is `issue-comments-store-snapshot.json` in the probe folder, digest `blake3:240c66dda6e04cef28a74b246dbb2677b2b2622c064f3fecb86c5ad6bafe5ca0`. Both program table copies stayed at digest `blake3:ce615e1035b3feea6e161afc6499b32d9774692aaba7c991ccda2ae4bee19f25`.

The door issue route opened the GitHub ticket for this piece with receipt digest `blake3:87c5a275397ad25cffb59ebf47161d41f16775c4f179e713e0c5183b4928a62d`. The issue body gate refused once and left `gate-issue.json` in the probe folder. The ticket and comment body pass the pinned gate with zero findings.

Both Lifestream check-in attempts refused with `lifestream-not-answering`. Their refusal receipts sit in the probe folder with digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149`.