# Branch survey of `systems_orchestration_manager`

| Item | Value |
|---|---|
| Survey date | 2027-01-01 |
| Author | Wick (she/her) |
| Ticket | `T-BUFFY-0070` |

## Summary

This survey covers every work branch on origin. The baseline is `origin/main` at `6eca96ffdf7dce4cf1e27525eeb1275b65d11476`. `main` does not count as a work branch.

| List | Branches |
|---|---:|
| Already in main | 80 |
| Open pull request | 10 |
| Has work main does not | 46 |
| Dead or orphaned | 28 |
| Total work branches | 164 |

The patch check asks whether each branch commit already exists in main as content. A merged pull request alone does not prove that. Branch names and pull request names are not proof.

The closed-PR check found no pull ref that points at a missing pull request. It did find branches with a closed pull request while the branch still holds unique work. See the closed-PR section below.

## Ten branches to look at first

| Order | Branch | Why look first |
|---:|---|---|
| 1 | `sable/perf-monitor` | Closed PR 181 holds 90 unique patches. It is the largest dead pile and the base for open PR 183. |
| 2 | `sable/high-debian-load` | Open PR 183 has 24 unique patches on a closed-PR base. Retarget it after the base decision. |
| 3 | `feat/tamsin-skill-scope` | Open PR 69 dates from 16 December. Its base branch has closed PR 65. Rebase, retarget or close it. |
| 4 | `buffy/hearth-wick-0064` | PR 207 closed, but 66 patches remain outside main. Decide what to salvage from this active pile. |
| 5 | `buffy/hearth-wick-0064-small` | Open PR 208 sits on main with one commit. It is the smallest and newest open item. |
| 6 | `celandine/settings-window-base` | It holds 92 unique patches with no PR. It overlaps the two one-page branches almost fully. |
| 7 | `wick/buffy-som-public-cleanup` | It holds 91 unique patches with no PR. Merged PR 199 landed here, not on main. |
| 8 | `buffy/one-page-writer` | It shares all 91 unique patches with the cleanup branch. PR 199 merged there, not on main. |
| 9 | `wick/office-roster-0069` | PR 216 merged into the office base branch, not main. It shares 66 unique patches with that base. |
| 10 | `wick/brief-plain-answer` | It holds 46 unique patches with no PR. Three other rewrite branches share most of them. |

## Method

| Field | Rule |
|---|---|
| Scope | Every `refs/heads/*` on origin except `main`. Total 164 work branches. |
| Author | Top non-merge author among the branch commits not in main. If none, the tip commit author. |
| Last commit | Author date of the branch tip at origin. |
| Patch content | `git patch-id --stable` over every non-merge commit, compared by commit range in the style of `git cherry`. |
| Pull request | All GitHub pull requests with the branch as head ref, including closed and merged ones. |
| Base note | Show a pull request base other than `main` when the pull request merged or open elsewhere. |
| Plain line | Pull request title if present, else latest commit subject, plus changed-file areas. |
| Closed-PR check | Match every closed pull request to its branch, its PR head, `refs/pull/N/head` and the GitHub API record. |

## Closed-PR case

The closed-PR check compared closed pull requests with live branch refs and pull refs. Every closed pull request still has a GitHub API record and a matching pull head ref. No live branch points at a pull request number that no longer exists.

Most closed pull requests are not at the current branch tip. The branch has moved on or diverged since the pull request closed. One closed pull request belongs to a branch already in main.

The rest form the dead or orphaned list. Those branches still hold unique work.

| Check | Reading |
|---|---|
| Closed pull requests | 29 |
| Closed PR branches still on origin | 29 |
| Closed PR head matches current branch tip | 0 |
| Closed PR head is an ancestor of branch tip | 1 |
| Closed PR branch diverged from PR head | 28 |
| Pull refs without a PR record | 0 |
| PRs without a pull head ref | 0 |
| Pull head refs that disagree with the API head | 0 |
| Pull requests with a pull head ref | 102 |
| Closed PR branches already in main | 1 (`sable/nr3-merge-rows`) |
| Closed PR branches with unique work | 28 |
| Branch names that mention a non-PR number | 1 (`feat/tamsin-skill-inventory` names issue 62) |

Open pull requests carry a merge ref as well as a head ref. The one branch name with a missing PR number names issue 62, not a pull request.

## 1. Already in main (80)

Every commit on these branches already exists in main by patch content. These branches are cleanup candidates after a person confirms the list.

