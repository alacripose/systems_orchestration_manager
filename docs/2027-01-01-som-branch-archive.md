# Origin branch archive record, 2027-01-01

Status: final. Author Wick (she/her).

| Item | Value |
|---|---|
| Ticket | `T-BUFFY-0072` |
| Checked main head | `f7188c2b270a509a95e6ed5b6a1c550d6e54372c` |
| Survey dead or orphaned count | 28 |
| Re-derived dead or orphaned count | 28 |
| Count moved | No |
| Branches moved | 27 |
| Archive failures | 0 |
| Left untouched by brief | 1 |
| Prose register | `alacripose/prose-fundamentals` at `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Run started | `2027-01-01T16:18:46Z` |
| Run finished | `2027-01-01T16:20:12Z` |
| Record file | `docs/2027-01-01-som-branch-archive.md` |
| Work branch | `wick/branch-archive-0072` |

## What this record covers

Wick re-derived the dead or orphaned list from origin at main head `f7188c2b270a509a95e6ed5b6a1c550d6e54372c`.

The count is 28. The count did not move from the survey.

Each branch held unique patches against main and had no open pull request.

Wick pushed each tip to `refs/archive/branches/<branch-name>` before deleting the branch.

All 27 archive refs resolved to the same tip sha after the push. No archive failed.

Wick left `sable/perf-monitor` untouched as Buffy asked.

The archive refs stay on origin after the branch deletion.

## How to restore

To restore a branch, push its tip sha to `refs/heads/` with the branch name.

Use the row archive ref to fetch the tip first if your local clone has no object.

Run `git push origin TIP:refs/heads/BRANCH`. Replace TIP with the row tip sha and BRANCH with the branch name.

## Moved branches

| Branch | Archive ref | Tip sha | Date | Author | Subject | Patch set |
|---|---|---|---|---|---|---|
| `buffy/hearth-wick-0064` | `refs/archive/branches/buffy/hearth-wick-0064` | `1edbf10220dd26427f6be2123c83b98110f677a5` | 2027-01-01 | `alacripose <elite.pronged0x@icloud.com>` | `Merge pull request #216 from alacripose/wick/office-roster-0069` | `PR #207 closed: T-BUFFY-0064: Hearth live link, Wick civilian account and way in`. 66 unique patches over 4436 files, mostly `tickets/` 1435 and `probes/` 1110 and `projects/` 1034. |
| `emb/T-EMBER-TURN-0001-collab-route` | `refs/archive/branches/emb/T-EMBER-TURN-0001-collab-route` | `b1dcba610df8fa018a5244fc4812d3ecee61cfb7` | 2026-12-12 | `Buffy <buffy@family>` | `T-EMBER-0002: the declared-root row reads its refusal as a prefix, so a root that is absent on the Linux runner holds instead of failing by a detail suffix.` | `PR #6 closed: T-EMBER-0001: the collab route is missing, and the bypass row stands with that said plainly`. 19 unique patches over 32 files, mostly `logs/` 16 and `orchestration-devkit/` 8 and `probes/` 4. |
| `emb/gate-0002` | `refs/archive/branches/emb/gate-0002` | `60f479500b2dde7e993277ad106fa0b1beff7450` | 2026-12-13 | `Buffy <buffy@family>` | `GATE-0002: the force-pushes are on the record, one file each` | `PR #25 closed: GATE-0002: the door reads GitHub state; keygen makes a client key`. 4 unique patches over 7 files, mostly `logs/` 4 and `orchestration-devkit/` 2 and `tickets/` 1. |
| `emb/gate-0040` | `refs/archive/branches/emb/gate-0040` | `ff83a7e4b634f27074607c7853eb227071719082` | 2026-12-13 | `Buffy <buffy@family>` | `GATE-0040: the ticket says what the door learned about the stale base` | `PR #45 closed: GATE-0040: the browser, device and fetch routes, one register and one proof`. 6 unique patches over 8 files, mostly `orchestration-devkit/` 7 and `tickets/` 1. |
| `emb/gate-0043` | `refs/archive/branches/emb/gate-0043` | `5503360913f026467370359a0f2983458641648b` | 2026-12-14 | `Buffy <buffy@family>` | `GATE-0043: a photo reaches the record whether or not a model key is set` | `PR #47 closed: GATE-0043: the corpus photos reach Marlowe from the phone`. 3 unique patches over 8 files, mostly `projects/` 4 and `orchestration-devkit/` 2 and `.github/` 1. |
| `emb/prose-0003` | `refs/archive/branches/emb/prose-0003` | `6c46f6b71d5a824c7be70da15296b0bd93402e63` | 2026-12-13 | `Buffy <buffy@family>` | `PROSE-0003: two drafts the prose gate refused are held at the pin` | `PR #26 closed: PROSE-0003: two draft files held at the prose pin`. 1 unique patch over 4 files, mostly `probes/` 2 and `logs/` 1 and `tickets/` 1. |
| `emb/read-0007` | `refs/archive/branches/emb/read-0007` | `41368dc9a998e7539789bb4884be6ebbc022aefd` | 2026-12-13 | `Buffy <buffy@family>` | `READ-0007: the issue body is clean on the pinned gate` | `PR #28 closed: READ-0007: a read returns the whole file or refuses by name`. 27 unique patches over 22 files, mostly `logs/` 16 and `probes/` 3 and `.github/` 1. |
| `emb/relay-0001` | `refs/archive/branches/emb/relay-0001` | `c1a3386cde24ac368be4d451b124c1a3c48fc651` | 2026-12-12 | `Buffy <buffy@family>` | `RELAY-0001: Buffy's own reading, next to mine in the proof` | `PR #21 closed: RELAY-0001: one route from the devkit container to this machine`. 3 unique patches over 10 files, mostly `probes/` 9 and `tickets/` 1. |
| `emb/relay-0002` | `refs/archive/branches/emb/relay-0002` | `caa675984b6c5736e69081b07cb8272d649030b8` | 2026-12-12 | `Buffy <buffy@family>` | `RELAY-0002: a keepalive that renews, a file that says where, and a reconcile that agrees` | `PR #23 closed: RELAY-0002: keepalive that renews, a reconcile that agrees, and one fixed-name decision`. 1 unique patch over 6 files, mostly `probes/` 5 and `tickets/` 1. |
| `emb/relay-0003` | `refs/archive/branches/emb/relay-0003` | `81c1879340e1a9eb89dcb4337a4753af941767ba` | 2026-12-12 | `Buffy <buffy@family>` | `RELAY-0003: every family device named, and the free relays tried rather than assumed` | `PR #24 closed: RELAY-0003: every family device named with evidence; free relays tried, not assumed`. 1 unique patch over 4 files, mostly `logs/` 2 and `probes/` 1 and `tickets/` 1. |
| `emb/relay-0004` | `refs/archive/branches/emb/relay-0004` | `6eb9af2b6896df37a1c2ecde89ebb28bbc105eb2` | 2026-12-13 | `Buffy <buffy@family>` | `RELAY-0004: the second answer now names the act that closed it` | `PR #27 closed: RELAY-0004: the repository is the fixed name`. 2 unique patches over 7 files, mostly `probes/` 4 and `logs/` 2 and `tickets/` 1. |
| `emb/t-ember-0019-scope` | `refs/archive/branches/emb/t-ember-0019-scope` | `dcd7fe1e99b3042900934bec5353c3702ed6c437` | 2026-12-24 | `Ember <ember@family>` | `Update T-EMBER-0019 PR 160 body and ticket receipt` | `PR #160 closed: T-EMBER-0019: settle the office-wide prose scope`. 25 unique patches over 347 files, mostly `tickets/` 104 and `projects/` 86 and `probes/` 56. |
| `emb/two-machine-receipts` | `refs/archive/branches/emb/two-machine-receipts` | `ea65e0f160c97d1a65640a2c28b2700c9c3bb0ad` | 2026-12-15 | `Buffy <buffy@family>` | `T-EMBER-0003: write door receipts for three pages` | `PR #59 closed: Write-door receipts for the three two-machine notice pages`. 1 unique patch over 3 files, mostly `artifacts/` 3. |
| `enrichment-civilian-features` | `refs/archive/branches/enrichment-civilian-features` | `74302ea31c024fb389da2b8d0bca30676152eebf` | 2026-12-17 | `Buffy <buffy@family>` | `T-BUFFY-0013: civilian house journal, gentle plant care and shared play for the PWA and Minecraft bridge` | `PR #89 closed: T-BUFFY-0013: civilian house journal, gentle plant care and shared play`. 1 unique patch over 6 files, mostly `projects/` 6. |
| `feat/tamsin-skill-inventory` | `refs/archive/branches/feat/tamsin-skill-inventory` | `4f64583cb607544c92b8ff574d4aa80977c1dfb6` | 2026-12-15 | `Buffy <buffy@family>` | `T-TAMSIN-0003: record full skill inventory register for Ala system; issue #62` | `PR #65 closed: Skills inventory register (229 skills, with refusals)`. 1 unique patch over 1 files, mostly `registers/` 1. |
| `fix/maren-office-program-table` | `refs/archive/branches/fix/maren-office-program-table` | `37bab3c4f05e57f8782e547405d245b15c625e56` | 2026-12-16 | `Buffy <buffy@family>` | `T-MAREN-0002: record mount refusal and correct rollback holder wording` | `PR #70 closed: T-MAREN-0002: the door reads the office program register by default`. 5 unique patches over 9 files, mostly `orchestration-devkit/` 8 and `tickets/` 1. |
| `fix/tamsin-ci-baseline-repair` | `refs/archive/branches/fix/tamsin-ci-baseline-repair` | `b95917686abfbcab19d35c8ee8fe646963ef7d2e` | 2026-12-16 | `Buffy <buffy@family>` | `Repair hosted-runner selftest baseline` | `PR #72 closed: T-TAMSIN-0006: repair CI baseline selftest fixtures and routes`. 1 unique patch over 3 files, mostly `orchestration-devkit/` 3. |
| `fix/tamsin-door-civilian-identity` | `refs/archive/branches/fix/tamsin-door-civilian-identity` | `25242f4fde19ced9abc4d8898aa5b2be83ce99ad` | 2026-12-16 | `Tamsin <tamsin@family>` | `T-TAMSIN-0008: refuse shared ghost commit identity and resolve roster civilian identity` | `PR #78 closed: T-TAMSIN-0008: door commits carry the acting civilian own identity`. 1 unique patch over 4 files, mostly `orchestration-devkit/` 4. |
| `fix/tamsin-door-gaps` | `refs/archive/branches/fix/tamsin-door-gaps` | `ba54e217d3367ac79ef9b0fc4d545ad5bc523af2` | 2026-12-17 | `Buffy <buffy@family>` | `Rewrite archive ticket prose for the pinned gate (part 4)` | `PR #83 closed: T-TAMSIN-0011: add safe office-checkout and removal-allowed scope routes`. 8 unique patches over 1423 files, mostly `tickets/` 1414 and `orchestration-devkit/` 6 and `(root file)` 2. |
| `fix/tamsin-scope-nonrepo` | `refs/archive/branches/fix/tamsin-scope-nonrepo` | `3930f397979c4874dc8353f0f1f49c5e21d7a9b9` | 2026-12-16 | `Buffy <buffy@family>` | `T-TAMSIN-0005: allow scope declaration for an existing non-repo folder` | `PR #68 closed: T-TAMSIN-0005: let scope declare a root for an existing folder without git`. 2 unique patches over 7 files, mostly `orchestration-devkit/` 6 and `tickets/` 1. |
| `nell/T-NELL-0001-inventory` | `refs/archive/branches/nell/T-NELL-0001-inventory` | `5d5f8432b1ea3efcfe6c2c6aa6c6e5bd0b80a837` | 2026-12-24 | `Nell <nell@family>` | `Record the verbs crash frame and fix state, and name the handoff and chest frames in T-NELL-0001.` | `PR #162 closed: T-NELL-0001: inventory of hardcoded test paths in the ensouled 26.4 port (for Ala, do not merge)`. 7 unique patches over 4 files, mostly `logs/` 1 and `orchestration-devkit/` 1 and `probes/` 1. |
| `nell/T-NELL-0002-pr-comment-route` | `refs/archive/branches/nell/T-NELL-0002-pr-comment-route` | `bb2a113d44a72c5313143af233436600077331ff` | 2026-12-24 | `Nell <nell@family>` | `Name the T-NELL-0002 branch in the ticket so the door push route lists it.` | `PR #168 closed: Add T-NELL-0002 for one signed door route that posts pull request comments`. 2 unique patches over 1 files, mostly `tickets/` 1. |
| `ruan/t-ruan-0048-issue-close` | `refs/archive/branches/ruan/t-ruan-0048-issue-close` | `fb6adc3aabfc362a8357c27647b995f4affdd9f9` | 2026-12-24 | `Ruan <ruan@family>` | `Record the fifth T-RUAN-0048 breach row` | `PR #156 closed: feat(T-RUAN-0048): add signed issue close verb`. 2 unique patches over 21 files, mostly `probes/` 18 and `orchestration-devkit/` 2 and `tickets/` 1. |
| `ruan/t-ruan-0049-install-route` | `refs/archive/branches/ruan/t-ruan-0049-install-route` | `9497933b5cfdb1604037a9e5be7a0c2b65b205c8` | 2026-12-24 | `Ruan <ruan@family>` | `Add the pending marker removal path to T-RUAN-0050` | `PR #157 closed: T-RUAN-0049 install route`. 4 unique patches over 29 files, mostly `probes/` 24 and `orchestration-devkit/` 3 and `tickets/` 2. |
| `sable/digest-chain` | `refs/archive/branches/sable/digest-chain` | `404d472376279342fcfa920ccaef94de4dacb437` | 2026-12-22 | `Sable <sable@family>` | `Record chain shape choices and append authority row` | `PR #128 closed: T-SABLE-0007: record chain shape choices for the digest-chain follow-up`. Also `PR #117 merged: Sable: T-SABLE-0007 previous-row digest chain for collision and breach rows`. 1 unique patch over 228 files, mostly `logs/` 206 and `probes/` 21 and `tickets/` 1. |
| `skydive-subagent-mcp-access-main` | `refs/archive/branches/skydive-subagent-mcp-access-main` | `1540f8fcee3062f194221f81403b2bd8c0efbf8a` | 2026-12-17 | `Buffy <buffy@family>` | `T-BUFFY-0013: record Marlowe collab request and Debian client receipts while reply is pending` | `PR #86 closed: T-BUFFY-0012/T-BUFFY-0013: main-based branch with signed stream client, Minecraft 26.4 client, live routines and channel map`. 2 unique patches over 14 files, mostly `projects/` 13 and `logs/` 1. |
| `t-mira-0005-family-mail` | `refs/archive/branches/t-mira-0005-family-mail` | `898be693995d91ea7e0b11652edb09057180b962` | 2026-12-16 | `Mira <mira@family>` | `Add pager.html to family-mail door receipt` | `PR #77 closed: T-MIRA-0005: family-internal civilian mail provider`. 5 unique patches over 30 files, mostly `projects/` 28 and `artifacts/` 2. |

