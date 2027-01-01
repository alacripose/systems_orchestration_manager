# Origin branch deletion record, 2027-01-01

Status: final. Author Wick (she/her).

| Item | Value |
|---|---|
| Ticket | `T-BUFFY-0071` |
| Checked main head | `d96a7c4ebf9665a4c764627a1c8dfdd6befd5e67` |
| Listed branches | 80 |
| Deleted branches | 80 |
| Failed recheck | 0 |
| Kept from the list | 0 |
| Run started | `2027-01-01T16:00:08Z` |
| Run finished | `2027-01-01T16:01:36Z` |
| Record file | `docs/2027-01-01-som-branch-survey-deletions.md` |
| Work branch | `wick/branch-cleanup-0071` |

## What this record covers

Wick deleted the eighty origin branches that the branch survey classed as already in main.

Before each deletion, the same script checked the branch tip against main head `d96a7c4ebf9665a4c764627a1c8dfdd6befd5e67` by patch content.

The check used `git cherry` over non-merge commits. A branch cleared only when every patch on it matched a patch in main.

All eighty branches cleared. No branch failed the recheck.

The script then deleted the cleared branches on origin through the GitHub API in one run.

The script checked origin again after the deletions. Every listed branch was gone.

Each row carries the deleted branch tip sha. That sha is how the branch comes back if needed.

## Limits

- Wick deleted no branch outside the eighty-branch list.
- The forty-six work-main-lacks branches, the twenty-eight dead or orphaned branches and the ten open-PR branches stay untouched.
- Wick closed no pull request.
- Wick used no temp path, no build and no paid CI.

## Deleted branches

