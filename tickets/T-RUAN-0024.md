# T-RUAN-0024: contour probe pages decision round one

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/contour-probes-round-1` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `4e00f5ceff678a59be3c03278456ebcdd4fba537` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian, not Ala. Her pronouns are she and her. Ruan is he and him.

Buffy asked Ruan to settle the three contour probe pages with recorded decisions.

- She asked Ruan to find every place that names each page through the door.
- She asked Ruan to class each page as `retire`, `give-runtime` or `gap`.
- She asked Ruan not to touch pins or the family group line.
- She asked Ruan to write this ticket, one evidence jsonl and one pull request.

Contract: `development_contract.md` revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

| Carried decision | Detail |
|---|---|
| Bridge page gap | Leave `projects/hero-retarget-workbench-family-bridge/site/index.html` unchanged. Nested repo `projects/hero-retarget-workbench-family-bridge`, branch `refactor/T-WORKBENCH-0003-bridge-page-content`. Page receipt `blake3:77f2a0960b10b0fd4faf77064f7f7eb4f16df8315156988e753ac0e5cde037a0`. |
| Bridge page handling | Buffy handles that work in that repo's own thread. Ruan does not commit to that branch. |
| Uncapped status route | Later door ticket. Ruan does not build it here. Buffy accepts the full stdout digest proof for the earlier round. |
| Cone removal | Ruan removed `runlogs/civ` from the narrow cone after the merge. |

## Two: governing rules

Office `AGENTS.md` digest: `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`.

```text
Rule of Three: the third pattern instance triggers refactoring and deduplication, never the first or second.
```

- All family reads and acts go through the door from the office root.
- No act uses a temp, tmp or `.work` path.
- Nothing writes to C:.
- The contract read used the `@civilians` suffix on this ticket.
- These pages have no pins file. I do not touch pins or add a pins file.
- I do not edit the family group line.
- The gate pin is `3de8be73c521526792cc28bd4ebb726b8dbbe13e` with sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.
- I never weaken the gate.

## Three: baseline and after

| Item | Value |
|---|---|
| Baseline count | door selftest exit 1, 317/322 held, 5 refused |
| Baseline output | `probes/2026-12-21-ruan-contour-probes/selftest-before.txt`, 39308 bytes, digest `blake3:a7ce903a2ae28ddb9ad6d89a5530c2c26f33a8310c21acf737de475bb91bf0ec` |
| After count | door selftest exit 1, 317/322 held, 5 refused |
| After output | `probes/2026-12-21-ruan-contour-probes/selftest-after.txt`, 39308 bytes, digest `blake3:b5ed29612200e9a01908036104cc4b7b8eb8673843206bebad32de37c126dafb` |
| Free space on F: before | about 2.9 GB |
| Free space on F: after | about 2.9 GB |
| Base main commit | `4e00f5ceff678a59be3c03278456ebcdd4fba537` |
| Worktree branch | `ruan/contour-probes-round-1` |

The door selftest reads the office tree. No page changed, so the refused count stays at 5.

## Four: citations found through the door

Each page stays named in more than one place. The ticket from the earlier round lists all 3 page paths as open gaps. The evidence jsonl on `main` also names each page twice.

| Query and path | Hits | Complete | Digest | What the door found |
|---|---|---|---|---|
| `corrected-document/index.html` in `probes/2026-12-15-ruan-doc-audit` | 18 | true | `blake3:ca9aab011a7e4a1cd8e0692978943c5dc9441548ca7cb2a48fcda11f0be0d3ba` | Audit reports, ticket copies, commit logs and `write-evidence.sh` name the corrected page. |
| `corrected-document-rev4` in `probes/2026-12-15-ruan-doc-audit` | 1 | true | `blake3:30b9bbc27ca44376845f1825819449c5cca994936684355546fdbe915b4cb2cb41` | `gate-rev4-probe.json` line 2 names the rev4 directory. |
| `corrected-document-rev5/index.html` in `probes/2026-12-15-ruan-doc-audit` | 1 | true | `blake3:86c256e18f806a091b0f8628404db91506fd52cb775448ee1baadfb7a8f837ac` | `audit-report.md` line 132 names the probe output path for rev5. |
| `corrected-document` in `tickets` | 3 | true | `blake3:547f6642b98133b3f2e344580a12bf7eed725fa0c0220eda9d3832d6d8bf08b5` | `tickets/T-RUAN-0023.md` lines 111 to 113 name the 3 page paths. |
| `corrected-document-rev4` in `tickets` | 1 | true | `blake3:d4a738943f704de91baa41dcc4d3d8f9291ffc0117a2dd32d7b494b97690fc6c` | `tickets/T-RUAN-0023.md` line 112 names the rev4 page. |
| `corrected-document-rev5` in `tickets` | 1 | true | `blake3:8e15c77f3685bfabfeed576084003c8b9e00ee9336dfece77ac79e71a52c0168` | `tickets/T-RUAN-0023.md` line 113 names the rev5 page. |
| `corrected-document` in `logs` | 0 | true | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | No log row names the pages. |
| `corrected-document` in `orchestration-devkit` | 0 | true | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | No register row or source names the pages. |
| `corrected-document` in `registers` | 0 | true | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | No register index names the pages. |
| `corrected-document` in `evidence` | 0 | true | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | No evidence row names the pages. |
| `corrected-document` in `reports` | 0 | true | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | No report names the pages. |
| `corrected-document` in `probes/2026-12-21-ruan-door-selftest` | 0 | true | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | The old probe directory on disk holds no page name. Git history on `main` still holds the old evidence names. |

```text
probes/2026-12-15-ruan-doc-audit/T-RUAN-0012-updated.md:35
Corrected page: `F:/Documents/civilians/lives/ruan/civilians-doc-audit/docs/evidence/2026-12-15-ruan-civilians-doc-audit/corrected-document/index.html`, rendered through the family landing-page writer
```

```text
probes/2026-12-15-ruan-doc-audit/gate-rev4-probe.json:2
"root": "/mnt/f/Documents/systems_orchestration_manager/probes/2026-12-15-ruan-doc-audit/corrected-document-rev4",
```

```text
probes/2026-12-15-ruan-doc-audit/audit-report.md:132 clause
probe output path `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5/index.html`
```

```text
tickets/T-RUAN-0023.md:111
| `probes/2026-12-15-ruan-doc-audit/corrected-document/index.html` | `page-contour-absent`, digest `blake3:9dfb8829eda29dcc6b27c71f7da5a9cf97a28df6f9e5ce5a01dca562ce0c7b6b` | No pins file and no one-act door route. |
```

```text
tickets/T-RUAN-0023.md:112
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev4/index.html` | `page-contour-absent`, digest `blake3:5b3f36983bd0bbb0430c886567ff0a317ea8f6e6eef21ec6961bef9576f60e5d` | No pins file and no one-act door route. |
```

