# T-RUAN-0070 Repo selector on the door worktree route

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0070`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Add a repo selector to the door worktree route. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Add a required-value `--repo <name>` flag to `worktree --add`. Resolve a declared project through `orchestration-devkit/scope/projects.json`. Refuse an unknown or absent repo by name and report the repo and branch head. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, and the declared project `testport1` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope`, `script`, `gate`, `run`, `record`, `commit` and `push` routes. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | `tickets/T-HESPER-0004.md`, the W57 `orchestration-devkit/src/main.rs` worktree route, and `orchestration-devkit/scope/projects.json` |
| 9. Dependencies | The scope file, release keys, prose writer, pinned gate, and shared candidate target directory at `F:/agent_god_build/targets/office`. |
| 10. Expected changes | Add `--repo` parsing, repo resolution, repo and head fields, and usage text in `main.rs`. Add this ticket, probe receipts, the `tickets/T-HESPER-0004.md` update, the `tickets/T-SABLE-0051.md` note, and authority rows. |
| 11. Acceptance criteria | One `--add` with `--repo testport1` creates a fresh branch worktree and reports `repo`, `repo_root` and `head`. One `--add` with an unknown repo refuses with `worktree-repo-unknown`. `worktree --remove` stays unchanged. |
| 12. Tests and probes | Run the candidate for `testport1` and for an unknown repo. Check route usage and save build and refusal receipts. |
| 13. Evidence requirements | Keep the ticket digest, source digests, build result, both route receipts and candidate digest. Keep the live door digest, gate receipt, commit result, push result and authority row digests. |
| 14. External side effects | One branch commit and push on `ruan/t-ruan-0057-llvm-install`. One worktree under office `lives/` from the declared repo `testport1`. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides any live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The declared `testport1` root is on `C:` and the route reaches it only through the door. The live door stays at `blake3:d96e3afe`. The five leftover `hesper/t0100-*` branches stay untouched. |
| 18. Completion and refusal conditions | Complete when both `--add` proofs hold and the ticket, issue note, commit and push land. Stop on any refusal or failed gate. |

## One: docket

The worktree route always checks out the office repo. It ignores a ticket suffix such as `@testport1`. Hesper's first Blood slice therefore failed while the route checked out the office repo.

This ticket gives `--add` one explicit repo flag. The flag takes the declared project name. The route resolves that name through `scope/projects.json`.

The route refuses an unknown name with `worktree-repo-unknown`. A missing root or missing `.git` refuses with `worktree-repo-absent`. The route keeps office repo behavior when the flag is absent.

## Two: route shape

`worktree --add <path> --branch <name> --base <ref> [--repo <name>] --ticket <id>`.

A held add answers with `held`, `worktree`, `branch`, `base`, `repo`, `repo_root` and `head`. It also answers with `excludes`, `excluded_count`, `steps`, `cleanup`, `refusal`, `detail` and `ticket`.

The `repo` field names the repository checked out. The `repo_root` field names its root. The `head` field carries the branch head after the checkout.

## Three: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Add `--repo`, repo resolution, repo and head fields, and usage text. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0070.md` | This ticket. |
| `tickets/T-RUAN-0070.md` | Office copy of this ticket. |
| `probes/T-RUAN-0070/` | Build, proof, gate and refusal receipts. |
| `tickets/T-HESPER-0004.md` | Record that the repo selector landed and what still refuses. |
| `tickets/T-SABLE-0051.md` | Note that Sable's branch copy follows when a route lands. |

## Four: live door

The live door binary stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala says otherwise. This ticket reports the candidate digest and leaves the swap to Ala.

## Five: what landed, 2026-12-25

The route adds `--repo <name>` to `worktree --add` and resolves the name in `orchestration-devkit/scope/projects.json`. An unknown name refuses with `worktree-repo-unknown`, and a missing root or `.git` refuses with `worktree-repo-absent`. Every add reports `repo`, `repo_root` and `head`.

Source digest before the commit: `blake3:1b8f84d09e01850aa73a849ef3fb0ed2573cce77532e1c5fe3d059bc7b56fd38`.

Candidate build: `held: true`, exit 0, binary digest `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec`. Candidate marker digest: `blake3:7a052f9aff3fdd6510804cd66bf0b79e946effe7637914bce1c495ccfdb949d4`.

Proof receipts: `probes/T-RUAN-0070/worktree-add-testport1.json` (`blake3:2bf10ad2f553bf3257b260f6f555da22cf6f3ee2a8204f3d364f1996d4ed9af5`) and `probes/T-RUAN-0070/worktree-add-unknown-repo.json` (`blake3:dcb6783080d5586362afd5dd7f81ee43d4e2d5c1a9378378f98e9814e14e26dc`).

Hesper's ticket now carries the repo selector result. Its digest is `blake3:68dd395295800613ef9147bd2eb4c6a9b46583ff656dbebc1ce39730d134c757`.

Sable's ticket now carries the branch-copy note. Its digest is `blake3:a6d5f2861c7836bc3eca9887a6a322b765d05f5128cb211291b97ca76c62e31a`.

The live door digest stays `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`.

The authority log records the earlier shell reads of app data as rows under `logs/authority/`. It holds breach and collision row pairs.

The pinned gate passed with zero findings. The `gate-prose.json` file holds its receipt.

## Six: issue, candidate selftest and swap runbook, 2026-12-25

The GitHub issue is #171 at `https://github.com/alacripose/systems_orchestration_manager/issues/171`. The door issue route returned it with `held` true and `number` 171. The door read of `issue-result.json` returned the same number.

The issue body is `issue-body.md` with digest `blake3:7c3dfe5fcb45acc16df89a5e056119336b70bd3c17b8ef932625c3676c52cf50`. The writer left it unchanged. The pinned gate passed with zero findings, and `gate-issue.json` holds the receipt.

The candidate build `febe7794` passed the full office-root selftest at `341/341 held`, exit 0. The receipt is `selftest-candidate-febe7794.json` with digest `blake3:09712f7c3f3e1aae4117163b66545a19b93dd57a11479a6cedefa5838fd3f134`. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`.

The swap runbook copies now carry digest `blake3:14b20663596abcb2daa027f0b26fedd16555bc7ad2d9570399d174d6e7953f24`. The runbook names `blake3:febe7794860a42924b844af5e7905b5f5802eabb46dcf96b07fd9a2b11a8d0ec` as the build to install when Ala gives the word. It lists the candidate marker at `candidate-marker.json` with digest `blake3:7a052f9aff3fdd6510804cd66bf0b79e946effe7637914bce1c495ccfdb949d4`.

The runbook marks the earlier candidate `b1c2f02f` as superseded and keeps rollback at `d96e3afe`. The live swap and the read-only app store copy on `C:` both still wait on Ala.

One earlier commit, `6ff12c08ae789c50c5b27adf502b568c3f6d5a2a`, has a malformed message. The message text is `door-held true exit 0 refusal null writer {"changed":false,"before":128,"after":128}`. Shell capture put writer output into the message text.

The door has no `git-commit-amend` route, and `run --program git` refused with `run-script-subcommand-refused`. That commit stays in history, and the follow-up commit `40682f21f7efef8f2bfe305c7364071120749f44` carries the corrected ticket and gate receipt. I added no amend route in this piece.

The first issue call passed a proof file path and refused with `envelope-malformed`. The retry passed the signed envelope value and held.

The Lifestream check-ins to Marlowe and Oriel refused with `lifestream-not-answering`. The receipts are `checkin-lifestream-marlowe-refusal-second.json` and `checkin-lifestream-oriel-refusal-second.json`, both with digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149`.