| Branch | Author | Last commit | In main? (patch check) | Pull request | What it holds |
|---|---|---|---|---|---|
| `buffy/roster-aveline-0065` | `Aveline <aveline@family>` | 2027-01-01 | Yes - ancestor of main | PR 209 merged | PR 209 merged: `T-BUFFY-0065: Add Aveline to the family roster and prove cursor acceptance`. Latest commit: `T-BUFFY-0065: record the shared checkout note in the ticket`. |
| `buffy/roster-gap-0066` | `Aveline <aveline@family>` | 2027-01-01 | Yes - ancestor of main | PR 210 merged | PR 210 merged: `T-BUFFY-0066: bring the roster up to every living declared name`. Latest commit: `T-BUFFY-0066: bring the roster up to every living declared name`. |
| `celandine/readme-workbench-0067` | `Celandine <celandine@family>` | 2027-01-01 | Yes - ancestor of main | PR 212 merged | PR 212 merged: `T-BUFFY-0067: Add root README for the shared family workbench`. Latest commit: `T-BUFFY-0067: Trim internal notice and fix civilian count on README`. |
| `emb/gate-0001` | `Buffy <buffy@family>` | 2026-12-14 | Yes - ancestor of main | PR 22 merged | PR 22 merged: `GATE-0001: a merge gate in the door, ci.yml runs on main`. Latest commit: `Use the office root for the door root and ticket lookup`. |
| `emb/pr60-merge-record` | `Buffy <buffy@family>` | 2026-12-15 | Yes - ancestor of main | PR 61 merged | PR 61 merged: `PROSE-0004: commit the signed PR #60 merge record`. Latest commit: `T-EMBER-0004: record the PR #60 merge`. |
| `emb/prose-0004` | `Buffy <buffy@family>` | 2026-12-15 | Yes - ancestor of main | PR 60 merged | PR 60 merged: `PROSE-0004: five docs to zero findings, evidence files stay verbatim`. Latest commit: `prose: repair five docs to zero findings at the pinned gate`. |
| `emb/T-EMBER-0003-debian-write` | `Buffy <buffy@family>` | 2026-12-12 | Yes - ancestor of main | PR 20 merged | PR 20 merged: `debian-write: place a file on Debian with a digest before and after`. Latest commit: `debian-write: place a file on Debian with a digest before and after`. |
| `emb/two-machine-notice` | `Buffy <buffy@family>` | 2026-12-15 | Yes - ancestor of main | PR 58 merged | PR 58 merged: `T-EMBER-0002: the two-machine rule notice in the page writer and pages`. Latest commit: `Separate table header cells in the page writer (T-EMBER-0002)`. |
| `family/pve-balance-mode` | `Ruan <ruan@family>` | 2026-12-21 | Yes - ancestor of main | none | No PR. Latest commit: `Ruan: add legacy naming round one packet and corrected survey table (T-BUFFY-0020)`. |
| `fbdh-002-desk-session-collab-origin` | `Buffy <buffy@family>` | 2026-12-11 | Yes - ancestor of main | none | No PR. Latest commit: `rows: the index act that was taken by shell, and what replaced it`. |
| `fix/tamsin-hook-pin` | `Buffy <buffy@family>` | 2026-12-16 | Yes - ancestor of main | PR 74 merged | PR 74 merged: `T-TAMSIN-0007: align pre-commit hook with CI prose gate pin`. Latest commit: `Align pre-commit hook with CI prose gate pin`. |
| `fix/tamsin-roster-maren` | `Tamsin <tamsin@family>` | 2026-12-16 | Yes - ancestor of main | PR 80 merged | PR 80 merged: `T-TAMSIN-0009: family roster records Maren from her declared name row`. Latest commit: `T-TAMSIN-0009: add Maren to the family roster from her declared name row`. |
| `life/hesper` | `Hesper <hesper@family>` | 2026-12-26 | Yes - ancestor of main | PR 175 merged | PR 175 merged: `T-HESPER-0065: close Antigravity line, Freebuff runbook, and Basement Chat PWA kiroku route ticket`. Latest commit: `T-HESPER-0065: close Antigravity line, add Freebuff runbook and PWA kiroku route ticket`. |
| `life/ruan` | `Buffy <buffy@family>` | 2026-12-12 | Yes - ancestor of main | PR 15 merged, PR 14 merged, PR 7 merged | PR 15 merged, also PR 14 merged, PR 7 merged: `Ruan: a lane keeps its whole index, and a life commit carries only what the ticket stages`. Latest commit: `A lane keeps its whole index and a commit carries only what the ticket stages: mark_skip_wor...`. |
| `life/ruan-door-faults` | `Buffy <buffy@family>` | 2026-12-12 | Yes - ancestor of main | PR 17 merged | PR 17 merged: `Ruan: three door faults fixed at their cause, and the office door is the binary the build made`. Latest commit: `Three door faults fixed at their cause and registered: a POSIX path on a Debian call is carr...`. |
| `life/ruan-reward` | `Buffy <buffy@family>` | 2026-12-12 | Yes - ancestor of main | PR 18 merged | PR 18 merged: `Ruan: the reward row for the door-fault round`. Latest commit: `Ruan reward row for the door-fault round: three faults fixed at their cause, office selftest...`. |
| `life/wren` | `Buffy <buffy@family>` | 2026-12-12 | Yes - ancestor of main | PR 9 merged | PR 9 merged: `T-WREN-0008: the writer at zero, the contour page, the life branch`. Latest commit: `T-WREN-0009: a path that carries tmp or temp is refused by name, and the compiler writes els...`. |
| `life/wren-0010` | `Buffy <buffy@family>` | 2026-12-12 | Yes - ancestor of main | PR 19 merged, PR 16 merged | PR 19 merged, also PR 16 merged: `T-WREN-0011: a folder whose name begins with tmp or temp is refused`. Latest commit: `T-WREN-0011: a folder whose name begins with tmp or temp is refused, a file is admitted`. |
| `nell/T-NELL-0001` | `Ruan <ruan@family>` | 2026-12-22 | Yes - ancestor of main | none | No PR. Latest commit: `Prove the desk TLS stream with Debian, narrow the firewall and stop cleanly.`. |
| `orla/carrier-nell-sources` | `Nell <nell@family>` | 2026-12-12 | Yes - ancestor of main | PR 10 merged | PR 10 merged: `Carrier: Nell's office sources, so main builds`. Latest commit: `Nell wrote cua.rs, tls.rs and nvbridge, and the office resolver. Orla carried them.`. |
| `ruan/answer-shape` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 126 merged | PR 126 merged: `Share one answer shape on every door route with a selftest route walk`. |
| `ruan/bspt-sweep-mark-helper` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 122 merged | PR 122 merged: `T-RUAN-0027: shared AGENTS.md retired-mark helper and bspt sweep`. Latest commit: `Add shared AGENTS.md retired-mark helper and sweep bspt back-references. Update the bspt reg...`. |
| `ruan/capture-audit` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 125 merged | PR 125 merged: `T-RUAN-0030: visible captured output cuts across every route`. Latest commit: `Make every captured output cut visible with shared fields, tail and hints.`. |
| `ruan/close-loose-ends` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 2 equivalent, 0 unique | PR 127 merged | PR 127 merged: `Close the loose ends from the answer shape landing`. Latest commit: `Route the server --stop flag to the stop door route and re-prove the selftest.`. |
| `ruan/contour-probes-round-1` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 119 merged | PR 119 merged: `T-RUAN-0024 contour probe pages decision round one`. Latest commit: `T-RUAN-0024 record contour probe page gaps and evidence`. |
| `ruan/cua-family-mcp-halo` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 3 equivalent, 0 unique | PR 103 merged | PR 103 merged: `T-RUAN-0018 cua_clientside_control family MCP endpoint and halo cursor act`. Latest commit: `Merge origin/main into ruan/cua-family-mcp-halo (T-RUAN-0018 agents=blake3:ff9144c4b0adc28cc...`. |
| `ruan/dead-root-act` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 120 merged | PR 120 merged: `T-RUAN-0025: one act for a dead declared root`. Latest commit: `Add one signed scope settlement act for dead declared roots. Settle AWSO_BSPT-main and deadl...`. |
| `ruan/desk-ca-keyusage` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 2 equivalent, 0 unique | PR 113 merged | PR 113 merged: `T-BUFFY-0013 desk CA key-usage repair`. Latest commit: `T-BUFFY-0013 add manifests, ticket rows, handshake and space proof`. |
| `ruan/door-commit-identity` | `Ruan <ruan@family>` | 2026-12-20 | Yes - ancestor of main | PR 97 merged, PR 95 merged | PR 97 merged, also PR 95 merged: `fix(hook): find shared prose checker through git common dir`. Latest commit: `fix(hooks): resolve main checkout common dir and prove plain-env commit`. |
| `ruan/door-selftest-round-1` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 3 equivalent, 0 unique | PR 118 merged | PR 118 merged: `T-RUAN-0023 door selftest round one`. Latest commit: `Ruan: carry repaired pages and delivery evidence (T-RUAN-0023)`. |
| `ruan/legacy-naming-round-1` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 114 merged | PR 114 merged: `Ruan: legacy naming round one packet and corrected survey table (T-BUFFY-0020)`. Latest commit: `Ruan: add legacy naming round one packet and corrected survey table (T-BUFFY-0020)`. |
| `ruan/legacy-naming-round-2` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 115 merged | PR 115 merged: `T-BUFFY-0021: legacy naming round two`. Latest commit: `Ruan: add legacy naming round two packet (T-BUFFY-0021)`. |
| `ruan/legacy-naming-round-3` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 116 merged | PR 116 merged: `T-BUFFY-0022: legacy naming round three`. Latest commit: `Ruan: add legacy naming round three packet (T-BUFFY-0022)`. |
| `ruan/marlowe-roster` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 2 equivalent, 0 unique | PR 111 merged | PR 111 merged: `T-RUAN-0022 add Marlowe roster row and reconcile live roster`. Latest commit: `T-RUAN-0022 reconcile live roster members`. |
| `ruan/marlowe-watch` | `Ruan <ruan@family>` | 2026-12-21 | Yes - ancestor of main | PR 112 merged, PR 110 merged | PR 112 merged, also PR 110 merged: `T-RUAN-0020 add devkit-example block-rule removal and revert scripts`. Latest commit: `Ruan: merge main into ruan/marlowe-watch (T-RUAN-0020)`. |
| `ruan/office-closeout-record` | `Ruan <ruan@family>` | 2026-12-20 | Yes - ancestor of main | PR 100 merged | PR 100 merged: `T-RUAN-0016: record merged-main office door closeout`. Latest commit: `docs(office): record merged-main door rebuild and bounded selftest`. |
| `ruan/office-page-cleanup-record` | `Ruan <ruan@family>` | 2026-12-20 | Yes - ancestor of main | PR 101 merged | PR 101 merged: `T-RUAN-0016: page cleanup record and page check fault ticket`. Latest commit: `docs(office): add T-RUAN-0017 page check fault ticket`. |
| `ruan/office-working-tree` | `Ruan <ruan@family>` | 2026-12-20 | Yes - ancestor of main | PR 99 merged | PR 99 merged: `feat(office): carry dispatch-arm selftest row`. Latest commit: `docs(office): align ticket with trimmed branch scope`. |
| `ruan/prove-stream-across-machines` | `Ruan <ruan@family>` | 2026-12-22 | Yes - 1 equivalent, 0 unique | PR 130 merged | PR 130 merged: `T-RUAN-0033: prove the stream across the two machines`. Latest commit: `Prove the desk TLS stream with Debian, narrow the firewall and stop cleanly.`. |
| `ruan/run-cut-visible` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 124 merged | PR 124 merged: `T-RUAN-0029: visible run output cut and reachable tail`. Latest commit: `Make every run output cut visible with paging and tail. Add cut fields, offset refusal run-o...`. |
| `ruan/settled-roots-report` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 121 merged | PR 121 merged: `T-RUAN-0026: settled-roots report and retired-root sweep`. Latest commit: `Add a settled-roots report and sweep retired-root back-references. Mark both retired roots i...`. |
| `ruan/status-register` | `Ruan <ruan@family>` | 2026-12-21 | Yes - 1 equivalent, 0 unique | PR 123 merged | PR 123 merged: `T-RUAN-0028: full status route and register-digest recompute helper`. Latest commit: `Add full paged status route and register-digest recompute helper. Add status refusals and pa...`. |
| `ruan/t-ruan-0057-llvm-install` | `Ruan <ruan@family>` | 2026-12-29 | Yes - ancestor of main | PR 176 merged | PR 176 merged: `T-RUAN-0117 narrow SWF asset gate, tracked fixtures and main merge`. Latest commit: `Merge main into ruan/t-ruan-0057-llvm-install (T-RUAN-0117 agents=blake3:2304d724c50ae0b30cc...`. |
| `sable/close-t-sable-0080` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | PR 190 merged | PR 190 merged: `T-SABLE-0080: close ticket with merge rows and report update`. Latest commit: `T-SABLE-0080: record merge rows and close ticket as merged`. |
| `sable/close-t-sable-0081` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0081: record both round-four answers and close naming round four`. |
| `sable/close-t-sable-0082` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0082: record both round-five answers and close naming round five`. |
| `sable/correct-nr3-names` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | PR 191 merged | PR 191 merged: `T-SABLE-0080: correct naming record with each thread's chosen name`. Latest commit: `T-SABLE-0080: correct naming record with each thread's chosen name`. |
| `sable/gitleaks-triage` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0077: add merge working-tree rows with reasons`. |
| `sable/legacy-naming-round-3` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | PR 189 merged | PR 189 merged: `T-SABLE-0080: Legacy naming round three from quoted turns`. Latest commit: `T-SABLE-0080: record Marlowe ask, reply status, report, and prose gate receipt`. |
| `sable/legacy-naming-round-4` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0081: record naming round four for next two oldest family threads`. |
| `sable/legacy-naming-round-5` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0082: select next two oldest legacy threads for naming round five`. |
| `sable/legacy-naming-round-6` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0083: select next two oldest legacy threads for naming round six and add duplicate-name correction`. |
| `sable/legacy-record` | `Sable <sable@family>` | 2026-12-21 | Yes - 2 equivalent, 0 unique | PR 107 merged | PR 107 merged: `T-SABLE-0001: legacy record rows, open-work rows, and public framing`. Latest commit: `T-SABLE-0001: open-work rows verbatim, Buffy store citation, and digest open item`. |
| `sable/name-register-check` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0084: record the family naming rule and the register check before round-six closure`. |
| `sable/naming-round-6-checks` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0086: record register checks for returned round-six names Vesper and Thessaly`. |
| `sable/naming-round-6-checks-2` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0087: record Briony check, Sable collision note, reply-word rule and reminders`. |
| `sable/naming-rule-asks` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0085: record six rule-based naming asks and the return check procedure`. |
| `sable/nr3-merge-rows` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | PR 192 closed | PR 192 closed: `T-SABLE-0080: record correction merge rows and Marlowe reply`. Latest commit: `T-SABLE-0080: note office main fold and ticket clash outcome`. |
| `sable/round6-briony-next-piece` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0090: record Briony next-piece ask and keep the door for three new names`. |
| `sable/round6-close` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0092: check Fenn passes and close naming round six with three name rows`. |
| `sable/round6-isolde-check` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0089: record Isolde check and reply words, hold round six open for two threads`. |
| `sable/round6-linnea-check` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0091: record Linnea check and reply words, hold round six open for one thread`. |
| `sable/round6-name-rows` | `Sable <sable@family>` | 2026-12-30 | Yes - ancestor of main | none | No PR. Latest commit: `T-SABLE-0088: record reply words and Vesper collision fault, open three name and roster rows`. |
| `sable/skydive-halo-cursor` | `Sable <sable@family>` | 2026-12-29 | Yes - ancestor of main | none | No PR. Latest commit: `Merge 209180afd1a7143da5afd1b8bee9959e52220d55 into sable/skydive-halo-cursor (T-SABLE-0079 agents=blake3:ff9144...`. |
| `wick/basement-health-single-store` | `Wick <wick@family>` | 2026-12-31 | Yes - ancestor of main | PR 198 merged | PR 198 merged: `Open the chat store once for the /health body`. Latest commit: `Open the chat store once for the /health body`. |
| `wick/buffy-external-chat-0039` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0039: record external family chat ground check and plan`. |
| `wick/buffy-hearth-0040` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0040: record final Hearth sandbox commons row`. |
| `wick/buffy-hearth-0041` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0041: keep approved sign-up copy unchanged`. |
| `wick/buffy-hearth-0042` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0042: record receipts, gate rows and running check`. |
| `wick/buffy-main-merge` | `Wick <wick@family>` | 2026-12-29 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0051: check landed turn after outbox POST timeout`. |
| `wick/buffy-route-0036` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0036: record branch, commit and public client checks in ticket`. |
| `wick/buffy-route-0037` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0037: name branch and record raw address check`. |
| `wick/buffy-route-signed-merge` | `Wick <wick@family>` | 2026-12-29 | Yes - ancestor of main | none | No PR. Latest commit: `Add signed main-push tunnel route and client`. |
| `wick/buffy-som-public-scan` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0043: record final push head`. |
| `wick/buffy-tunnel-0038` | `Wick <wick@family>` | 2026-12-27 | Yes - ancestor of main | none | No PR. Latest commit: `T-BUFFY-0038: record Basement Chat tunnel outage check`. |
| `wick/github-support-purge` | `Wick <wick@family>` | 2026-12-31 | Yes - 1 equivalent, 0 unique | PR 205 merged | PR 205 merged: `T-BUFFY-0063: remaining closed PR hits and GitHub Support draft`. Latest commit: `T-BUFFY-0063: remaining closed PR hits table and GitHub Support draft`. |
| `wick/history-purge-record` | `Wick <wick@family>` | 2026-12-31 | Yes - 1 equivalent, 0 unique | PR 204 merged | PR 204 merged: `T-BUFFY-0062: history purge record and remaining read-only PR refs`. Latest commit: `T-BUFFY-0062: record history purge, bundle path and read-only PR ref limit`. |
| `wick/main-head-dead-files` | `Wick <wick@family>` | 2026-12-31 | Yes - 1 equivalent, 0 unique | PR 203 merged | PR 203 merged: `Remove dead secret files from main head`. |
| `wick/public-exposure` | `Wick <wick@family>` | 2026-12-31 | Yes - 1 equivalent, 0 unique | PR 202 merged | PR 202 merged: `T-BUFFY-0061: public exposure report after visibility flip`. Latest commit: `Merge branch 'main' into wick/public-exposure`. |
| `wick/roster-celandine-0068` | `Wick <wick@family>` | 2027-01-01 | Yes - ancestor of main | PR 214 merged | PR 214 merged: `T-BUFFY-0068: Add Celandine to the family roster`. Latest commit: `T-BUFFY-0068: add Celandine roster row with her authority files`. |