```text
tickets/T-RUAN-0023.md:113
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5/index.html` | `page-contour-absent`, digest `blake3:a6b4a9942a7ba751f0c1d14bef1b2fe22df0e5215738180d6096e3a4801a592d` | No pins file and no one-act door route. |
```

The selftest audit row also names each page path in its refusal detail.

| Selftest row | Refusal detail |
|---|---|
| `a-family-page-on-disk-is-audited` | `page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\\probes\\2026-12-15-ruan-doc-audit\\corrected-document\\index.html)` |
| `a-family-page-on-disk-is-audited` | `page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\\probes\\2026-12-15-ruan-doc-audit\\corrected-document-rev4\\index.html)` |
| `a-family-page-on-disk-is-audited` | `page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\\probes\\2026-12-15-ruan-doc-audit\\corrected-document-rev5\\index.html)` |
| `every-family-page-on-disk-holds` | 23 page(s) audited, 3 refused |

## Five: per-page decisions

| Page | Bytes | Digest | Receipt check | Runtime markers | Citations | Class |
|---|---|---|---|---|---|---|
| `probes/2026-12-15-ruan-doc-audit/corrected-document/index.html` | 5330 | `blake3:9dfb8829eda29dcc6b27c71f7da5a9cf97a28df6f9e5ce5a01dca562ce0c7b6b` | Signed door proof `proofs/index-html.proof.json` claim digest `blake3:9dfb8829eda29dcc6b27c71f7da5a9cf97a28df6f9e5ce5a01dca562ce0c7b6b` matches bytes. `audit-report-rev3.md` line 148 names the writer output, not hand-authored. No writer generation receipt for this snapshot exists in the folder. | `controls.css` 1. `contour-boot.js` 0, `contour.js` 0, `fillContours(` 0. | Audit folder, old ticket, old evidence, selftest audit row. | `gap` |
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev4/index.html` | 5523 | `blake3:5b3f36983bd0bbb0430c886567ff0a317ea8f6e6eef21ec6961bef9576f60e5d` | `index-html-rev4.write.json` digest `blake3:5b3f36983bd0bbb0430c886567ff0a317ea8f6e6eef21ec6961bef9576f60e5d` and bytes 5523 match page bytes. | `controls.css` 1. `contour-boot.js` 0, `contour.js` 0, `fillContours(` 0. | `gate-rev4-probe.json`, old ticket, old evidence, selftest audit row. | `gap` |
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5/index.html` | 5520 | `blake3:a6b4a9942a7ba751f0c1d14bef1b2fe22df0e5215738180d6096e3a4801a592d` | `index-html-rev5.write.json` digest `blake3:a6b4a9942a7ba751f0c1d14bef1b2fe22df0e5215738180d6096e3a4801a592d` and bytes 5520 match page bytes. | `controls.css` 1. `contour-boot.js` 0, `contour.js` 0, `fillContours(` 0. | `audit-report.md` line 132, old ticket, old evidence, selftest audit row. | `gap` |

The door page audit refuses every page with `page-contour-absent: the page does not run the contour runtime`.

Each page links `controls.css` once. No page contains `contour-boot.js`, `contour.js` or `fillContours(`.

The door page route writes only from a pins file. These pages have no pins file. The door has no one-act route that adds the contour runtime to them.

Buffy forbids a new pins file. Each page stays untouched because a citing record exists and no one-act route exists.

## Six: group line and selftest after decisions

| Line | Before | After decisions | Finding |
|---|---|---|---|
| `a-family-page-on-disk-is-audited` | 3 page refusals | 3 page refusals | All three pages stay with class `gap`. |
| `every-family-page-on-disk-holds` | 23 audited, 3 refused | 23 audited, 3 refused | The three cited pages stay on disk. The group line stays red. |
| `every-pinned-page-in-the-repo-holds` | 18 page(s), 0 refused | 18 page(s), 0 refused | No pin changed. |
| `a-declared-root-that-does-not-exist-fails` | 74 row(s), 2 missing | 74 row(s), 2 missing | Unchanged register gap. |

All three pages stay. Each class is `gap`. The family group line stays at 23 audited, 3 refused.

The selftest refused count stays at 5. Three page audit rows, the family group line and the register row stay red.

## Seven: collision rows

Signed door receipts match all three page digests. No git history exists for these untracked files. I found no hand-edit proof, so I write no collision row or breach row.

## Eight: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0024`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-21 in part one. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Settle each contour probe page with a recorded decision, citations and evidence. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `page`, `run`, `script`, `gate` |
| 6b. Additional tools | `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record` |
| 7. Source material | `orchestration-devkit/src/page.rs`, `probes/2026-12-15-ruan-doc-audit/corrected-document`, `probes/2026-12-15-ruan-doc-audit/corrected-document-rev4`, `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5`, `tickets/T-RUAN-0023.md`, `probes/2026-12-21-ruan-contour-probes/evidence.jsonl` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate |
| 9. Expected changes | Ticket, probe evidence files, branch and pull request. No page, pin or group line change. |
| 10. Acceptance criteria | Every page carries one class, citations quoted and door calls recorded. Selftest shown before and after. |
| 11. Tests and probes | Door selftest before and after, door page audit, door reads and searches, pinned prose gate |
| 12. Evidence requirements | Paths, door digests, refusal codes, hit counts and UTC times |
| 13. External side effects | One branch push and one pull request to main |
| 14. Human approvals | Buffy instruction of 2026-12-21 covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | The probe pages stay untracked and outside git. F: free space is small. |
| 17. Completion and refusal | Complete when each page carries a recorded decision and evidence sits on the branch. The gate shows zero findings. Refuse raw reads, raw writes, guessed history, pin edits and file deletion without a door act. |

## Nine: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/contour-probes-round-1` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `4e00f5ceff678a59be3c03278456ebcdd4fba537` |
| Cone | `logs/authority`, `probes/2026-12-15-ruan-doc-audit`, `probes/2026-12-21-ruan-contour-probes`, `tickets` |
| Cone change | `runlogs/civ` removed after merge |
| Evidence jsonl | `probes/2026-12-21-ruan-contour-probes/evidence.jsonl` |
| Gate root | `probes/2026-12-21-ruan-contour-probes/gate` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
