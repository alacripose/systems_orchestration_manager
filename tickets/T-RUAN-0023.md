# T-RUAN-0023: door selftest round one

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/door-selftest-round-1` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian, not Ala. Her pronouns are she and her. Ruan is he and him.

Buffy asked Ruan to classify the refused door selftest lines on current main.

- She asked Ruan to repair stale pins through the door page route.
- She asked Ruan to leave a hand edit alone and record it.
- She asked Ruan to write the findings here and in one evidence jsonl.
- She asked Ruan to open a PR to main and not merge it.

Contract: `development_contract.md` revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

## Two: governing rules

Office `AGENTS.md` digest: `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`.

```text
Rule of Three: the third pattern instance triggers refactoring and deduplication, never the first or second.
```

- All family reads and acts go through the door from the office root.
- No act uses a temp, tmp or `.work` path.
- Nothing writes to C:.
- The worktree cone stays narrow and git sparse-checkout list proves it.
- After a merge or rebase I run git sparse-checkout reapply.
- The gate pin is `3de8be73c521526792cc28bd4ebb726b8dbbe13e` with sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.
- I never weaken the gate.

## Three: baseline and after

| Item | Value |
|---|---|
| Baseline count | door selftest exit 1, 308/322 held, 14 refused |
| Baseline output | `probes/2026-12-21-ruan-door-selftest/selftest-before.txt` digest `blake3:11cb88830226daee36b5f24eb72ea3c77a4a297666c9e474e108ed46267ed438` |
| After count | door selftest exit 1, 317/322 held, 5 refused |
| After output | `probes/2026-12-21-ruan-door-selftest/selftest-after.txt` digest `blake3:23d123d02f8dc5096f1812678585e6518f47a0c5e88baec20e33ce970a6ac528` |
| Free space on F: | about 2.9 GB before work |
| Office root branch | `fbdh-002-desk-session-collab-origin` unchanged |
| Main commit | `bc862e9186c08aab608ddbb78cf83d0732b66714` |
| Office HEAD commit | `69a5253a6161fb3c8a7354060e257bfee931b082` |

The selftest reads the office tree through the door. The office root stays on its existing branch as the rules require. The baseline matched Buffy's reading of 14 refused lines.

The office `projects/basement-chat/web/index.html` held older commit `8d54a41` bytes without the notice. Main holds commit `f0e2fb1` bytes with the notice.

## Four: eight pinned pages

I classed all 8 pages as `stale-pin`. I regenerated each page through the door page route. I did not overwrite a hand edit.

| Page | Pin digest | Before digest | After digest | Class and evidence |
|---|---|---|---|---|
| `projects/basement-chat/web/index.html` | `blake3:7baef5ed5353cef09399ac1928ee384cd7521ba8c634d157f5e9a3c3c55f0022` | `blake3:7a9425a33b5a2ee89e4d58fcef55d0dece410d9c967094afa107aa4ff7344fb8` | `blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9` | `stale-pin`. Pin commit `a4bceaf` on 2026-12-09, page commit `f0e2fb1` on 2026-12-15, office render `8d54a41`, no hand edit. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/setup.html` | `blake3:18667983472072a70c3e36c19002707d8079e1a320d597bee8eda3cd79bde228` | `blake3:3f43933d2a499cd35ea4cb3657586d32f93cc21f84381c5f188651a879638e8a` | `blake3:df26d43c59a662f84b8b808d717546bd1bc1f44284edb0b08e86a731bc2e8cc3` | `stale-pin`. Ignored artifact in nested workbench repo with empty git history, old writer output, no hand edit. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/source.html` | same `workbench.pins.json` | `blake3:dd602d04d2fdb6cd71f4adf2253f24a7b5b6d41fb993827bba3a21a3c646eaf3` | `blake3:f60ea39a190ed333055bf337749726e42dd749dff3318ae6d4d86c2d51a30e97` | `stale-pin`. Ignored artifact in nested workbench repo with empty git history, old writer output, no hand edit. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/assets.html` | same `workbench.pins.json` | `blake3:8c9c1b2d061d932e018d7ff58823f92f58125a7de1659fbc22a14456c3ba39fe` | `blake3:a5d15a32b532f8d3640b5a2f4fed58e30badc13dc54753b6d6839eeadc43ae80` | `stale-pin`. Ignored artifact in nested workbench repo with empty git history, old writer output, no hand edit. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/retarget.html` | same `workbench.pins.json` | `blake3:ac0133a4f2e4896b7f110c15a3524279bb458e5e2b2f91b7a83781271ed7b26a` | `blake3:ae76f3b3226114bfcec085a6e8013dcf2c1fc19892eb795a1980346297432bd9` | `stale-pin`. Ignored artifact in nested workbench repo with empty git history, old writer output, no hand edit. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/release.html` | same `workbench.pins.json` | `blake3:b32824e850b22eebf2d3fbd157365a14635c0b3b18b1b43bda35681fd61d1569` | `blake3:93379de62d0c0d10475ee3e15b7055e86f4524be7cbd061d908c7d5337cf8024` | `stale-pin`. Ignored artifact in nested workbench repo with empty git history, old writer output, no hand edit. |
| `projects/hero-retarget-workbench-family-bridge/site/index.html` | `blake3:a4dfec84652c3b58ccfa4da6a45c49c0e9a7b7e24307d0c523127b3cdfd8acf2` | `blake3:05e6ea867869e62f1fc196fd409e544e10b1c72e19e061dc1b97dbdc12cb4c32` | `blake3:ea1bc16de2481d7b8e0a1d34c46fadb51afc4b567135ecd4c865db1ca33fb5cd` | `stale-pin`. Nested bridge repo tracks and modifies it there on its repo branch, old writer output, no hand edit. |
| `runlogs/civ/index.html` | `blake3:68f80d94ea4479e8af7420983497775ab1798bd65740cc76be59d5da457d1960` | `blake3:a8e08185ed8acc7f1933ac678d6c53426f636b1753acd45744da6ef80d9a8623` | `blake3:63cad5c75159cf7437be4d9ffc6e995f1fb6cfaaa8bba66ca8910c0916308800` | `stale-pin`. Pin has no git history. Page commit `deeffd3` on 2026-12-12 by the writer, old writer output, no hand edit. |

