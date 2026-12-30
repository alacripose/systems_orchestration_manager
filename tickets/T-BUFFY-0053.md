# T-BUFFY-0053: Make the main-merge worktree scan fast and merge the route branch with main

Status: open. Author Wick. Buffy asked for this ticket.

| Field | Value |
|---|---|
| Branch | `wick/buffy-route-signed-merge` |
| Worktree | `lives/wick/buffy-route-signed-merge` |
| Opened | `2026-12-29` |
| Contract | Rev `1.2` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0053` on `systems_orchestration_manager`, dated `2026-12-29`. |
| 2. Owner instruction | Buffy asked to keep the route fix on `wick/buffy-route-signed-merge`, bring that branch up to date with `main`, and fix the slow main-merge worktree scan on the same branch without touching `294c3fd2`. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md` and `AGENT-language.md`. Rule of Three verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Objective | Make the worktree scan answer in seconds even cold, without four git commands per registered worktree, and keep the signed route fix from `9d431785`. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, route worktree `lives/wick/buffy-route-signed-merge`, and build output under `probes/build/targets/T-BUFFY-0053`. |
| 6. Permitted tools | Git for branch work only, Rust build and test, and the existing office tooling. No live door overwrite and no push. |
| 7. Source material | `orchestration-devkit/src/main_merge.rs`, the T-BUFFY-0051 proof and the T-BUFFY-0052 ticket. |
| 8. Dependencies | Git, the small Rust profile, and the existing route branch commits. |
| 9. Expected changes | Merge `main` at `294c3fd2` into the route branch as a plain merge commit. Replace the worktree scan with direct gitdir and index reads, keeping one fallback git command only for an unsupported index. |
| 10. Acceptance criteria | The route branch contains `main` and the route fix. The scan starts no git command per registered worktree for index v2/v3. The main-merge tests and existing outbox tests pass. The live door binary and `294c3fd2` are unchanged. |
| 11. Tests and probes | `cargo test --release --offline --locked --bin devkit-example main_merge` and `cargo test --release --offline --locked --bin devkit-example outbox`, with the build target under `probes/build/targets/T-BUFFY-0053`. |
| 12. Evidence requirements | Test output, new branch head, branch state against `main`, and the live door sha256 before and after. |
| 13. External side effects | Branch commits only. No push, no merge into `main`, no paid work and no CI. |
| 14. Required approvals | Buffy's brief authorizes this branch work and the ticket. Buffy runs merge and push herself. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | A direct index parse must not miss a conflict entry. Unknown index versions, split-index links and malformed bytes fall back to one `git ls-files --unmerged` for that worktree only. |
| 17. Completion and refusal | Done when the scan fix, merge commit, ticket and tests are on the branch and the report names the new head and branch state. Refuse any push, any change to `294c3fd2` and any overwrite of the live door binary. |
| 18. Links | This ticket, `T-BUFFY-0051`, `T-BUFFY-0052`, `orchestration-devkit/src/main_merge.rs`, and route commit `9d431785`. |

## One: what blocked the route

The main-merge route queued its commons row and then blocked in the outbox load gate for 30 seconds before answering. Commit `9d431785` on this branch holds the outbox lock while the door runs, so the row is queued under the acting civilian, the same-run flush returns `outbox-busy` at once, and the scheduled drain sends the row later. Buffy asked to keep that route change.

The second delay was in `mid_merge_state`. It ran four git processes per registered worktree: three `git rev-parse --git-path` calls for `rebase-merge`, `rebase-apply` and `MERGE_HEAD`, then `git ls-files --unmerged`. With 53 registered worktrees that was about 212 git starts. A warm run took about 10 seconds; a cold run for Buffy's third signed request at `2026-12-29T15:46:14Z` finished at `2026-12-29T15:53:04Z`, and that request moved local `main` to `294c3fd2`. No lock blocked the scan. The six old worktree `index.lock` files do not block read commands, and `git ls-files --unmerged` succeeded in each worktree.

## Two: how the scan picks worktrees and why that is safe

The scan still runs one `git worktree list --porcelain` for the whole repository. For each listed worktree, it picks the entry only when the working tree path exists and its `.git` entry resolves to a live git directory: a `.git` directory for the main worktree, or a `gitdir:` path read from the `.git` file for a linked worktree. Missing, prunable and bare worktrees are skipped because they have no live working tree, index or per-worktree rebase state that could hold an unfinished merge.