| Branch | Tip sha | Date | Check that cleared it |
|---|---|---|---|
| `buffy/roster-aveline-0065` | `f207a42ffe55232d1abf8738cfffd28b6c809528` | 2027-01-01 | `tip is ancestor of main, 0 patches ahead` |
| `buffy/roster-gap-0066` | `2f1d3e7060edd4975d075cef97b3cd8a0b0c7198` | 2027-01-01 | `tip is ancestor of main, 0 patches ahead` |
| `celandine/readme-workbench-0067` | `42de49ea607fb89f8825c21c1a9027a182c87861` | 2027-01-01 | `tip is ancestor of main, 0 patches ahead` |
| `emb/gate-0001` | `a8790a5ae9d56130ff71cca5f79c9ac898318f6b` | 2026-12-14 | `tip is ancestor of main, 0 patches ahead` |
| `emb/pr60-merge-record` | `eca8c9460d5a15ca167241bb9084e4e8eef77fe5` | 2026-12-15 | `tip is ancestor of main, 0 patches ahead` |
| `emb/prose-0004` | `0f4223f5eef6470fae94c1b305b82a66765fc30f` | 2026-12-15 | `tip is ancestor of main, 0 patches ahead` |
| `emb/T-EMBER-0003-debian-write` | `30f0455ba1f905f96c96bcd4aff72c51c9c958ee` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `emb/two-machine-notice` | `76f6e627e04d1854253c30aa67d35045c93c50f8` | 2026-12-15 | `tip is ancestor of main, 0 patches ahead` |
| `family/pve-balance-mode` | `61ed64b936ed1ff3a68dfa741be069b09ff9088b` | 2026-12-21 | `tip is ancestor of main, 0 patches ahead` |
| `fbdh-002-desk-session-collab-origin` | `b445dca49aef0dd74806f95b975b150523a8fb05` | 2026-12-11 | `tip is ancestor of main, 0 patches ahead` |
| `fix/tamsin-hook-pin` | `7641aa88fc355806cb0c24ee387a35e53b0a23a7` | 2026-12-16 | `tip is ancestor of main, 0 patches ahead` |
| `fix/tamsin-roster-maren` | `ca332eb3c95655538dde4951fb46745fec5fa83d` | 2026-12-16 | `tip is ancestor of main, 0 patches ahead` |
| `life/hesper` | `caeffb84fad760399fdcb08be4fa25dac313cc7b` | 2026-12-26 | `tip is ancestor of main, 0 patches ahead` |
| `life/ruan` | `aee948d9a68bb1f692e1d63c9a06e4147a9238ad` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `life/ruan-door-faults` | `d9048d31c4088ad6f9be7e1abbc6571c7294f4d4` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `life/ruan-reward` | `1692fd192ba9b8455d5a8481b586f992879f1012` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `life/wren` | `4b921d54064399a4741e5d165d7398c2c38f74ed` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `life/wren-0010` | `d9df0bb9eadaa9253e937b4eeefa5c3b7884d128` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `nell/T-NELL-0001` | `2eaab0aea4e0e915a2ccca328439607d66a03f50` | 2026-12-22 | `tip is ancestor of main, 0 patches ahead` |
| `orla/carrier-nell-sources` | `4c89196ffd5a89be4139279c4f7ad284d4212c65` | 2026-12-12 | `tip is ancestor of main, 0 patches ahead` |
| `ruan/answer-shape` | `b7fea30be7de2edaa03e5aeed7da529ae69d7a17` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/bspt-sweep-mark-helper` | `00703a229f1c0b13b06a026667370769915dadaa` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/capture-audit` | `c9a8d57e1b53b9b282df87dd5b934f72359d6d27` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/close-loose-ends` | `66630327cdcfe74774b2f2f7fb3e11ecd0c12e12` | 2026-12-21 | `git cherry against main: all 2 branch patch(es) match, 0 unique` |
| `ruan/contour-probes-round-1` | `2882fbef13397b86ce29cf7920a106337b3f1061` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/cua-family-mcp-halo` | `5466c455fb4e1d012918795002ac61c2f15f9bc2` | 2026-12-21 | `git cherry against main: all 3 branch patch(es) match, 0 unique` |
| `ruan/dead-root-act` | `706b4cf0cb2cf6f834968d985f655e6bf7e50f1b` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/desk-ca-keyusage` | `2ec01a37eaef345059eda2d9489e652edc1253d5` | 2026-12-21 | `git cherry against main: all 2 branch patch(es) match, 0 unique` |
| `ruan/door-commit-identity` | `84501a8d1e9754e4964a5f8033937fa7c2cf524f` | 2026-12-20 | `tip is ancestor of main, 0 patches ahead` |
| `ruan/door-selftest-round-1` | `def0f6748c90bda8a2d5163201d76fa67470bfa5` | 2026-12-21 | `git cherry against main: all 3 branch patch(es) match, 0 unique` |
| `ruan/legacy-naming-round-1` | `5483723588c4ccd3cef169ac4a61052a7ae70466` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/legacy-naming-round-2` | `d446775ff04e1bef22dd9c87af374ef4d0708107` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/legacy-naming-round-3` | `4f2594ed793fa2baf575ad7fd67076057a5a0a1b` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/marlowe-roster` | `dd844b1ce8320f17f97eb5e7d7569db20ca6e30f` | 2026-12-21 | `git cherry against main: all 2 branch patch(es) match, 0 unique` |
| `ruan/marlowe-watch` | `ae37dc3aa80f592e8810dbdd53de5a5bbc1ad18f` | 2026-12-21 | `tip is ancestor of main, 0 patches ahead` |
| `ruan/office-closeout-record` | `8be582050e46f22f148afb44cbdf634eda0d544d` | 2026-12-20 | `tip is ancestor of main, 0 patches ahead` |
| `ruan/office-page-cleanup-record` | `43869e93b3e572297ec1d1bedb2afb7bf873d330` | 2026-12-20 | `tip is ancestor of main, 0 patches ahead` |
| `ruan/office-working-tree` | `49ee0408fd362aa5170451291a83cf3cd4def5e0` | 2026-12-20 | `tip is ancestor of main, 0 patches ahead` |
| `ruan/prove-stream-across-machines` | `f602f1ee718cc80e9f791fee25fcb04881ad2310` | 2026-12-22 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/run-cut-visible` | `48bedb3bf04c107109a8ec08e0e0115da1ad1a4e` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/settled-roots-report` | `90a988f0612c5898cb7eee073af5f8cddd222ecd` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/status-register` | `e3c99bd3c3a1997e1f939743e01c7d7e00bd4f02` | 2026-12-21 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `ruan/t-ruan-0057-llvm-install` | `639f35cd2cc62b77ef608dd81aa80444765245e9` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/close-t-sable-0080` | `622de3ba6ec6df2102a3ef2cd12b9b10abfdf6b1` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/close-t-sable-0081` | `e00469a99cd4f0d77e81f6bbff1a2fb1ead643b8` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/close-t-sable-0082` | `d245d3615264ec693f15acf86fe8a742082d07a4` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/correct-nr3-names` | `f9520abcb9777adbc920a3a5c559499ca12d595a` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/gitleaks-triage` | `13dbff458d8b65f895a03f44be733425a0a26036` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/legacy-naming-round-3` | `63b883966a13a968e07511848aa6182934d4e9b2` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/legacy-naming-round-4` | `73bc66e92f0c724497fed8197a962e1ab0f8b8ba` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/legacy-naming-round-5` | `709846b994124204d5770b60f77f5c72243de73b` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/legacy-naming-round-6` | `33471f446ac7a95c66d58e8a846c3a54fec39369` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/legacy-record` | `1143451dd2cf98414c357dfeed84071f4ffe64d7` | 2026-12-21 | `git cherry against main: all 2 branch patch(es) match, 0 unique` |
| `sable/name-register-check` | `2dd1b1d48e6ad29c686c3d710e88a2ba8fae3d16` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/naming-round-6-checks` | `56db418c9db9753368d883db33ee76e43868ec7f` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/naming-round-6-checks-2` | `be9cad55f995a5a90163e78103e944f9a3b28e47` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/naming-rule-asks` | `afbbc0419f520968b6effe0c36985dfcbd0b5a01` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/nr3-merge-rows` | `ab0f93e8e07648003d347f06dcb2e3e088d57ee3` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `sable/round6-briony-next-piece` | `0318bc8aa420b7dcf021454fbe3467f3c4b8dbe3` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/round6-close` | `1e31c529ffb85dd10f5798502f6f7bc5a4c78871` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/round6-isolde-check` | `19d45594a7cd5c2a3af107fdee329c9e2f5ba1e3` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/round6-linnea-check` | `73eb720ff559aac4a73ee569a3e1396d883d03ba` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/round6-name-rows` | `af05ae77a62f6e4cddeb006b89788609527cbe3c` | 2026-12-30 | `tip is ancestor of main, 0 patches ahead` |
| `sable/skydive-halo-cursor` | `44a8de0c759f49782b6f402a9f11569fc94c0945` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `wick/basement-health-single-store` | `56404a869c2a18dba648975cb5e61921dcbfcd72` | 2026-12-31 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-external-chat-0039` | `bc68313bfb6ac9550c29e04f4608895b5857fb3d` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-hearth-0040` | `40c9d7031b428886ab34d25d0df8014a0bf1c20c` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-hearth-0041` | `c5516cdf51646d1f02422349e364e4e2b78451e3` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-hearth-0042` | `1a777daccefddae40ae32d001a42dbc0e97417db` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-main-merge` | `d94adc3589b7f32927cd3af0a02b3772fc272a1d` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-route-0036` | `0b1473f980a6c79d1a9460f34a77fb1ac4752759` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-route-0037` | `9113034b15f7ee6aed79cf01f624a98a4fb58492` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-route-signed-merge` | `0d55d635b14f110bf02734cf9c813da71f6ec715` | 2026-12-29 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-som-public-scan` | `9feb263dc08a5fb2d88b86771259e1ab3c027770` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/buffy-tunnel-0038` | `0344dcdc1db59fcf5e288110090b281a69d0fbc4` | 2026-12-27 | `tip is ancestor of main, 0 patches ahead` |
| `wick/github-support-purge` | `387f3e31f5e97232b3b9a4e90e0b920fdd4116e5` | 2026-12-31 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `wick/history-purge-record` | `01fbbd2b834018d5a848d3586a3ec60152929f1f` | 2026-12-31 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `wick/main-head-dead-files` | `c501d6e5d4be1c2a507fd3b6d6bbc4973f2b49fb` | 2026-12-31 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `wick/public-exposure` | `6c1975d7e857acc395a872f26d0e1dee6ca95b54` | 2026-12-31 | `git cherry against main: all 1 branch patch(es) match, 0 unique` |
| `wick/roster-celandine-0068` | `e119d377cc3e10c7607b729cddb2836fb37a97ad` | 2027-01-01 | `tip is ancestor of main, 0 patches ahead` |

## Failed recheck

No branch failed the recheck. Every listed branch kept its branch only until the batch deletion ran.