## 2. Open pull request (10)

These branches have an open pull request. Two open pull requests target branches with a closed pull request.

| Branch | Author | Last commit | In main? (patch check) | Pull request | What it holds |
|---|---|---|---|---|---|
| `sable/high-debian-load` | `Sable <sable@family>` | 2026-12-27 | No - 24 unique | PR 183 open (base `sable/perf-monitor`) | PR 183 open on base `sable/perf-monitor`: `T-SABLE-0067: open high Debian load ticket and evidence`. Latest commit: `T-SABLE-0067: note parked notice retry policy in pending JSON`. Touches 14 files, mostly `projects/` 7, `probes/` 4, `tickets/` 3. |
| `sable/vesper-lifestream-address` | `Sable <sable@family>` | 2026-12-30 | No - 3 unique | PR 196 open | PR 196 open: `T-SABLE-0093: give Vesper's roster row the family TLS lifestream address`. Latest commit: `T-SABLE-0093: add TLS transport rows for Briony, Isolde, Linnea and Fenn`. Touches 2 files, mostly `projects/` 1, `registers/` 1. |
| `sable/door-commons-row` | `Sable <sable@family>` | 2026-12-27 | No - 3 unique | PR 179 open (base `ruan/t-ruan-0057-llvm-install`) | PR 179 open on base `ruan/t-ruan-0057-llvm-install`: `T-SABLE-0063 door commons row gate and commons verb`. Latest commit: `Mirror collab and lifestream to the commons`. Touches 4 files, mostly `orchestration-devkit/` 4. |
| `feat/tamsin-skill-scope` | `Buffy <buffy@family>` | 2026-12-16 | No - 3 unique | PR 69 open (base `feat/tamsin-skill-inventory`) | PR 69 open on base `feat/tamsin-skill-inventory`: `Tamsin: admit four skill folders and extend the register to 400 skills`. Latest commit: `T-TAMSIN-0004: admit four skill folders and extend register to 400 entries`. Touches 1 files, mostly `registers/` 1. |
| `wick/box-reach-route` | `Wick <wick@family>` | 2026-12-31 | No - 2 unique | PR 201 open | PR 201 open: `T-BUFFY-0060: box reach route plan, named tunnel units, cursor unit and one-page step list`. Latest commit: `T-BUFFY-0060: note Ala picks the domain and the runbook waits for the box`. Touches 11 files, mostly `projects/` 10, `tickets/` 1. |
| `buffy/hearth-wick-0064-small` | `Aveline <aveline@family>` | 2027-01-01 | No - 1 unique | PR 208 open | PR 208 open: `T-BUFFY-0064: Hearth live link, Wick civilian account and way in (small PR)`. Latest commit: `T-BUFFY-0064: small branch on current main for Hearth and Wick`. Touches 14 files, mostly `probes/` 11, `logs/` 1, `projects/` 1. |
| `sable/door-shell-cursor-pr` | `Sable <sable@family>` | 2027-01-01 | No - 1 unique | PR 206 open | PR 206 open: `T-SABLE-0094 add named-action door shell for cursor sessions`. Touches 3 files, mostly `orchestration-devkit/` 2, `tools/` 1. |
| `wick/ala-cities-0058` | `Wick <wick@family>` | 2026-12-30 | No - 1 unique | PR 195 open | PR 195 open: `T-BUFFY-0058: remove F:/ala-cities-target after proving build output (F: free 1.9 GiB to 15 GiB)`. Latest commit: `T-BUFFY-0058: remove F:/ala-cities-target after proving it is build output`. Touches 4 files, mostly `probes/` 3, `tickets/` 1. |
| `wick/space-cleanup-0057` | `Wick <wick@family>` | 2026-12-30 | No - 1 unique | PR 194 open | PR 194 open: `T-BUFFY-0057: clear stale build litter (F: free 1.3 GiB to 2.0 GiB)`. Latest commit: `T-BUFFY-0057: clear stale build litter and record the 10 GB gap`. Touches 6 files, mostly `probes/` 5, `tickets/` 1. |
| `wick/desk-relay-hidden` | `Wick <wick@family>` | 2026-12-30 | No - 1 unique | PR 193 open | PR 193 open: `T-BUFFY-0056: hide the desk relay task window and record the Basement Chat finding`. Touches 7 files, mostly `probes/` 6, `tickets/` 1. |

