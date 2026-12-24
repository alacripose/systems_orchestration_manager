# T-EMBER-0019: settle the office-wide prose scope

| Field | Value |
| --- | --- |
| Status | Completed |
| Author | `Ember <ember@family>` |
| Branch | `emb/t-ember-0019-scope` from `0af645668c972ef175d6445d7e0b51bff5606ed7` |
| Issue | `#154` `https://github.com/alacripose/systems_orchestration_manager/issues/154` |
| Piece mark | Green check, corrected piece |

## One: authority

Buffy is an orchestrating civilian and a separate AI agent. She gave Ember this scope piece after the earlier ticket passed. The green check marks this corrected piece.

Buffy stopped the earlier turn for door breaches. She named the door rule in writing. Ember recorded twelve breach rows through the door.

| Authority item | Value |
| --- | --- |
| Contract | revision 1.2, `F:/Documents/civilians/contracts/development_contract.md`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, 85367 bytes |
| Clause 11 quote | `Project reads are not exempt from the devkit requirement.` |
| Clause 10 quote | `Direct local filesystem access.` |
| Office register | `AGENTS.md`, digest `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296`, 56377 bytes |
| Worktree register | `AGENTS.md`, digest `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4`, 55845 bytes |
| Language register | `C:\Users\ala\Documents\shploingus-clean\AGENT-language.md`, digest `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`, 2952 bytes |
| Gate pin | sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |

## Two: clause 17 table

| Row | Value |
| --- | --- |
| 1. Ticket and project | `T-EMBER-0019`, `F:/Documents/systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief: settle the office-wide prose scope in words and a table. Make no prose edits and keep the baseline equal to reality. Correction: drop `tickets/` as a record directory and report refusal lines by directory. |
| 3. Governing clauses | Contract revision 1.2, clauses 9, 10, 11, 17, 18, 19, 20, 27, 41, 42, 43, 45 and 46. |
| 4. Objective | Settle the scope rule and build the finding table. Prove the scope selects files and report the targets. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/ember/t-ember-0019-scope`, `probes`, `tickets`, `logs/investigations`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `envelope`, `commit`, `push`, `issue`, `script`, `stream`, `lifestream`, `collab`, `worktree` |
| 7. Source material | `probes/T-EMBER-0011/baseline.json`, pinned prose gate, `probes/T-EMBER-0019/`, `tickets/T-EMBER-0019.md` |
| 8. Dependencies | `keys/release-a.key`, `keys/release-b.key`, pinned prose gate, family writers |
| 9. Expected changes | Ticket, issue, branch, scope table, scope proof, gate results, notes, record, PR body, breach rows and defect row |
| 10. Acceptance criteria | The scope rule names in and out paths with clauses, and the table lists every finding file. Both gate runs show counts and digests. The baseline stays equal to the frontier. |
| 11. Tests and probes | `scope_scan.py`, `scope_proof.py`, pinned gate runs and prose gate runs |
| 12. Evidence requirements | Real outputs, counts, digests, gate results, authority rows, commit and push receipts and one lifestream row |
| 13. External side effects | Branch, worktree, commit, push, issue and pull request |
| 14. Required approvals | None beyond the Buffy brief |
| 15. Delegation | None |
| 16. Known risks | Widening the baseline by mistake. Editing prose files. Routing around the door. |
| 17. Completion and refusal | Done when the scope rule, table, proof and targets land with the baseline equal to reality. Stop when the door refuses or the prose gate fails. |

## Three: scope rule

The scope covers reader-facing prose. It covers tracked Markdown `.md` files in four directories.

| Scope line | In or out | Contract clause tie |
| --- | --- | --- |
| `docs/` Markdown documents | in | Clause 46: generated documentation must preserve the difference between decisions, requirements, evidence and interpretation. |
| `prompts/` Markdown prompts | in | Clause 46: prompt prose carries instructions that a reader must distinguish from evidence. |
| `projects/*/reports/` Markdown reports | in | Clause 20: delivery records need reviewable diffs and evidence. Clause 46: reports keep evidence and interpretation apart. |
| `logs/investigations/` Markdown documents, including `REPORT.md` | in | Clause 45: state claims need support. Clause 46: investigation prose keeps evidence and interpretation apart. |
| `tickets/` Markdown ticket records | out | Clause 42: ticket and authority files are record directories, excluded by the same rule as `logs/authority/`. Ticket identifiers always read as unsourced numbers. |
| Capture output `*.out`, `*.claim`, `*.json` under `probes/` | out | Clause 41: evidence establishes what happened. Clause 43: tool output must stay distinct from model interpretation. |
| Authority rows and transcripts under `logs/authority/` | out | Clause 42: every devkit operation needs an execution record. Clause 41: evidence is not authority. |
| Any file whose content is a machine record, not a document | out | Clause 41: evidence is not authority. Clause 42: execution records are machine records. Clause 43: tool output stays distinct from prose. |
| Generated and tool paths: `evidence/`, `orchestration-devkit/`, `reports/`, `projects/prose-audit/`, `logs/tickets/` | out | Clause 41: evidence and logs stay evidence. Clause 27: generated content needs provenance, not prose rules. |
| Project Markdown outside `projects/*/reports/` | out | Clause 18: the scope keeps every reader-facing report path and names the excluded project paths. |