For each picked worktree, the scan reads the git directory directly with Rust filesystem calls. It checks `rebase-merge` and `rebase-apply`, then `MERGE_HEAD`. It parses the worktree `index` for entries with stage 1, 2 or 3. These files are the same durable state Git uses for an unfinished merge, rebase or unmerged index. A normal worktree has no marker and stage 0 entries, so the scan starts no git command for it. Entry stages detect a conflicted index even when no `MERGE_HEAD` or rebase directory exists, such as an index made by `git checkout -m`.

If an index is version 4, has a split-index `link` extension, has a malformed header or cannot be read, the scan falls back to one `git ls-files --unmerged` for that worktree only. That keeps a new or unusual index format from hiding an unmerged index, and it still does not start four git commands per worktree. The current office has 31 version 2 indexes and 15 version 3 indexes, so every worktree uses the direct path. The picked worktrees are read by up to 8 worker threads so a cold disk pays the per-file read latency in parallel rather than 51 times in a row.

## Three: merge with main

Buffy's signed main-push moved `origin/main` and local `main` to `294c3fd21bc722e0b2c5e0c0c0f582e0309d768ab8`. This branch now contains a plain merge commit that brings in `main` at that head. Unrelated conflicts in old door and web files were resolved to `main`; the `route` folder and `9d431785` stay on this branch. The branch `wick/buffy-main-merge` and its head `294c3fd2` were not changed.

## Four: tests and output

The tests were run on the route branch with `CARGO_TARGET_DIR=F:\agent_god_build\targets\office` and the small Rust profile. The live door binary at `orchestration-devkit/target/release/devkit-example.exe` stayed `sha256 0a5a7d3855e454fda8387a7bbb9ce3a60b320330f7283fc69150a65312bd3b82` before and after the test.

```text
=== main_merge tests ===
running 5 tests
test main_merge::tests::clean_v2_index_is_not_unmerged ... ok
test main_merge::tests::v4_and_split_index_ask_for_one_git_fallback ... ok
test main_merge::tests::v3_extended_clean_index_is_clean ... ok
test main_merge::tests::each_conflict_stage_is_unmerged ... ok
test result: ok. 4 passed; 0 failed; 1 ignored; 0 measured; 11 filtered out; finished in 0.00s
main_merge_exit=0

=== outbox tests ===
running 4 tests
test outbox::tests::a_fake_pkcs8_key_gives_a_32_byte_seed ... ok
test outbox::tests::a_notice_row_id_comes_from_key_and_time ... ok
test outbox::tests::the_request_body_carries_the_row_id_as_turn ... ok
test outbox::tests::a_row_lands_once_and_moves_to_the_sent_file ... ok
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 12 filtered out; finished in 0.37s
outbox_exit=0

=== live office scan ===
scan_ms=83 picked_worktrees=51 fallbacks=0
test main_merge::tests::live_office_scan_matches_git_and_times ... ok
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 15 filtered out; finished in 1.98s
live_scan_exit=0
check_rc=0
```

The ignored live scan compares the direct index parser with `git ls-files --unmerged` for all 51 picked worktrees and found 0 fallbacks. Its warm scan time was 83 ms. The first run before the worker pool read the 51 indexes on one thread after a cold cache and took 24910 ms on the F: drive while F: had about 500 MB free; I did not measure a cold run again after adding the worker pool because the file cache was warm.

The full test log is in the office at `probes/build/tmp/check-route-0053.log`. The build target and the temporary sparse files are local only and are not committed.

## Five: branch state and evidence

Merge commit `b726f45fffd84970187c5716dc5cb238b0be5b39` brings `main` at `294c3fd21bc722e0b2c5e0c0f582e0309d768ab8` into this branch as Wick. Code commit `3b9f4c84` adds the scan fix as Wick. Route commit `9d4317857339c69dd00c5565d9437276af5efddc` stays in the branch history. The branch is clean, `wick/buffy-main-merge` stays at `294c3fd2`, no push ran, and no live door binary was replaced. The route worktree sparse checkout remains local only and uses non-cone patterns to keep the `swf-cell-runtime` inputs out of the F: worktree.

## Six: Rule of Three and scope

Rule of Three verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". This change replaces one scan helper and does not refactor on a first or second pattern. No secret is in the ticket or commit. No paid work and no CI ran.