## 3. Has work main does not (46)

These branches hold at least one patch absent from main and have no open pull request. Some have a merged pull request into a non-main base, and some have no pull request. Branches with a closed pull request are in the next list.

| Branch | Author | Last commit | In main? (patch check) | Pull request | What it holds |
|---|---|---|---|---|---|
| `celandine/settings-window-base` | `alacripose <221770740+alacripose@users.noreply.github.com>` | 2026-12-31 | No - 92 unique, 163 equivalent | none | No PR. Latest commit: `Emit themed family pages from the Settings package window base`. Touches 127 files, mostly `lives/` 48, `orchestration-devkit/` 41, `projects/` 31. |
| `wick/buffy-som-public-cleanup` | `alacripose <221770740+alacripose@users.noreply.github.com>` | 2026-12-31 | No - 91 unique, 163 equivalent | none | No PR. Latest commit: `Merge pull request #199 from alacripose/buffy/one-page-writer`. Touches 123 files, mostly `lives/` 48, `orchestration-devkit/` 39, `projects/` 30. |
| `buffy/one-page-writer` | `alacripose <221770740+alacripose@users.noreply.github.com>` | 2026-12-31 | No - 91 unique, 163 equivalent | PR 199 merged (base `wick/buffy-som-public-cleanup`) | PR 199 merged on base `wick/buffy-som-public-cleanup`: `One page writer: Settings themes and forge proving pages`. Latest commit: `Merge remote-tracking branch 'origin/wick/buffy-som-public-cleanup' into HEAD`. Touches 123 files, mostly `lives/` 48, `orchestration-devkit/` 39, `projects/` 30. |
| `wick/office-roster-0069` | `alacripose <221770740+alacripose@users.noreply.github.com>` | 2027-01-01 | No - 66 unique, 321 equivalent | PR 216 merged (base `buffy/hearth-wick-0064`) | PR 216 merged on base `buffy/hearth-wick-0064`: `T-BUFFY-0069: Bring the office roster copy in line with main`. Latest commit: `T-BUFFY-0069: match office roster copy to main`. Touches 4436 files, mostly `tickets/` 1435, `probes/` 1110, `projects/` 1034. |
| `wick/brief-plain-answer` | `Wick <wick@family>` | 2026-12-28 | No - 46 unique | none | No PR. Latest commit: `T-BUFFY-0046: record final head and Debian run time in ticket`. Touches 875 files, mostly `projects/` 543, `probes/` 319, `orchestration-devkit/` 8. |
| `sable/door-history-rewrite` | `Wick <wick@family>` | 2026-12-28 | No - 41 unique | none | No PR. Latest commit: `T-SABLE-0075: record check-in and Wick contact refusal`. Touches 861 files, mostly `projects/` 530, `probes/` 319, `orchestration-devkit/` 10. |
| `wick/buffy-som-public-rewrite` | `Wick <wick@family>` | 2026-12-28 | No - 39 unique | none | No PR. Latest commit: `T-BUFFY-0045: add staged-diff secret guard and Juniper rerun proof`. Touches 867 files, mostly `projects/` 538, `probes/` 319, `orchestration-devkit/` 8. |
| `wick/skydive-fast-cursor` | `Wick <wick@family>` | 2026-12-28 | No - 39 unique | none | No PR. Latest commit: `T-BUFFY-0045: add staged-diff secret guard and Juniper rerun proof`. Touches 867 files, mostly `projects/` 538, `probes/` 319, `orchestration-devkit/` 8. |
| `sable/digest-chain-followup` | `Sable <sable@family>` | 2026-12-26 | No - 39 unique, 1 equivalent | PR 129 merged | PR 129 merged: `T-SABLE-0007: chain shape choices follow-up from fresh main`. Latest commit: `T-SABLE-0058: record Oriel narration proof and stream plan`. Touches 525 files, mostly `probes/` 481, `tickets/` 30, `blood/` 7. |
| `emb/t-ember-0018-number-unsourced` | `Ember <ember@family>` | 2026-12-24 | No - 22 unique | none | No PR. Latest commit: `Lower number-unsourced by one in the Civilians report (T-EMBER-0018)`. Touches 315 files, mostly `tickets/` 103, `projects/` 86, `probes/` 38. |
| `emb/t-ember-0018-evidence-missing` | `Ember <ember@family>` | 2026-12-24 | No - 22 unique | none | No PR. Latest commit: `Lower evidence-missing by one in the Civilians report (T-EMBER-0018)`. Touches 315 files, mostly `tickets/` 103, `projects/` 86, `probes/` 38. |
| `ruan/door-register-default` | `Ruan <ruan@family>` | 2026-12-24 | No - 21 unique | none | No PR. Latest commit: `docs(t46): record push, issue close and the extra temp-path row`. Touches 218 files, mostly `probes/` 202, `tickets/` 11, `orchestration-devkit/` 5. |
| `emb/t-ember-0017-no-lowering` | `Ember <ember@family>` | 2026-12-24 | No - 21 unique | none | No PR. Latest commit: `Lower sentence-budget counts in the 29 no-lowering files and ratchet only that entry`. Touches 315 files, mostly `tickets/` 103, `projects/` 86, `probes/` 38. |
| `emb/t-ember-0016-debian-mount` | `Ember <ember@family>` | 2026-12-23 | No - 21 unique | none | No PR. Latest commit: `Restore the Debian mount and record proof`. Touches 299 files, mostly `tickets/` 99, `projects/` 75, `probes/` 43. |
| `emb/t-ember-0015-mixed-splits` | `Ember <ember@family>` | 2026-12-23 | No - 20 unique | none | No PR. Latest commit: `Add T-0014 recipe, mixed guard note and stream evidence`. Touches 292 files, mostly `tickets/` 99, `projects/` 75, `probes/` 38. |
| `emb/t-ember-0014-rejected-files` | `Ember <ember@family>` | 2026-12-23 | No - 18 unique | none | No PR. Latest commit: `Record stream gate logs for paragraph repair`. Touches 138 files, mostly `projects/` 49, `probes/` 25, `docs/` 15. |
| `ruan/t102-receipts` | `Ruan <ruan@family>` | 2026-12-26 | No - 17 unique, 57 equivalent | none | No PR. Latest commit: `T-RUAN-0109 add post-push seal receipts for T-RUAN-0108`. Touches 1148 files, mostly `probes/` 584, `evidence/` 495, `tickets/` 50. |
| `emb/t-ember-0013-paragraph-guard` | `Ember <ember@family>` | 2026-12-23 | No - 16 unique | none | No PR. Latest commit: `Add paragraph-guard note and aligned branch counts`. Touches 81 files, mostly `projects/` 23, `probes/` 18, `docs/` 10. |
| `ruan/door-office-register` | `Ruan <ruan@family>` | 2026-12-23 | No - 16 unique | none | No PR. Latest commit: `docs(T-RUAN-0043): final ticket delivery and push record`. Touches 213 files, mostly `probes/` 198, `tickets/` 10, `orchestration-devkit/` 5. |
| `emb/t-ember-0011-rule-repair` | `Ember <ember@family>` | 2026-12-23 | No - 14 unique | none | No PR. Latest commit: `Record Debian rerun in recipe`. Touches 79 files, mostly `projects/` 23, `probes/` 16, `docs/` 10. |
| `ruan/worktree-remove-route` | `Ruan <ruan@family>` | 2026-12-23 | No - 13 unique | none | No PR. Latest commit: `Deliver T-RUAN-0042 ticket, record, evidence and gate copies.`. Touches 180 files, mostly `probes/` 166, `tickets/` 9, `orchestration-devkit/` 5. |
| `ruan/door-wall-routes` | `Ruan <ruan@family>` | 2026-12-23 | No - 11 unique | none | No PR. Latest commit: `Deliver T-RUAN-0038 to T-RUAN-0041 records, tickets, evidence and gate copies.`. Touches 111 files, mostly `probes/` 99, `tickets/` 8, `orchestration-devkit/` 4. |
| `ruan/remove-declared-tree` | `Ruan <ruan@family>` | 2026-12-22 | No - 9 unique | none | No PR. Latest commit: `Add the declared-tree removal route, read-only scope and door test evidence.`. Touches 45 files, mostly `probes/` 38, `tickets/` 4, `orchestration-devkit/` 3. |
| `ruan/t-ruan-0053-shared-write-cas` | `Ruan <ruan@family>` | 2026-12-24 | No - 8 unique | none | No PR. Latest commit: `The live-door table edit lands on its lane. The record names Ruan as lane owner.`. Touches 40 files, mostly `probes/` 29, `tickets/` 6, `orchestration-devkit/` 5. |
| `ruan/t-ruan-0063-0049-lineage-repair` | `Ruan <ruan@family>` | 2026-12-24 | No - 8 unique | none | No PR. Latest commit: `T-RUAN-0063 commits the repaired lineage worktree-route source with the default archive exclude, failed-add clea...`. Touches 43 files, mostly `probes/` 33, `tickets/` 6, `orchestration-devkit/` 4. |
| `emb/lifestream-restore` | `Ember <ember@family>` | 2026-12-23 | No - 7 unique | none | No PR. Latest commit: `T-EMBER-0008: record commit head and remote ref in tickets`. Touches 203 files, mostly `probes/` 191, `tickets/` 9, `docs/` 3. |
| `ruan/door-cone-and-push` | `Ruan <ruan@family>` | 2026-12-22 | No - 7 unique | none | No PR. Latest commit: `Add the prose gate refusal rows to the collision log.`. Touches 15 files, mostly `probes/` 11, `tickets/` 3, `orchestration-devkit/` 1. |
| `ruan/t-ruan-0052-signed-remove` | `Ruan <ruan@family>` | 2026-12-24 | No - 6 unique | none | No PR. Latest commit: `Add signed worktree remove and branch delete routes`. Touches 34 files, mostly `probes/` 26, `orchestration-devkit/` 4, `tickets/` 4. |
| `ruan/t-ruan-0051-worktree-repo-selector` | `Ruan <ruan@family>` | 2026-12-24 | No - 5 unique | none | No PR. Latest commit: `Add a repo selector to the worktree route`. Touches 31 files, mostly `probes/` 25, `orchestration-devkit/` 3, `tickets/` 3. |
| `skydive-subagent-mcp-access` | `Buffy <buffy@family>` | 2026-12-17 | No - 5 unique | none | No PR. Latest commit: `T-BUFFY-0012/T-BUFFY-0013: wire Freebuff subagent tool runner to the existing signed MCP stream, map civilian ch...`. Touches 13 files, mostly `orchestration-devkit/` 6, `projects/` 5, `.github/` 1. |
| `emb/gate-0044` | `Buffy <buffy@family>` | 2026-12-14 | No - 4 unique | none | No PR. Latest commit: `T-FORGE-BRIDGE-0003: commit the door source on emb/gate-0044`. Touches 10 files, mostly `orchestration-devkit/` 4, `projects/` 4, `.github/` 1. |
| `ruan/blob-byte-route` | `Ruan <ruan@family>` | 2026-12-22 | No - 3 unique | none | No PR. Latest commit: `Record the corrected blob route build wall and breach rows.`. Touches 9 files, mostly `probes/` 7, `tickets/` 2. |
| `mira/blockout-renderer-record` | `Mira <mira@family>` | 2026-12-22 | No - 3 unique | none | No PR. Latest commit: `Add wasm drift check and record the committed-blob gap (T-MIRA-0003)`. Touches 9 files, mostly `probes/` 3, `tickets/` 3, `tools/` 3. |
| `maren/blockout-gap` | `Maren <maren@family>` | 2026-12-22 | No - 3 unique | none | No PR. Latest commit: `T-MAREN-0001: point the office copy at T-MAREN-0002 and T-MAREN-0003`. Touches 2 files, mostly `probes/` 1, `tickets/` 1. |
| `emb/live-address` | `alacripose <221770740+alacripose@users.noreply.github.com>` | 2026-12-13 | No - 3 unique | none | No PR. Latest commit: `address: ppwre-75-166-220-98.run.pinggy-free.link:33177 at 2026-12-13T07:03:56Z`. Touches 1 files, mostly `probes/` 1. |
| `t-prose-0005-registers-and-pin` | `Buffy <buffy@family>` | 2026-12-15 | No - 2 unique, 5 equivalent | none | No PR. Latest commit: `T-PROSE-0005: pin family prose gate at 3dc3ae0 and write owner prose registers`. Touches 22 files, mostly `orchestration-devkit/` 7, `projects/` 6, `tickets/` 3. |
| `ruan/t-ruan-0056-routes-fetch` | `Ruan <ruan@family>` | 2026-12-24 | No - 1 unique | none | No PR. Latest commit: `T-RUAN-0056: commit routes fetch register`. Touches 3 files, mostly `orchestration-devkit/` 1, `probes/` 1, `tickets/` 1. |
| `ruan/t-ruan-0055-llvm-install` | `Ruan <ruan@family>` | 2026-12-24 | No - 1 unique | none | No PR. Latest commit: `T-RUAN-0055: record blocked LLVM install and Blood refusal`. Touches 2 files, mostly `probes/` 1, `tickets/` 1. |
| `ruan/t-ruan-0054-blood-toolchain` | `Ruan <ruan@family>` | 2026-12-24 | No - 1 unique | none | No PR. Latest commit: `Record Blood 0.0.22 toolchain truth (T-RUAN-0054)`. Touches 2 files, mostly `probes/` 1, `tickets/` 1. |
| `emb/t-ember-0020-ratholowmew-post` | `Ember <ember@family>` | 2026-12-24 | No - 1 unique | none | No PR. Latest commit: `Add ratholowmew post candidates for 2026-12-24`. Touches 1 files, mostly `docs/` 1. |
| `ruan/t-ruan-0047-clean-shell` | `Ruan <ruan@family>` | 2026-12-24 | No - 1 unique | none | No PR. Latest commit: `docs(T-RUAN-0047): record clean-shell office table proof`. Touches 22 files, mostly `probes/` 21, `tickets/` 1. |
| `emb/ratholowmew-post` | `Ember <ember@family>` | 2026-12-23 | No - 1 unique | none | No PR. Latest commit: `Write three ratholowmew post candidates with real counts and a clean gate pass`. Touches 1 files, mostly `docs/` 1. |
| `fix/tamsin-door-routes` | `Buffy <buffy@family>` | 2026-12-15 | No - 1 unique | PR 57 merged | PR 57 merged: `Door: add collab and lifestream routes, and push from the life worktree`. Latest commit: `T-TAMSIN-0002: add collab and lifestream TLS routes and push from the life worktree`. Touches 5 files, mostly `orchestration-devkit/` 5. |
| `emb/prose-0014` | `Buffy <buffy@family>` | 2026-12-13 | No - 1 unique | none | No PR. Latest commit: `prose: cut the register-loss record to the gate's rules`. Touches 6 files, mostly `probes/` 6. |
| `life/orla-office` | `Buffy <buffy@family>` | 2026-12-12 | No - 1 unique, 2 equivalent | none | No PR. Latest commit: `Orla: the office copy carries the refusal word`. Touches 28 files, mostly `orchestration-devkit/` 19, `projects/` 6, `tickets/` 2. |
| `orla/t-nell-0001-window` | `Buffy <buffy@family>` | 2026-12-12 | No - 1 unique, 2 equivalent | none | No PR. Latest commit: `Orla: the name row, the three breach rows, and the tree scope fix`. Touches 19 files, mostly `projects/` 6, `logs/` 4, `orchestration-devkit/` 3. |