## Left untouched by brief

Buffy asked Wick not to touch `sable/perf-monitor`.

| Branch | Tip sha | Date | Author | Subject | Patch set | Reason |
|---|---|---|---|---|---|---|
| `sable/perf-monitor` | `8371be820bb62e2062a35f1cb2eb6e59b89c5f09` | 2026-12-28 | `Sable <sable@family>` | `T-SABLE-0074: record review commit push head and commons retry` | `PR #181 closed: T-SABLE-0066 first Debian and Windows performance samples`. 90 unique patches over 49 files, mostly `projects/` 27 and `probes/` 16 and `tickets/` 6. | No archive ref and no branch deletion by Buffy brief. |

## Later entries on 2027-01-01

| Entry | Sha | Record |
| --- | --- | --- |
| `emb/t-ember-0018-number-unsourced` archive | `8bcaee7a8453ffb1f97c9096a60fa5f029854194` | Archived at `refs/archive/branches/emb/t-ember-0018-number-unsourced`. Remote branch deleted. Refresh issue `#238`. |
| `#240` unsourced label merge | `999a09c2b0584103130c6cd00567badbd3583b0b` | Merged at `2027-01-01T20:21:58Z`. Branch commit `2f67b5d81e0f7b4775d16ef6fa7b994064557708`. Main hook and pin `77476e696bc6bdc3ec25877cd39534a2220542c2` unchanged. |

## Limits

- Wick left the forty-six unique-work branches and the ten open-PR branches alone.
- Wick touched no branch outside the dead or orphaned list.
- Wick closed no pull request.
- Wick used no temp path, no build and no paid CI.
- The restore line keeps every moved tip reachable through its archive ref.