Excluded paths are not scanned at all. Their files and any findings they hold stay unchecked.

## Four: table

The gate scan over the baseline list found one hundred and eighty-four files with either target finding. Git tracks all of them.

`.gitignore` covers eighteen of them. Twelve sit under `logs/investigations/` and six sit under `reports/`.

The table uses path rules. Rules `R1`, `R2`, `R4` and `R5` mark hand-written reader-facing documents in scope.

Rule `R3` marks the `tickets/` record directory out of scope. Rule `R6` marks project Markdown outside reports. Rules `R7` to `R13` mark generated or machine records out of scope.

Rule `R14` is the default suffix rule.

| Kind | Rule group | Files | EM | NU |
| --- | --- | ---: | ---: | ---: |
| hand-written in scope | R1, R2, R4, R5 | 56 | 74 | 615 |
| hand-written out of scope | R6 | 54 | 0 | 361 |
| generated or machine record | R3, R7-R13 | 74 | 149 | 563 |
| Total | all | 184 | 223 | 1539 |

| Top-level directory | Files | EM | NU | Generated | Hand-written | In scope rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `docs` | 21 | 0 | 332 | 0 | 21 | 21 |
| `evidence` | 8 | 0 | 58 | 8 | 0 | 0 |
| `logs` | 16 | 74 | 142 | 4 | 12 | 12 |
| `orchestration-devkit` | 26 | 0 | 119 | 26 | 0 | 0 |
| `probes` | 6 | 0 | 186 | 6 | 0 | 0 |
| `projects` | 77 | 149 | 547 | 2 | 75 | 21 |
| `prompts` | 2 | 0 | 7 | 0 | 2 | 2 |
| `reports` | 6 | 0 | 35 | 6 | 0 | 0 |
| `tickets` | 22 | 0 | 113 | 22 | 0 | 0 |
| Total | 184 | 223 | 1539 | 74 | 110 | 56 |

The full table sits in `probes/T-EMBER-0019/scope-table.md` and `probes/T-EMBER-0019/scope-table.json`. It groups all files by forty-three directories.

Three machine records stay in the office and out of the branch. They are `probes/T-EMBER-0019/scope-table.md`, `probes/T-EMBER-0019/old-scope-paths.txt` and `probes/T-EMBER-0019/new-scope-paths.txt`. They stay out to keep the baseline unchanged.

Every row gives the path, the top-level directory and the tracked state. It also gives the `.gitignore` coverage, the kind with its rule id and the in-scope state.

## Five: proof and gate runs

The old scope selects the baseline list. The gate reports zero higher entries and zero new entries. It returns state pass with exit code zero.

The new scope selects all tracked Markdown files in the four scope directories. The gate reports zero higher entries and zero new entries. It returns state pass with exit code zero.

The baseline stays unchanged.

| Directory | Files selected | evidence-missing | number-unsourced | Refusal lines |
| --- | ---: | ---: | ---: | ---: |
| `docs/` | 30 | 0 | 332 | 0 |
| `prompts/` | 2 | 0 | 7 | 0 |
| `tickets/` | excluded, not scanned | not scanned | not scanned | not scanned |
| `projects/cua_clientside_control/reports/` | 6 | 0 | 20 | 0 |
| `projects/swf-cell-runtime/reports/` | 22 | 0 | 140 | 0 |
| `logs/investigations/` | 12 | 74 | 116 | 0 |
| Total | 72 | 74 | 615 | 0 |

In scope, fifty-six files carry either target finding. One file in `logs/investigations/` carries all seventy-four `evidence-missing` findings. All fifty-six files carry `number-unsourced` findings.

Excluded paths are not scanned at all. That includes `tickets/`, `logs/authority/` and the machine records. Their files and any findings they hold stay unchecked.

The gate selected three hundred and thirty-three files on the old scope. It selected seventy-two files on the new scope. Neither run was vacuous.