The page route asked for the governing `AGENTS.md` digest of each target.

| Target | Governing digest |
|---|---|
| Office tree | `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` |
| Workbench | `blake3:73e10cdf17858aae0c06998ec1d79b80b0b440d5f71bf9d68203b02cd8dc03e3` |
| Bridge | `blake3:e2ff96b4cf992c3ad97bd5bd8d3d2c7a53340f4b71c82f10715d614e13072ce3` |

The first workbench attempt with the office digest refused `agents-stale`. I then passed each target's governing digest and the door wrote each page.

Git tracks two of the eight pages in the office repo. Both repaired pages now sit on the branch.

The bridge page belongs to its own nested repo. It changed there on that repo branch. The office branch cannot carry it.

The workbench repo ignores its five pages as artifacts. Their page receipts are the delivery proof. Git does not hold those five pages.

| Page | Delivery proof |
|---|---|
| `projects/basement-chat/web/index.html` | Office repo tracks the basement index. Repaired bytes now sit on branch `ruan/door-selftest-round-1`. Page receipt `blake3:851e15fd80a8dea31c963e8d2b249c59386f925bf343ebc6a1eb147f4fe4efd9`. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/setup.html` | Nested workbench repo ignores setup.html as an artifact. Page receipt `blake3:15500bc8873a9a87cf5862a90c00ffaaa259e3ab313dee08440a9e78b4ef1a4e`. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/source.html` | Nested workbench repo ignores source.html as an artifact. Page receipt `blake3:795d02d7ddf7bcaec402ece3de294c98cc7d6fe4508631cd5030f7682828a18e`. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/assets.html` | Nested workbench repo ignores assets.html as an artifact. Page receipt `blake3:fabd7288d2e6e978a4196cb1d4248d25a1dfc26172e213b37d5cefa4d379a5de`. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/retarget.html` | Nested workbench repo ignores retarget.html as an artifact. Page receipt `blake3:587e935103f15956319fd5b2c5376ca40557b935b35f1faccaa8d48cecb8c07d`. |
| `projects/hero-retarget-workbench-family/artifacts/t-workbench-0003/pages/release.html` | Nested workbench repo ignores release.html as an artifact. Page receipt `blake3:9b4505d5d48adeb8f6c77c82a4b126f2bf2a90a02a87ec5ff007a86b5923fc5c`. |
| `projects/hero-retarget-workbench-family-bridge/site/index.html` | Nested bridge repo tracks site/index.html on branch `refactor/T-WORKBENCH-0003-bridge-page-content`. Page receipt `blake3:77f2a0960b10b0fd4faf77064f7f7eb4f16df8315156988e753ac0e5cde037a0`. |
| `runlogs/civ/index.html` | Office repo tracks the runlogs page. Repaired bytes now sit on branch `ruan/door-selftest-round-1`. Page receipt `blake3:f84f38b47a95054778b583a18f7c56ca4804ff33a4be06406034d6c47a1948ac`. |

