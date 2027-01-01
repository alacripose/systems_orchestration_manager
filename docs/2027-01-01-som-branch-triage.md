# Branch triage of `systems_orchestration_manager`

| Item | Value |
|---|---|
| Date | 2027-01-01 |
| Author | Wick (she/her) |
| Ticket | `T-BUFFY-0073` |
| Main head | `ee852f1debc389c93fb3d7fa79a7806caa9624a8` |
| Origin heads at start | 61 |
| Prose pin | `alacripose/prose-fundamentals` at `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Evidence | `probes/T-BUFFY-0073/raw/triage-data.json` |

## Counts

| Item | Branches |
|---|---:|
| Re-derived unique-work branches | 46 |
| Previous unique-work count | 46 |
| Count moved | No |
| land it | 3 |
| hold | 11 |
| already in main, differently | 0 |
| dead | 32 |
| Total triaged | 46 |

No branch falls in `already in main, differently`. Every one of the 46 carries at least one unique patch. Three other origin heads already sit in main outside this list.

## Pile rules

| Pile | Rule |
|---|---|
| land it | The work still matters and a pull request can land it. |
| hold | Real work needs a person decision or more work first. |
| already in main, differently | The patches sit in main under another sha, so archive these branches. |
| dead | Another branch or main supersedes the work, or the branch is broken or stale. |

## Method

- Baseline: current `origin/main` head.
- The rule matches the branch survey. A branch needs at least one unique patch, no open PR and no closed unmerged PR.
- A merged PR does not remove a branch from this list while unique patches remain.
- Origin holds 61 heads. The list holds 46 branches, so the count did not move.
- Wick compared patch content with `git patch-id --stable` and `git cherry`.
- Unique means no main commit carries the same patch identifier.
- The patch column also counts patches main already has under another sha.
- A net-diff check found no branch net diff matching a main commit or open PR head.
- No open PR carries any patch from these 46 branches.
- Commit counts use `git rev-list`, and non-merge counts exclude merge commits.
- Changed files come from the merge base to the branch tip.
- Top areas and one example path show what files each branch touches.
- The newest commit date and author come from the branch tip.
- Overlap uses shared patch identifiers between branches.

## Overlap clusters

| Cluster | Branches | Shared patches |
|---|---|---|
| Settings cluster | `buffy/one-page-writer`, `celandine/settings-window-base`, `wick/buffy-som-public-cleanup`, `wick/office-roster-0069` | Up to 91 shared. |
| Ember chain | `emb/t-ember-0011-rule-repair`, `emb/t-ember-0013-paragraph-guard`, `emb/t-ember-0014-rejected-files`, `emb/t-ember-0015-mixed-splits`, `emb/t-ember-0016-debian-mount`, `emb/t-ember-0017-no-lowering`, `emb/t-ember-0018-evidence-missing`, `emb/t-ember-0018-number-unsourced` | Up to 21 shared. |
| Ruan door chain | `ruan/blob-byte-route`, `ruan/door-cone-and-push`, `ruan/remove-declared-tree`, `ruan/door-wall-routes`, `ruan/worktree-remove-route`, `ruan/door-office-register`, `ruan/door-register-default` | Up to 16 shared. |
| Ruan new chain | `ruan/t-ruan-0051-worktree-repo-selector`, `ruan/t-ruan-0052-signed-remove`, `ruan/t-ruan-0053-shared-write-cas`, `ruan/t-ruan-0063-0049-lineage-repair` | Up to 7 shared. |
| Wick rewrite cluster | `wick/brief-plain-answer`, `wick/buffy-som-public-rewrite`, `wick/skydive-fast-cursor`, `sable/door-history-rewrite` | Up to 39 shared. |

`mira/blockout-renderer-record` shares three patches with the Ember chain.

Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."

This triage uses that rule for clusters. One canonical tip carries the work, and older nested snapshots go to `dead`.

## Triage table

| Branch | Tip | Commits main lacks | Patches | Files touched | Newest commit | Open PR content match | Branch overlap | Pile | Why or missing item |
|---|---|---|---|---|---|---|---|---|---|
| `buffy/one-page-writer` | `77b05896b3a6` | 255 total (254 non-merge) | 91 unique, 163 already in main under another sha. | 123 files: `lives/wick` 48, `orchestration-devkit/src` 36, `projects/pages` 23. Example `.github/workflows/ci.yml`. | 2026-12-31, Wren | None | Settings cluster: 3 peers, up to 91 shared | dead | PR 199 landed on cleanup. Cleanup and celandine carry all 91 patches. Drop duplicate. |
| `celandine/settings-window-base` | `987176b23935` | 257 total (255 non-merge) | 92 unique, 163 already in main under another sha. | 127 files: `lives/wick` 48, `orchestration-devkit/src` 36, `projects/pages` 24. Example `.github/workflows/ci.yml`. | 2026-12-31, Celandine | None | Settings cluster: 3 peers, up to 91 shared | land it | Newest Settings branch carries PR 199 work plus one commit. Open a pull request. |
| `emb/gate-0044` | `006afee53261` | 4 total (4 non-merge) | 4 unique, 0 already in main under another sha. | 10 files: `projects/basement-chat` 4, `orchestration-devkit/src` 2, `.github/workflows` 1. Example `.github/workflows/ci.yml`. | 2026-12-14, Buffy | None | None | dead | Dec 14 experiment with old door source. Main moved on. Drop branch. |
| `emb/lifestream-restore` | `c27fd62ece5b` | 7 total (7 non-merge) | 7 unique, 0 already in main under another sha. | 203 files: `probes/T-EMBER-0008` 121, `probes/T-EMBER-0006` 38, `probes/T-EMBER-0007` 25. Example `docs/ember/2026-12-23-branch-prose-table.md`. | 2026-12-23, Ember | None | None | dead | Dec 23 record-only probes and docs. No source change. No current PR. |
| `emb/live-address` | `69ed337d4344` | 3 total (3 non-merge) | 3 unique, 0 already in main under another sha. | 1 file: `probes/relay-2026-12-12` 1. Example `probes/relay-2026-12-12/endpoint.json`. | 2026-12-13, alacripose | None | None | dead | Dec 13 temporary Pinggy endpoint expired. One JSON file. Drop branch. |
| `emb/prose-0014` | `a2d6a36d9a76` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 6 files: `probes/2026-12-08-mod-episode-plan` 1, `probes/2026-12-11-name-fix` 1, `probes/2026-12-11-register-loss.draft.md` 1. Example `probes/2026-12-08-mod-episode-plan/README.md`. | 2026-12-13, Buffy | None | None | dead | Dec 13 probe draft edits. Main gate and pin moved on. Drop branch. |
| `emb/ratholowmew-post` | `07ff44cbc8bb` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 1 file: `docs/ratholowmew` 1. Example `docs/ratholowmew/2026-12-23-post.md`. | 2026-12-23, Ember | None | None | dead | Dec 23 dated post candidate went stale. Drop this one-file branch. |
| `emb/t-ember-0011-rule-repair` | `e75ec677a7ae` | 14 total (14 non-merge) | 14 unique, 0 already in main under another sha. | 79 files: `probes/T-EMBER-0011` 11, `projects/family_radio` 8, `orchestration-devkit/evidence` 6. Example `.githooks/pre-commit`. | 2026-12-23, Ember | None | Ember chain + Mira: 8 peers, up to 14 shared | dead | Later Ember tip carries all 14 patches. Drop old snapshot. |
| `emb/t-ember-0013-paragraph-guard` | `bfebedd560fb` | 16 total (16 non-merge) | 16 unique, 0 already in main under another sha. | 81 files: `probes/T-EMBER-0011` 13, `projects/family_radio` 8, `orchestration-devkit/evidence` 6. Example `.githooks/pre-commit`. | 2026-12-23, Ember | None | Ember chain + Mira: 8 peers, up to 16 shared | dead | Later Ember tip carries all 16 patches. Drop old snapshot. |
| `emb/t-ember-0014-rejected-files` | `aabc36aafcb1` | 18 total (18 non-merge) | 18 unique, 0 already in main under another sha. | 138 files: `probes/T-EMBER-0011` 19, `orchestration-devkit/evidence` 14, `projects/family_radio` 14. Example `.githooks/pre-commit`. | 2026-12-23, Ember | None | Ember chain + Mira: 8 peers, up to 18 shared | dead | Later Ember tip carries all 18 patches. Drop old snapshot. |
| `emb/t-ember-0015-mixed-splits` | `4d50cb83cdde` | 20 total (20 non-merge) | 20 unique, 0 already in main under another sha. | 292 files: `tickets/archive` 89, `probes/T-EMBER-0011` 28, `projects/basement-chat` 24. Example `.githooks/pre-commit`. | 2026-12-23, Ember | None | Ember chain + Mira: 8 peers, up to 20 shared | dead | Later Ember tip carries all 20 patches. Drop old snapshot. |
| `emb/t-ember-0016-debian-mount` | `d4b49591803f` | 21 total (21 non-merge) | 21 unique, 0 already in main under another sha. | 299 files: `tickets/archive` 89, `probes/T-EMBER-0011` 28, `projects/basement-chat` 24. Example `.githooks/pre-commit`. | 2026-12-23, Ember | None | Ember chain + Mira: 8 peers, up to 20 shared | dead | Older sibling tip. Newer 0017 and 0018 path replaces this Debian mount patch. Drop branch. |
| `emb/t-ember-0017-no-lowering` | `30558704c7da` | 21 total (21 non-merge) | 21 unique, 0 already in main under another sha. | 315 files: `tickets/archive` 90, `probes/T-EMBER-0011` 28, `projects/basement-chat` 28. Example `.githooks/pre-commit`. | 2026-12-24, Ember | None | Ember chain + Mira: 8 peers, up to 21 shared | dead | Both 0018 sibling tips carry all 21 patches. Drop old snapshot. |
| `emb/t-ember-0018-evidence-missing` | `1c04b5637690` | 22 total (22 non-merge) | 22 unique, 0 already in main under another sha. | 315 files: `tickets/archive` 90, `probes/T-EMBER-0011` 28, `projects/basement-chat` 28. Example `.githooks/pre-commit`. | 2026-12-24, Ember | None | Ember chain + Mira: 8 peers, up to 21 shared | hold | Sibling tip differs by one report patch. Pick one sibling or combine both. |
| `emb/t-ember-0018-number-unsourced` | `8bcaee7a8453` | 22 total (22 non-merge) | 22 unique, 0 already in main under another sha. | 315 files: `tickets/archive` 90, `probes/T-EMBER-0011` 28, `projects/basement-chat` 28. Example `.githooks/pre-commit`. | 2026-12-24, Ember | None | Ember chain + Mira: 8 peers, up to 21 shared | hold | Newest sibling differs by one report patch. Pick one sibling or combine both. |
| `emb/t-ember-0020-ratholowmew-post` | `6f63a806cce4` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 1 file: `docs/ratholowmew` 1. Example `docs/ratholowmew/2026-12-24-post.md`. | 2026-12-24, Ember | None | None | dead | Dec 24 dated post candidate went stale. Drop this one-file branch. |
| `fix/tamsin-door-routes` | `da7b4330b861` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 5 files: `orchestration-devkit/src` 4, `orchestration-devkit/roster.json` 1. Example `orchestration-devkit/roster.json`. | 2026-12-15, Buffy | None | None | dead | PR 57 squash-landed this work on main. Tip lags main. Drop branch. |
| `life/orla-office` | `71948f016b8e` | 3 total (3 non-merge) | 1 unique, 2 already in main under another sha. | 28 files: `orchestration-devkit/src` 18, `projects/basement-chat` 4, `projects/wren-desk` 2. Example `orchestration-devkit/Cargo.toml`. | 2026-12-12, Orla | None | None | dead | Dec 12 branch. Two of three patches sit in main. Drop the stale leftover patch. |
| `maren/blockout-gap` | `0ebc5a58889b` | 3 total (3 non-merge) | 3 unique, 0 already in main under another sha. | 2 files: `probes/T-MAREN-0001` 1, `tickets/T-MAREN-0001.md` 1. Example `probes/T-MAREN-0001/blockout-gap-record.md`. | 2026-12-22, Maren | None | None | hold | Dec 22 blockout gap record. Needs an owner decision. No code change. |
| `mira/blockout-renderer-record` | `6409979f4409` | 3 total (3 non-merge) | 3 unique, 0 already in main under another sha. | 9 files: `tools/wasm-drift-check` 3, `probes/T-MIRA-0001` 1, `probes/T-MIRA-0002` 1. Example `probes/T-MIRA-0001/renderer-and-asset-record.md`. | 2026-12-22, Mira | None | Ember chain: 8 peers, up to 3 shared | dead | Ember chain carries these three patches. Drop duplicate snapshot. |
| `orla/t-nell-0001-window` | `e472fc04fd04` | 3 total (3 non-merge) | 1 unique, 2 already in main under another sha. | 19 files: `logs/authority` 4, `projects/basement-chat` 4, `orchestration-devkit/src` 2. Example `logs/authority/2026-12-12-orla-cancelled-turn-no-receipt.jsonl`. | 2026-12-12, Orla | None | None | dead | Dec 12 branch. Two of three patches sit in main. Drop the stale leftover row patch. |
| `ruan/blob-byte-route` | `c4edd80fd558` | 3 total (3 non-merge) | 3 unique, 0 already in main under another sha. | 9 files: `probes/T-RUAN-0035` 4, `probes/T-RUAN-0034` 3, `tickets/T-RUAN-0034.md` 1. Example `probes/T-RUAN-0034/blob-byte-route.md`. | 2026-12-22, Ruan | None | Ruan door chain: 6 peers, up to 3 shared | dead | Later door chain tip carries all three patches. Drop old snapshot. |
| `ruan/door-cone-and-push` | `6551744b5f0e` | 7 total (7 non-merge) | 7 unique, 0 already in main under another sha. | 15 files: `probes/T-RUAN-0035` 4, `probes/T-RUAN-0036` 4, `probes/T-RUAN-0034` 3. Example `orchestration-devkit/src/main.rs`. | 2026-12-22, Ruan | None | Ruan door chain: 6 peers, up to 7 shared | dead | Later door chain tip carries all seven patches. Drop old snapshot. |
| `ruan/door-office-register` | `e435deb72488` | 16 total (16 non-merge) | 16 unique, 0 already in main under another sha. | 213 files: `probes/T-RUAN-0042` 67, `probes/T-RUAN-0043` 32, `probes/T-RUAN-0037` 27. Example `orchestration-devkit/src/act.rs`. | 2026-12-23, Ruan | None | Ruan door chain: 6 peers, up to 16 shared | dead | Newest door chain tip carries all 16 patches. Drop old snapshot. |
| `ruan/door-register-default` | `a0d2701d2b22` | 22 total (21 non-merge) | 21 unique, 0 already in main under another sha. | 218 files: `probes/T-RUAN-0042` 67, `probes/T-RUAN-0043` 32, `probes/T-RUAN-0037` 27. Example `orchestration-devkit/src/act.rs`. | 2026-12-24, Ruan | None | Ruan door chain: 6 peers, up to 16 shared | hold | Newest door chain tip carries 21 patches. Needs rebase and a pull request. |
| `ruan/door-wall-routes` | `deee8ba785e0` | 11 total (11 non-merge) | 11 unique, 0 already in main under another sha. | 111 files: `probes/T-RUAN-0037` 27, `probes/T-RUAN-0038` 26, `probes/T-RUAN-0040` 14. Example `orchestration-devkit/src/act.rs`. | 2026-12-23, Ruan | None | Ruan door chain: 6 peers, up to 11 shared | dead | Later door chain tip carries all 11 patches. Drop old snapshot. |
| `ruan/remove-declared-tree` | `f8ffead25b29` | 9 total (9 non-merge) | 9 unique, 0 already in main under another sha. | 45 files: `probes/T-RUAN-0037` 27, `probes/T-RUAN-0035` 4, `probes/T-RUAN-0036` 4. Example `orchestration-devkit/src/act.rs`. | 2026-12-22, Ruan | None | Ruan door chain: 6 peers, up to 9 shared | dead | Later door chain tip carries all nine patches. Drop old snapshot. |
| `ruan/t-ruan-0047-clean-shell` | `b92809d9f01d` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 22 files: `probes/T-RUAN-0047` 21, `tickets/T-RUAN-0047.md` 1. Example `probes/T-RUAN-0047/evidence/t47-clean-shell-state.log`. | 2026-12-24, Ruan | None | None | land it | One clean-shell proof record commit. Isolated. Open a pull request. |
| `ruan/t-ruan-0051-worktree-repo-selector` | `8c97cb1480f8` | 5 total (5 non-merge) | 5 unique, 0 already in main under another sha. | 31 files: `probes/T-RUAN-0049` 24, `orchestration-devkit/src` 3, `probes/T-RUAN-0051` 1. Example `orchestration-devkit/src/act.rs`. | 2026-12-24, Ruan | None | Ruan new chain: 3 peers, up to 5 shared | dead | Both newer Ruan tips carry all five patches. Drop old snapshot. |
| `ruan/t-ruan-0052-signed-remove` | `54220f588007` | 6 total (6 non-merge) | 6 unique, 0 already in main under another sha. | 34 files: `probes/T-RUAN-0049` 24, `orchestration-devkit/src` 4, `probes/T-RUAN-0051` 1. Example `orchestration-devkit/src/act.rs`. | 2026-12-24, Ruan | None | Ruan new chain: 3 peers, up to 6 shared | dead | Both newer Ruan tips carry all six patches. Drop old snapshot. |
| `ruan/t-ruan-0053-shared-write-cas` | `20b258ff42e6` | 8 total (8 non-merge) | 8 unique, 0 already in main under another sha. | 40 files: `probes/T-RUAN-0049` 24, `orchestration-devkit/src` 4, `probes/T-RUAN-0067` 2. Example `orchestration-devkit/scope/programs.json`. | 2026-12-24, Ruan | None | Ruan new chain: 3 peers, up to 7 shared | hold | Sibling 0063 shares seven of eight patches. Reconcile one extra commit first. |
| `ruan/t-ruan-0054-blood-toolchain` | `d8b9560510bb` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 2 files: `probes/T-RUAN-0054` 1, `tickets/T-RUAN-0054.md` 1. Example `probes/T-RUAN-0054/record.md`. | 2026-12-24, Ruan | None | None | land it | One Blood toolchain record commit. Isolated. Open a pull request. |
| `ruan/t-ruan-0055-llvm-install` | `feccb4a8a896` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 2 files: `probes/T-RUAN-0055` 1, `tickets/T-RUAN-0055.md` 1. Example `probes/T-RUAN-0055/record.md`. | 2026-12-24, Ruan | None | None | hold | Blocked LLVM install record. Wait for a person to unblock. No code change. |
| `ruan/t-ruan-0056-routes-fetch` | `5e4ced7c1a6c` | 1 total (1 non-merge) | 1 unique, 0 already in main under another sha. | 3 files: `orchestration-devkit/routes.json` 1, `probes/T-RUAN-0056` 1, `tickets/T-RUAN-0056.md` 1. Example `orchestration-devkit/routes.json`. | 2026-12-24, Ruan | None | None | dead | Old routes overwrite removes current browser and device entries. Broken. Drop branch. |
| `ruan/t-ruan-0063-0049-lineage-repair` | `7c53b6e8c9d3` | 8 total (8 non-merge) | 8 unique, 0 already in main under another sha. | 43 files: `probes/T-RUAN-0049` 24, `probes/T-RUAN-0063` 6, `orchestration-devkit/src` 4. Example `orchestration-devkit/src/act.rs`. | 2026-12-24, Ruan | None | Ruan new chain: 3 peers, up to 7 shared | hold | Lineage repair shares seven of eight patches with sibling 0053. Reconcile both first. |
| `ruan/t102-receipts` | `31d08fc1412d` | 74 total (74 non-merge) | 17 unique, 57 already in main under another sha. | 1148 files: `evidence/authority` 495, `probes/T-RUAN-0075` 46, `probes/T-RUAN-0072` 36. Example `evidence/authority/2026-12-26-ruan-program-refresh-agents-stale.jsonl`. | 2026-12-26, Ruan | None | None | hold | Seventeen unique receipt patches remain. Needs rebase and a pull request. |
| `ruan/worktree-remove-route` | `e77487ff8f6d` | 13 total (13 non-merge) | 13 unique, 0 already in main under another sha. | 180 files: `probes/T-RUAN-0042` 67, `probes/T-RUAN-0037` 27, `probes/T-RUAN-0038` 26. Example `orchestration-devkit/src/act.rs`. | 2026-12-23, Ruan | None | Ruan door chain: 6 peers, up to 13 shared | dead | Later door chain tip carries all 13 patches. Drop old snapshot. |
| `sable/digest-chain-followup` | `6f5073af8a8d` | 40 total (40 non-merge) | 39 unique, 1 already in main under another sha. | 525 files: `probes/T-SABLE-0052` 124, `probes/T-SABLE-0044` 84, `probes/T-SABLE-0048` 43. Example `blood/file-digest/AGENTS.md`. | 2026-12-26, Sable | None | None | hold | PR 129 landed one squash patch. 39 later patches need rebase and a PR. |
| `sable/door-history-rewrite` | `a273b9bd68af` | 41 total (41 non-merge) | 41 unique, 0 already in main under another sha. | 861 files: `projects/cua_clientside_control` 528, `probes/T-BUFFY-0045` 317, `orchestration-devkit/src` 7. Example `docs/2026-12-28-commons-outbox-tunnel-day.md`. | 2026-12-28, Sable | None | Wick rewrite cluster: 3 peers, up to 38 shared | hold | Shares 38 patches with Wick rewrite cluster. Three own Sable patches need a clean branch. |
| `skydive-subagent-mcp-access` | `5229e454c42d` | 5 total (5 non-merge) | 5 unique, 0 already in main under another sha. | 13 files: `orchestration-devkit/src` 5, `projects/cua_clientside_control` 5, `.github/workflows` 1. Example `.github/workflows/ci.yml`. | 2026-12-17, Buffy | None | None | dead | Dec 17 branch. Main moved on with later subagent and civilian route work. Drop branch. |
| `t-prose-0005-registers-and-pin` | `ad59101d37a0` | 7 total (7 non-merge) | 2 unique, 5 already in main under another sha. | 22 files: `orchestration-devkit/src` 7, `projects/basement-chat` 4, `logs/authority` 2. Example `.github/workflows/ci.yml`. | 2026-12-15, Buffy | None | None | dead | Pins old prose gate 3dc3ae0. Main now pins later 3de8be73. Drop stale branch. |
| `wick/brief-plain-answer` | `0e0e76103aa9` | 46 total (46 non-merge) | 46 unique, 0 already in main under another sha. | 875 files: `projects/cua_clientside_control` 543, `probes/T-BUFFY-0045` 317, `orchestration-devkit/src` 6. Example `.githooks/pre-push`. | 2026-12-28, Wick | None | Wick rewrite cluster: 3 peers, up to 39 shared | hold | Newest Wick rewrite tip carries 46 patches. Needs rebase, dedup and a PR. |
| `wick/buffy-som-public-cleanup` | `51cabdc2af61` | 256 total (254 non-merge) | 91 unique, 163 already in main under another sha. | 123 files: `lives/wick` 48, `orchestration-devkit/src` 36, `projects/pages` 23. Example `.github/workflows/ci.yml`. | 2026-12-31, alacripose | None | Settings cluster: 3 peers, up to 91 shared | dead | Celandine carries all 91 patches plus one newer commit. Drop old base. |
| `wick/buffy-som-public-rewrite` | `d430d6fa0888` | 39 total (39 non-merge) | 39 unique, 0 already in main under another sha. | 867 files: `projects/cua_clientside_control` 538, `probes/T-BUFFY-0045` 317, `orchestration-devkit/src` 6. Example `docs/2026-12-28-commons-outbox-tunnel-day.md`. | 2026-12-28, Wick | None | Wick rewrite cluster: 3 peers, up to 39 shared | dead | Same tip as skydive-fast-cursor. Brief-plain-answer carries all 39 patches. Drop duplicate. |
| `wick/office-roster-0069` | `0211d15ff822` | 387 total (387 non-merge) | 66 unique, 321 already in main under another sha. | 4436 files: `tickets/archive` 1397, `projects/swf-cell-runtime` 426, `projects/basement-chat` 421. Example `.githooks/pre-commit`. | 2027-01-01, Wick | None | Settings cluster: 3 peers, up to 47 shared | dead | Tip roster matches main. PR 216 landed on old base. 66 patches are old history. |
| `wick/skydive-fast-cursor` | `d430d6fa0888` | 39 total (39 non-merge) | 39 unique, 0 already in main under another sha. | 867 files: `projects/cua_clientside_control` 538, `probes/T-BUFFY-0045` 317, `orchestration-devkit/src` 6. Example `docs/2026-12-28-commons-outbox-tunnel-day.md`. | 2026-12-28, Wick | None | Wick rewrite cluster: 3 peers, up to 39 shared | dead | Same tip as buffy-som-public-rewrite. Brief-plain-answer carries all 39 patches. Drop duplicate. |

## `sable/perf-monitor`

| Item | Value |
|---|---|
| Status | Outside the 46. |
| Unique patches | 90 |
| Closed PR | 181 |
| Open PR | 183, base `sable/perf-monitor`, head `sable/high-debian-load` |
| Head patches | 24 unique patches on the head branch. |
| If the branch moves | GitHub auto-closes PR 183 when its base ref disappears. |
| Earlier cases | PR 69 and PR 179 auto-closed the same way. |
| What I would do | Keep this branch in place. Ask Sable to rebase or split the head work onto main. Retarget PR 183, review the diff, then archive and delete this branch. |

Keep the base branch until the open PR has a stable base on main. If the work should not continue, close the open PR on purpose first.

## Limits

Wick moved no branch, deleted no branch and touched no existing pull request. Wick wrote only this triage record on the report branch. No build ran and no paid CI ran.

Patch identifiers compare content, not intent. The pile choices are Wick's reading.

