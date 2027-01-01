# Dead-branch archive of `systems_orchestration_manager`

| Item | Value |
|---|---|
| Date | 2027-01-01 |
| Author | Wick (she/her) |
| Ticket | `T-BUFFY-0074` |
| Main head at start | `8ebba309fd468f2f1957972fb42511392afcea46` |
| Origin heads before moves | 62 |
| Archive refs before moves | 27 |
| Archive refs after moves | 59 |
| Prose pin | `alacripose/prose-fundamentals` at `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Evidence | `probes/T-BUFFY-0074/raw/archive-result.json` |

## Counts

| Item | Value |
|---|---:|
| Re-derived dead branches | 32 |
| Previous triage dead count | 32 |
| Count moved | No |
| Branches moved | 32 |
| Archive failures | 0 |
| Open PRs retargeted | 0 |
| Hold branches left alone | 11 |
| Land-it branches left alone | 3 |
| `sable/perf-monitor` left alone | 1 |

## Method

- Baseline: current `origin/main` head.
- Wick re-derived the thirty-two triage dead branches against current main.
- All thirty-two tips matched the triage tips, and each branch still held unique patches.
- Wick pushed each tip to `refs/archive/branches/<branch-name>`.
- Wick checked each archive ref sha before deleting the branch.
- Each restore line uses the recorded tip sha and branch name.
- No open PR used a dead branch as its base, so no PR needed a retarget or reopen.

Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."

The branch triage used that rule to place older overlapping snapshots in the dead pile. This record keeps every dead tip in an archive ref.

## Dead branch archive

| Branch | Archive ref | Tip sha | Restore line | Result |
|---|---|---|---|---|
| `buffy/one-page-writer` | `refs/archive/branches/buffy/one-page-writer` | `77b05896b3a6589f856b70566f057406b8bbf5dc` | `git push origin 77b05896b3a6589f856b70566f057406b8bbf5dc:refs/heads/buffy/one-page-writer` | moved and deleted |
| `emb/gate-0044` | `refs/archive/branches/emb/gate-0044` | `006afee5326130c0818438f5331d0897308d6b30` | `git push origin 006afee5326130c0818438f5331d0897308d6b30:refs/heads/emb/gate-0044` | moved and deleted |
| `emb/lifestream-restore` | `refs/archive/branches/emb/lifestream-restore` | `c27fd62ece5b232046b321cb657b9bd73276b6e6` | `git push origin c27fd62ece5b232046b321cb657b9bd73276b6e6:refs/heads/emb/lifestream-restore` | moved and deleted |
| `emb/live-address` | `refs/archive/branches/emb/live-address` | `69ed337d43440c3c11747ccd4034e647991bcf56` | `git push origin 69ed337d43440c3c11747ccd4034e647991bcf56:refs/heads/emb/live-address` | moved and deleted |
| `emb/prose-0014` | `refs/archive/branches/emb/prose-0014` | `a2d6a36d9a76cd4568f0ba1385cf54865889c722` | `git push origin a2d6a36d9a76cd4568f0ba1385cf54865889c722:refs/heads/emb/prose-0014` | moved and deleted |
| `emb/ratholowmew-post` | `refs/archive/branches/emb/ratholowmew-post` | `07ff44cbc8bb01a17b562c65740cd066e52a8149` | `git push origin 07ff44cbc8bb01a17b562c65740cd066e52a8149:refs/heads/emb/ratholowmew-post` | moved and deleted |
| `emb/t-ember-0011-rule-repair` | `refs/archive/branches/emb/t-ember-0011-rule-repair` | `e75ec677a7ae814fb063ddacf8a70e8489a57ba9` | `git push origin e75ec677a7ae814fb063ddacf8a70e8489a57ba9:refs/heads/emb/t-ember-0011-rule-repair` | moved and deleted |
| `emb/t-ember-0013-paragraph-guard` | `refs/archive/branches/emb/t-ember-0013-paragraph-guard` | `bfebedd560fb338c9f6264844f105f7c6c843f79` | `git push origin bfebedd560fb338c9f6264844f105f7c6c843f79:refs/heads/emb/t-ember-0013-paragraph-guard` | moved and deleted |
| `emb/t-ember-0014-rejected-files` | `refs/archive/branches/emb/t-ember-0014-rejected-files` | `aabc36aafcb1305c887f8b5da4de4d4fed23d415` | `git push origin aabc36aafcb1305c887f8b5da4de4d4fed23d415:refs/heads/emb/t-ember-0014-rejected-files` | moved and deleted |
| `emb/t-ember-0015-mixed-splits` | `refs/archive/branches/emb/t-ember-0015-mixed-splits` | `4d50cb83cddea75d8a0dab6c83757d3e63a48a51` | `git push origin 4d50cb83cddea75d8a0dab6c83757d3e63a48a51:refs/heads/emb/t-ember-0015-mixed-splits` | moved and deleted |
| `emb/t-ember-0016-debian-mount` | `refs/archive/branches/emb/t-ember-0016-debian-mount` | `d4b49591803f8fd25266f964366969b8de4ce43a` | `git push origin d4b49591803f8fd25266f964366969b8de4ce43a:refs/heads/emb/t-ember-0016-debian-mount` | moved and deleted |
| `emb/t-ember-0017-no-lowering` | `refs/archive/branches/emb/t-ember-0017-no-lowering` | `30558704c7daacca286fc4d59eeded0d7794ed16` | `git push origin 30558704c7daacca286fc4d59eeded0d7794ed16:refs/heads/emb/t-ember-0017-no-lowering` | moved and deleted |
| `emb/t-ember-0020-ratholowmew-post` | `refs/archive/branches/emb/t-ember-0020-ratholowmew-post` | `6f63a806cce4a7fa3cb75160e41d7898db722138` | `git push origin 6f63a806cce4a7fa3cb75160e41d7898db722138:refs/heads/emb/t-ember-0020-ratholowmew-post` | moved and deleted |
| `fix/tamsin-door-routes` | `refs/archive/branches/fix/tamsin-door-routes` | `da7b4330b861b9dbb6984924e24be5da2ef5d364` | `git push origin da7b4330b861b9dbb6984924e24be5da2ef5d364:refs/heads/fix/tamsin-door-routes` | moved and deleted |
| `life/orla-office` | `refs/archive/branches/life/orla-office` | `71948f016b8e2a7d1563010ba104e8d59c53c817` | `git push origin 71948f016b8e2a7d1563010ba104e8d59c53c817:refs/heads/life/orla-office` | moved and deleted |
| `mira/blockout-renderer-record` | `refs/archive/branches/mira/blockout-renderer-record` | `6409979f4409f2acf0896c12147c4c7406b1992f` | `git push origin 6409979f4409f2acf0896c12147c4c7406b1992f:refs/heads/mira/blockout-renderer-record` | moved and deleted |
| `orla/t-nell-0001-window` | `refs/archive/branches/orla/t-nell-0001-window` | `e472fc04fd04062806680d63fccc887e22c1d810` | `git push origin e472fc04fd04062806680d63fccc887e22c1d810:refs/heads/orla/t-nell-0001-window` | moved and deleted |
| `ruan/blob-byte-route` | `refs/archive/branches/ruan/blob-byte-route` | `c4edd80fd558474fc3d73f74108589e28cdcee27` | `git push origin c4edd80fd558474fc3d73f74108589e28cdcee27:refs/heads/ruan/blob-byte-route` | moved and deleted |
| `ruan/door-cone-and-push` | `refs/archive/branches/ruan/door-cone-and-push` | `6551744b5f0e72a90aed531e3f28d2ddf4f673ac` | `git push origin 6551744b5f0e72a90aed531e3f28d2ddf4f673ac:refs/heads/ruan/door-cone-and-push` | moved and deleted |
| `ruan/door-office-register` | `refs/archive/branches/ruan/door-office-register` | `e435deb724883170ae5e4f3f2e74777c8f2b2100` | `git push origin e435deb724883170ae5e4f3f2e74777c8f2b2100:refs/heads/ruan/door-office-register` | moved and deleted |
| `ruan/door-wall-routes` | `refs/archive/branches/ruan/door-wall-routes` | `deee8ba785e0edc3cf718a96c58a63505847a5d4` | `git push origin deee8ba785e0edc3cf718a96c58a63505847a5d4:refs/heads/ruan/door-wall-routes` | moved and deleted |
| `ruan/remove-declared-tree` | `refs/archive/branches/ruan/remove-declared-tree` | `f8ffead25b29442f8c695608ab1f4e77d0c647e2` | `git push origin f8ffead25b29442f8c695608ab1f4e77d0c647e2:refs/heads/ruan/remove-declared-tree` | moved and deleted |
| `ruan/t-ruan-0051-worktree-repo-selector` | `refs/archive/branches/ruan/t-ruan-0051-worktree-repo-selector` | `8c97cb1480f8f7aed8ee593347c7f72c59272226` | `git push origin 8c97cb1480f8f7aed8ee593347c7f72c59272226:refs/heads/ruan/t-ruan-0051-worktree-repo-selector` | moved and deleted |
| `ruan/t-ruan-0052-signed-remove` | `refs/archive/branches/ruan/t-ruan-0052-signed-remove` | `54220f5880078a386b5be4f47e271e7f61e476e5` | `git push origin 54220f5880078a386b5be4f47e271e7f61e476e5:refs/heads/ruan/t-ruan-0052-signed-remove` | moved and deleted |
| `ruan/t-ruan-0056-routes-fetch` | `refs/archive/branches/ruan/t-ruan-0056-routes-fetch` | `5e4ced7c1a6c4bb97b9f9ea5185557dd0396cc58` | `git push origin 5e4ced7c1a6c4bb97b9f9ea5185557dd0396cc58:refs/heads/ruan/t-ruan-0056-routes-fetch` | moved and deleted |
| `ruan/worktree-remove-route` | `refs/archive/branches/ruan/worktree-remove-route` | `e77487ff8f6d3780d8d27453100a9f58b2f29531` | `git push origin e77487ff8f6d3780d8d27453100a9f58b2f29531:refs/heads/ruan/worktree-remove-route` | moved and deleted |
| `skydive-subagent-mcp-access` | `refs/archive/branches/skydive-subagent-mcp-access` | `5229e454c42d596ee7c6ead15de321c0c5b838a1` | `git push origin 5229e454c42d596ee7c6ead15de321c0c5b838a1:refs/heads/skydive-subagent-mcp-access` | moved and deleted |
| `t-prose-0005-registers-and-pin` | `refs/archive/branches/t-prose-0005-registers-and-pin` | `ad59101d37a09734a519ce40f5f87ca11538c568` | `git push origin ad59101d37a09734a519ce40f5f87ca11538c568:refs/heads/t-prose-0005-registers-and-pin` | moved and deleted |
| `wick/buffy-som-public-cleanup` | `refs/archive/branches/wick/buffy-som-public-cleanup` | `51cabdc2af61d6dc1a3e4a1b6ed42bd3ef52279d` | `git push origin 51cabdc2af61d6dc1a3e4a1b6ed42bd3ef52279d:refs/heads/wick/buffy-som-public-cleanup` | moved and deleted |
| `wick/buffy-som-public-rewrite` | `refs/archive/branches/wick/buffy-som-public-rewrite` | `d430d6fa08885b04adcf75cafb41b9281970eae5` | `git push origin d430d6fa08885b04adcf75cafb41b9281970eae5:refs/heads/wick/buffy-som-public-rewrite` | moved and deleted |
| `wick/office-roster-0069` | `refs/archive/branches/wick/office-roster-0069` | `0211d15ff822880263f7f7c3518c89a139c8e8f8` | `git push origin 0211d15ff822880263f7f7c3518c89a139c8e8f8:refs/heads/wick/office-roster-0069` | moved and deleted |
| `wick/skydive-fast-cursor` | `refs/archive/branches/wick/skydive-fast-cursor` | `d430d6fa08885b04adcf75cafb41b9281970eae5` | `git push origin d430d6fa08885b04adcf75cafb41b9281970eae5:refs/heads/wick/skydive-fast-cursor` | moved and deleted |

## Open PR base check

No open PR used a dead branch as its base. No pull request needed a retarget or reopen.

## Land-it and hold branches

| Branch | Pile | What it does | Newest commit | Missing item |
|---|---|---|---|---|
| `celandine/settings-window-base` | land it | Carries PR 199 pages work plus one themed-pages commit. | 2026-12-31 | None. Wick opens no PR here. |
| `ruan/t-ruan-0047-clean-shell` | land it | Adds the clean-shell office table proof record. | 2026-12-24 | None. Wick opens no PR here. |
| `ruan/t-ruan-0054-blood-toolchain` | land it | Records Blood 0.0.22 toolchain truth. | 2026-12-24 | None. Wick opens no PR here. |
| `emb/t-ember-0018-evidence-missing` | hold | Lowers the Civilians evidence-missing count by one. | 2026-12-24 | Sibling tip differs by one report patch. Pick one sibling or combine both. |
| `emb/t-ember-0018-number-unsourced` | hold | Lowers the Civilians number-unsourced count by one. | 2026-12-24 | Newest sibling differs by one report patch. Pick one sibling or combine both. |
| `maren/blockout-gap` | hold | Records the blockout gap naming and office pointer. | 2026-12-22 | An owner decision. No code change. |
| `ruan/door-register-default` | hold | Adds the newest door-chain routes and probe records. | 2026-12-24 | A rebase on main and a pull request decision. |
| `ruan/t-ruan-0053-shared-write-cas` | hold | Adds shared-write CAS routes, scope and records. | 2026-12-24 | Reconcile one extra commit with sibling 0063 first. |
| `ruan/t-ruan-0055-llvm-install` | hold | Records the blocked LLVM install and Blood refusal. | 2026-12-24 | A person to unblock the LLVM install. No code change. |
| `ruan/t-ruan-0063-0049-lineage-repair` | hold | Repairs the worktree-route lineage source and proof. | 2026-12-24 | Reconcile one extra patch with sibling 0053 first. |
| `ruan/t102-receipts` | hold | Adds post-push and run receipt seals. | 2026-12-26 | A rebase and a decision on 17 unique receipt patches. |
| `sable/digest-chain-followup` | hold | Carries later T-SABLE chain work after PR 129. | 2026-12-26 | A rebase and a decision on 39 unique patches. |
| `sable/door-history-rewrite` | hold | Carries history-rewrite work and T-SABLE-0075 records. | 2026-12-28 | A clean branch for its three own Sable patches, free of the Wick rewrite cluster. |
| `wick/brief-plain-answer` | hold | Carries the newest 46-patch Wick rewrite and review work. | 2026-12-28 | A rebase, dedup and a pull request decision. |

## Limits

Wick moved and deleted only the thirty-two dead branches. The eleven hold branches and `sable/perf-monitor` stayed untouched. Wick opened no pull request for any land-it or hold branch.

No build ran and no paid CI ran. Wick wrote only this record on the report branch.