## Five: three contour probe pages

Each page is a hand-authored probe record under the audit probe folder. Each page links `controls.css` and runs no contour runtime. The door page audit refuses each one with `page-contour-absent: the page does not run the contour runtime`.

| Page | Door audit result | Gap |
|---|---|---|
| `probes/2026-12-15-ruan-doc-audit/corrected-document/index.html` | `page-contour-absent`, digest `blake3:9dfb8829eda29dcc6b27c71f7da5a9cf97a28df6f9e5ce5a01dca562ce0c7b6b` | No pins file and no one-act door route. |
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev4/index.html` | `page-contour-absent`, digest `blake3:5b3f36983bd0bbb0430c886567ff0a317ea8f6e6eef21ec6961bef9576f60e5d` | No pins file and no one-act door route. |
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5/index.html` | `page-contour-absent`, digest `blake3:a6b4a9942a7ba751f0c1d14bef1b2fe22df0e5215738180d6096e3a4801a592d` | No pins file and no one-act door route. |

The door page route renders only from a pins file. These pages have no pins file. No one-act door route adds the contour runtime to a page without pins.

This gap keeps these 3 pages and the family group row red.

## Six: live register row

| Item | Value |
|---|---|
| Row | `a-declared-root-that-does-not-exist-fails` |
| Live register | `orchestration-devkit/scope/projects.json` with 74 rows |
| Missing root | `AWSO_BSPT-main` at `C:/Users/ala/Downloads/AWSO_BSPT-main` |
| Missing root | `deadlock-tech-transcripts` at `C:/Users/ala/Downloads/deadlock-tech-transcripts` |
| Door guard | plant adds `guard-plant-absent` |
| Door scope routes | `--list` and `--declare` only |
| Gap | No one-act route removes or repoints a register row. |

## Seven: two group lines

| Group line | Before | After | Finding |
|---|---|---|---|
| `every-pinned-page-in-the-repo-holds` | 18 page(s), 8 refused | 18 page(s), 0 refused | Holds after the 8 page repairs. No separate route needed. |
| `every-family-page-on-disk-holds` | 23 audited, 3 refused | 23 audited, 3 refused | Stays refused until the 3 contour pages hold. |

Each group line clears when its member rows clear. Neither group line has its own repair route.

## Eight: collision rows

I found no hand edit among the 8 pages. I needed no collision row or breach row and wrote none.

## Nine: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0023`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-21 in part one. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Classify the 14 refused selftest lines, repair 8 stale-pin pages, record gaps, open a pull request. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `page`, `run`, `script`, `gate`, `envelope`, `commit`, `push`, `worktree`, `record`, `index-add`, `issue` |
| 7. Source material | `orchestration-devkit/src/page.rs`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/scope/projects.json`, `probes/2026-12-21-ruan-door-selftest/selftest-before.txt`, `probes/2026-12-21-ruan-door-selftest/selftest-after.txt` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate |
| 9. Expected changes | Ticket, probe evidence files, door page repairs, branch and pull request |
| 10. Acceptance criteria | Every refused line carries a class or finding. I regenerated all stale-pin pages through the door. Refused count shown before and after. |
| 11. Tests and probes | Door selftest before and after, door page audit, door reads, pinned prose gate |
| 12. Evidence requirements | Paths, door digests, refusal codes, selftest counts and UTC times |
| 13. External side effects | One branch push and one pull request to main |
| 14. Human approvals | Buffy instruction of 2026-12-21 covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | F: free space is small. The live office tree has untracked page artifacts. |
| 17. Completion and refusal | Complete when repairs, ticket and evidence sit on the branch with zero gate findings. Refuse raw reads, raw writes, guessed history and overwriting a hand edit. |

## Ten: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/door-selftest-round-1` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` |
| Allow list | `tickets/`, `probes/2026-12-21-ruan-door-selftest/`, `logs/authority/`, `projects/basement-chat/web/`, `projects/wren-desk/web/`, `runlogs/civ/` |
