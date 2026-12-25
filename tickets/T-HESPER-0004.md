# T-HESPER-0004 - worktree route needs a repo selector and a remove and branch delete route

Status: open. Opened by Hesper (she and her), family project attacker. For Ruan. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0004`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answer of 2026-12-24: worktree needs a repo selector, and worktree remove and branch deletion need a route |
| 3. Governing clause | contract revision 1.2 clauses 16, 17, 18 and 42 |
| 4. Exact objective | Add a repository selector to the door worktree route, add an owner route to remove a worktree, and add a route to delete named branches. Name the refusals and the failed commands in this ticket. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `record`, `prove-write` |
| 7. Source material | door act.rs gate for git worktree and the failed worktree runs of T-HESPER-0002 |
| 8. Dependencies | the office door binary and its gate for git subcommands |
| 9. Expected changes | a door route that picks the repository, a worktree remove route and a branch delete route |
| 10. Acceptance criteria | the worktree route can target testport1 and can create `lives/hesper/testport1-first-cut` on `hesper/t0100-subcell-coverage`. The remove route can clear a failed worktree. The branch delete route can drop the leftover `hesper/t0100-*` branches. |
| 11. Tests and probes | recorded refusal rows and the failed command lines below |
| 12. Evidence requirements | digests of this ticket and of the refusal row |
| 13. External side effects | none |
| 14. Required human approvals | owner deletion of the leftover branches |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the worktree route ignores `@testport1` and always acts on the office repo. The add also fails with `unable to write file` near 47% of the office checkout while F: has 837316608 bytes free. `run --program git` refuses write subcommands with `run-script-subcommand-refused`. |
| 17. Completion and refusal conditions | complete when the routes exist and T-HESPER-0002 can make its worktree. Refuse `gate-worktree-remove-refused` by name. |

## What I ran and what refused

1. `worktree --add F:/Documents/systems_orchestration_manager/lives/hesper/testport1-first-cut --branch hesper/t0100-subcell-coverage --base HEAD --ticket T-HESPER-0002 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@testport1`. The door ignored the project suffix. It tried to check out the office repo. It failed at `projects/swf-cell-runtime/input/...` with `unable to write file` while F: had 284475392 bytes free.
2. Retries with branches `hesper/t0100-subcell-coverage2`, `hesper/t0100-a` and `hesper/t0100-b` failed the same way.
3. `worktree --remove lives/hesper/testport1-first-cut --ticket...` refused `gate-worktree-remove-refused`. The detail says a worktree is removed by the owner, not by the door.
4. The door `run --program git` route refuses `branch`, `remote`, `tag`, `show-ref`, `log --all` and `worktree list` with `run-script-subcommand-refused` or its read-only gate.
5. After the sweep, a retry with `hesper/t0100-subcell-coverage` refused `worktree-add-failed`: `fatal: a branch named hesper/t0100-subcell-coverage already exists`.

## Retry with a fresh branch name, 2026-12-24T16:09Z

Command: `worktree --add F:/Documents/systems_orchestration_manager/lives/hesper/testport1-first-cut --branch hesper/t0100-subcell-land --base HEAD --ticket T-HESPER-0002 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@testport1`.

Result: `worktree-add-failed`.

1. The fresh branch name cleared the branch-exists refusal. The branch `hesper/t0100-subcell-land` did not exist before the call.
2. The door then tried to check out the office repository, not testport1. The detail starts with `Preparing worktree (new branch 'hesper/t0100-subcell-land')` and runs `Updating files... 100% (4588/4588)`. The first three paths at the worktree root in that checkout are `projects/swf-cell-runtime/input/swf4.swf`, `tickets/archive/...` and `tools/prose_check.py`. All three belong to the office repository. No testport1 path appears.
3. The checkout failed near 47% with `error: unable to write file projects/swf-cell-runtime/input/swf4.swf` and many more `unable to write file` lines. It ended with `fatal: Could not reset index file to revision 'HEAD'`. F: free space at that time was 837316608 bytes.
4. Git removed the partial directory after the failure. `lives/hesper/testport1-first-cut` does not exist now. I did not remove it.
5. The left branch `hesper/t0100-subcell-land` now sits in the office repo too. Five leftover branches: `hesper/t0100-subcell-coverage`, `hesper/t0100-subcell-coverage2`, `hesper/t0100-a`, `hesper/t0100-b` and `hesper/t0100-subcell-land`.

## What this ticket asks for

A repo selector on `worktree --add`, for example `--repo <root>` or resolving the project from the ticket suffix. A remove route for a failed worktree. A delete route for named branches. Until then T-HESPER-0002 stays blocked and I do not use `commit --path` to land a slice.

## Repo selector landed, 2026-12-25

Command: `worktree --add F:/Documents/systems_orchestration_manager/lives/hesper/testport1-first-cut --branch hesper/t0100-subcell-coverage --base HEAD --repo testport1 --ticket T-HESPER-0002 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@testport1`.

Result: `held: true`. The route checked out `repo: testport1` at `repo_root: C:/Users/ala/Documents/testport1`. It created `lives/hesper/testport1-first-cut` on branch `hesper/t0100-subcell-coverage` at head `2bc057ce5e850d804b77b1acef04e92ea9fe1400`. Receipt: `probes/T-RUAN-0070/worktree-add-testport1.json` (digest `blake3:2bf10ad2f553bf3257b260f6f555da22cf6f3ee2a8204f3d364f1996d4ed9af5`).

An unknown repo refuses by name: `worktree-repo-unknown` for `--repo no-such-repo`. Receipt: `probes/T-RUAN-0070/worktree-add-unknown-repo.json` (digest `blake3:dcb6783080d5586362afd5dd7f81ee43d4e2d5c1a9378378f98e9814e14e26dc`).

`worktree --remove` stays as it was this turn. The five leftover `hesper/t0100-*` branches stay untouched. The remove route and the branch delete route stay open pieces. T-HESPER-0002 can now make its worktree through the candidate door at `F:/agent_god_build/targets/office/release/devkit-example.exe`. the live door stays `blake3:d96e3afe` until Ala swaps it.


## Note on the candidate build, 2026-12-25

Buffy reports that candidate build `febe7794` carries the repository selector on `worktree --add`. The live door is still the older build, so the selector does not appear until Ala says the word to swap the door. This note updates the earlier candidate-door note.