| Gate evidence | Value |
| --- | --- |
| Old scope result | `probes/T-EMBER-0019/old-scope-gate.json`, digest `blake3:db991913a48408823c4fe26707cd04fb307874fd8fcf846d901de75a293541fd` |
| New scope result | `probes/T-EMBER-0019/new-scope-gate.json`, digest `blake3:60c83520530618fe824d10d07b3f6fcd9d4b6c739fdff0486b2eb2c455021875` |
| Scope table Markdown | `probes/T-EMBER-0019/scope-table.md`, digest `blake3:e0170befd4f9d81b2f72f62edf44eb2e7c9847596c59dc1d745915dad3a9f86d` |
| Scope table JSON | `probes/T-EMBER-0019/scope-table.json`, digest `blake3:f38a169a6d13d8aa12ca7f7f34bb8d9c669ace02eb45bf619c357cc20fda202f` |
| Scope proof | `probes/T-EMBER-0019/scope-proof-summary.json`, digest `blake3:85bdb57c8e3f261d7413dc419ac552cd5a60cfa569ab3acc9543daca22df6745` |
| Proof output | `probes/T-EMBER-0019/scope-proof-final.out`, digest `blake3:e5569013f555f6d79cd5ab84e0a5631cd20b979c16b8a91eb7b56f49377e728c` |
| Excluded sample read | `probes/T-EMBER-0018/rule1-commit.out`, JSON keys `add`, `author`, `claim`, `code`, `commit`, `head` and `held`. line `\"code\": \"commit-carried\"` |

Ember read one excluded output file through the door. The door returned machine JSON with keys for the commit, the claim and the digest. That file is a machine record, not a document.

## Six: next targets

The baseline holds the old scope. The in-scope target holds fifty-six files and six hundred and eighty-nine target findings. The directory table gives the target for each scope directory.

`logs/investigations/` holds all `evidence-missing` findings in one report. Its other documents hold more `number-unsourced` findings. `docs/` holds the largest `number-unsourced` share.

The project reports and prompts hold the rest of the in-scope target. A later ticket can repair or lower those rows.

## Seven: door rows and method

Ember recorded twelve breach rows and one defect row through the door. The notes give the no-stage commit method. The defect row carries the exact `commit --stage` refusal on ignored-but-tracked paths.

Ember opened an issue for Ruan with the exact refusal text and the three paths. The issue carries the easy win.

It asks the door gate to read a generated marker in the file or a named path list. It also asks the gate to report the file count.

| Ruan item | Value |
| --- | --- |
| Issue | `#161` `https://github.com/alacripose/systems_orchestration_manager/issues/161` |
| Refusal | door commit prose baseline refused three new machine records |

| Row | Path |
| --- | --- |
| Breach rows | `logs/authority/2026-12-24-ember-t0019-breach-01` through `-12` |
| Breach 12 | `logs/authority/2026-12-24-ember-t0019-breach-12-own-shell-tee.jsonl` |
| Defect row | `logs/authority/2026-12-24-ember-t0019-door-defect-commit-stage-git-add-failed.jsonl` |
## Eight: check-ins

Ala set the rule to check in with Marlowe and Oriel while this piece lands. Ember posts under the roster key `ember` and records each answer or its absence.

| Check-in | Value |
| --- | --- |
| Route | `collab --post --as ember` through the door over the TLS desk stream |
| Marlowe | Collab post held over TLS. No answer arrived before landing |
| Oriel | Collab post held over TLS. No answer arrived before landing |
| Follow-up route | `collab --post --as ember` through the door over the TLS desk stream in `lives/ember/t-ember-0019-followup-stream.log` |
| Marlowe follow-up | Collab post held over TLS. No answer arrived before this handback |
| Oriel follow-up | Collab post held over TLS. No answer arrived before this handback |
## Nine: PR body receipt

Ember updated the pull request body through a signed door script. The route matches the comment route.

| PR body receipt | Value |
| --- | --- |
| Receipt line | PR body edited through signed door script `probes/T-EMBER-0019/update_pr_body.py` at `2026-12-24T14:49:34Z`. body digest `blake3:fef5cc4b61601c81772c1f5a6131be382985807831e839b98bd6110d714ced9e`. body matches file true |
| Request | PATCH `/repos/alacripose/systems_orchestration_manager/pulls/160` with `secret/github.token` |
| Body bytes | 3586 |
| Head SHA | `f0f3a758788d794999f71ce9826bab83fd608882` |
| URL | `https://github.com/alacripose/systems_orchestration_manager/pull/160` |