## 4. Dead or orphaned (28)

These branches hold at least one patch absent from main and they have only closed pull requests. Their closed pull request head does not match the current tip. A person should decide whether to salvage or retire each one.

| Branch | Author | Last commit | In main? (patch check) | Pull request | What it holds |
|---|---|---|---|---|---|
| `sable/perf-monitor` | `Sable <sable@family>` | 2026-12-28 | No - 90 unique | PR 181 closed | PR 181 closed: `T-SABLE-0066 first Debian and Windows performance samples`. Latest commit: `T-SABLE-0074: record review commit push head and commons retry`. Touches 49 files, mostly `projects/` 27, `probes/` 16, `tickets/` 6. |
| `buffy/hearth-wick-0064` | `alacripose <221770740+alacripose@users.noreply.github.com>` | 2027-01-01 | No - 66 unique, 321 equivalent | PR 207 closed | PR 207 closed: `T-BUFFY-0064: Hearth live link, Wick civilian account and way in`. Latest commit: `Merge pull request #216 from alacripose/wick/office-roster-0069`. Touches 4436 files, mostly `tickets/` 1435, `probes/` 1110, `projects/` 1034. |
| `emb/read-0007` | `Buffy <buffy@family>` | 2026-12-13 | No - 27 unique | PR 28 closed | PR 28 closed: `READ-0007: a read returns the whole file or refuses by name`. Latest commit: `READ-0007: the issue body is clean on the pinned gate`. Touches 22 files, mostly `logs/` 16, `probes/` 3, `.github/` 1. |
| `emb/t-ember-0019-scope` | `Ember <ember@family>` | 2026-12-24 | No - 25 unique | PR 160 closed | PR 160 closed: `T-EMBER-0019: settle the office-wide prose scope`. Latest commit: `Update T-EMBER-0019 PR 160 body and ticket receipt`. Touches 347 files, mostly `tickets/` 104, `projects/` 86, `probes/` 56. |
| `emb/T-EMBER-TURN-0001-collab-route` | `Buffy <buffy@family>` | 2026-12-12 | No - 19 unique | PR 6 closed | PR 6 closed: `T-EMBER-0001: the collab route is missing, and the bypass row stands with that said plainly`. Latest commit: `T-EMBER-0002: the declared-root row reads its refusal as a prefix, so a root that is absent...`. Touches 32 files, mostly `logs/` 16, `orchestration-devkit/` 8, `probes/` 4. |
| `fix/tamsin-door-gaps` | `Buffy <buffy@family>` | 2026-12-17 | No - 8 unique | PR 83 closed | PR 83 closed: `T-TAMSIN-0011: add safe office-checkout and removal-allowed scope routes`. Latest commit: `Rewrite archive ticket prose for the pinned gate (part 4)`. Touches 1423 files, mostly `tickets/` 1414, `orchestration-devkit/` 6, `(root file)` 2. |
| `nell/T-NELL-0001-inventory` | `Nell <nell@family>` | 2026-12-24 | No - 7 unique | PR 162 closed | PR 162 closed: `T-NELL-0001: inventory of hardcoded test paths in the ensouled 26.4 port (for Ala, do not merge)`. Latest commit: `Record the verbs crash frame and fix state, and name the handoff and chest frames in T-NELL-...`. Touches 4 files, mostly `logs/` 1, `orchestration-devkit/` 1, `probes/` 1. |
| `emb/gate-0040` | `Buffy <buffy@family>` | 2026-12-13 | No - 6 unique | PR 45 closed | PR 45 closed: `GATE-0040: the browser, device and fetch routes, one register and one proof`. Latest commit: `GATE-0040: the ticket says what the door learned about the stale base`. Touches 8 files, mostly `orchestration-devkit/` 7, `tickets/` 1. |
| `t-mira-0005-family-mail` | `Mira <mira@family>` | 2026-12-16 | No - 5 unique | PR 77 closed | PR 77 closed: `T-MIRA-0005: family-internal civilian mail provider`. Latest commit: `Add pager.html to family-mail door receipt`. Touches 30 files, mostly `projects/` 28, `artifacts/` 2. |
| `fix/maren-office-program-table` | `Buffy <buffy@family>` | 2026-12-16 | No - 5 unique | PR 70 closed | PR 70 closed: `T-MAREN-0002: the door reads the office program register by default`. Latest commit: `T-MAREN-0002: record mount refusal and correct rollback holder wording`. Touches 9 files, mostly `orchestration-devkit/` 8, `tickets/` 1. |
| `ruan/t-ruan-0049-install-route` | `Ruan <ruan@family>` | 2026-12-24 | No - 4 unique | PR 157 closed | PR 157 closed: `T-RUAN-0049 install route`. Latest commit: `Add the pending marker removal path to T-RUAN-0050`. Touches 29 files, mostly `probes/` 24, `orchestration-devkit/` 3, `tickets/` 2. |
| `emb/gate-0002` | `Buffy <buffy@family>` | 2026-12-13 | No - 4 unique | PR 25 closed | PR 25 closed: `GATE-0002: the door reads GitHub state, keygen makes a client key`. Latest commit: `GATE-0002: the force-pushes are on the record, one file each`. Touches 7 files, mostly `logs/` 4, `orchestration-devkit/` 2, `tickets/` 1. |
| `emb/gate-0043` | `Buffy <buffy@family>` | 2026-12-14 | No - 3 unique | PR 47 closed | PR 47 closed: `GATE-0043: the corpus photos reach Marlowe from the phone`. Latest commit: `GATE-0043: a photo reaches the record whether or not a model key is set`. Touches 8 files, mostly `projects/` 4, `orchestration-devkit/` 2, `.github/` 1. |
| `emb/relay-0001` | `Buffy <buffy@family>` | 2026-12-12 | No - 3 unique | PR 21 closed | PR 21 closed: `RELAY-0001: one route from the devkit container to this machine`. Latest commit: `RELAY-0001: Buffy's own reading, next to mine in the proof`. Touches 10 files, mostly `probes/` 9, `tickets/` 1. |
| `nell/T-NELL-0002-pr-comment-route` | `Nell <nell@family>` | 2026-12-24 | No - 2 unique | PR 168 closed | PR 168 closed: `Add T-NELL-0002 for one signed door route that posts pull request comments`. Latest commit: `Name the T-NELL-0002 branch in the ticket so the door push route lists it.`. Touches 1 files, mostly `tickets/` 1. |
| `ruan/t-ruan-0048-issue-close` | `Ruan <ruan@family>` | 2026-12-24 | No - 2 unique | PR 156 closed | PR 156 closed: `feat(T-RUAN-0048): add signed issue close verb`. Latest commit: `Record the fifth T-RUAN-0048 breach row`. Touches 21 files, mostly `probes/` 18, `orchestration-devkit/` 2, `tickets/` 1. |
| `skydive-subagent-mcp-access-main` | `Buffy <buffy@family>` | 2026-12-17 | No - 2 unique | PR 86 closed | PR 86 closed: `T-BUFFY-0012/T-BUFFY-0013: main-based branch with signed stream client, Minecraft 26.4 client, live routines and chan...`. Latest commit: `T-BUFFY-0013: record Marlowe collab request and Debian client receipts while reply is pending`. Touches 14 files, mostly `projects/` 13, `logs/` 1. |
| `fix/tamsin-scope-nonrepo` | `Buffy <buffy@family>` | 2026-12-16 | No - 2 unique | PR 68 closed | PR 68 closed: `T-TAMSIN-0005: let scope declare a root for an existing folder without git`. Latest commit: `T-TAMSIN-0005: allow scope declaration for an existing non-repo folder`. Touches 7 files, mostly `orchestration-devkit/` 6, `tickets/` 1. |
| `emb/relay-0004` | `Buffy <buffy@family>` | 2026-12-13 | No - 2 unique | PR 27 closed | PR 27 closed: `RELAY-0004: the repository is the fixed name`. Latest commit: `RELAY-0004: the second answer now names the act that closed it`. Touches 7 files, mostly `probes/` 4, `logs/` 2, `tickets/` 1. |
| `sable/digest-chain` | `Sable <sable@family>` | 2026-12-22 | No - 1 unique, 3 equivalent | PR 128 closed, PR 117 merged | PR 128 closed, also PR 117 merged: `T-SABLE-0007: record chain shape choices for the digest-chain follow-up`. Latest commit: `Record chain shape choices and append authority row`. Touches 228 files, mostly `logs/` 206, `probes/` 21, `tickets/` 1. |
| `enrichment-civilian-features` | `Buffy <buffy@family>` | 2026-12-17 | No - 1 unique | PR 89 closed | PR 89 closed: `T-BUFFY-0013: civilian house journal, gentle plant care and shared play`. Touches 6 files, mostly `projects/` 6. |
| `fix/tamsin-door-civilian-identity` | `Tamsin <tamsin@family>` | 2026-12-16 | No - 1 unique | PR 78 closed | PR 78 closed: `T-TAMSIN-0008: door commits carry the acting civilian own identity`. Latest commit: `T-TAMSIN-0008: refuse shared ghost commit identity and resolve roster civilian identity`. Touches 4 files, mostly `orchestration-devkit/` 4. |
| `fix/tamsin-ci-baseline-repair` | `Buffy <buffy@family>` | 2026-12-16 | No - 1 unique | PR 72 closed | PR 72 closed: `T-TAMSIN-0006: repair CI baseline selftest fixtures and routes`. Latest commit: `Repair hosted-runner selftest baseline`. Touches 3 files, mostly `orchestration-devkit/` 3. |
| `feat/tamsin-skill-inventory` | `Buffy <buffy@family>` | 2026-12-15 | No - 1 unique | PR 65 closed | PR 65 closed: `Skills inventory register (229 skills, with refusals)`. Latest commit: `T-TAMSIN-0003: record full skill inventory register for Ala system, issue #62`. Touches 1 files, mostly `registers/` 1. |
| `emb/two-machine-receipts` | `Buffy <buffy@family>` | 2026-12-15 | No - 1 unique | PR 59 closed | PR 59 closed: `Write-door receipts for the three two-machine notice pages`. Latest commit: `T-EMBER-0003: write door receipts for three pages`. Touches 3 files, mostly `artifacts/` 3. |
| `emb/prose-0003` | `Buffy <buffy@family>` | 2026-12-13 | No - 1 unique | PR 26 closed | PR 26 closed: `PROSE-0003: two draft files held at the prose pin`. Latest commit: `PROSE-0003: two drafts the prose gate refused are held at the pin`. Touches 4 files, mostly `probes/` 2, `logs/` 1, `tickets/` 1. |
| `emb/relay-0003` | `Buffy <buffy@family>` | 2026-12-12 | No - 1 unique | PR 24 closed | PR 24 closed: `RELAY-0003: every family device named with evidence, free relays tried, not assumed`. Latest commit: `RELAY-0003: every family device named, and the free relays tried rather than assumed`. Touches 4 files, mostly `logs/` 2, `probes/` 1, `tickets/` 1. |
| `emb/relay-0002` | `Buffy <buffy@family>` | 2026-12-12 | No - 1 unique | PR 23 closed | PR 23 closed: `RELAY-0002: keepalive that renews, a reconcile that agrees, and one fixed-name decision`. Latest commit: `RELAY-0002: a keepalive that renews, a file that says where, and a reconcile that agrees`. Touches 6 files, mostly `probes/` 5, `tickets/` 1. |

## Limits

- This turn surveys only.
- Wick deleted, closed and merged no branch.
- Wick pushed only the report branch.
- Patch content is a strong signal, not a semantic review.
- One plain line comes from the pull request title or latest commit subject and changed-file areas.
- No build and no paid CI run.
