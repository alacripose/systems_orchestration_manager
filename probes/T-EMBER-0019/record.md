# Record: settle the office-wide prose scope (T-EMBER-0019)

## Result

The piece settles the scope rule, the finding table and the proof. It changes no prose file. The baseline matches the old-scope scan.

## Scope rule and table

The scope rule covers tracked Markdown files under four reader-facing directories. The ticket ties every line to a contract clause and names each excluded pattern.

The table lists every file with either target finding. Each row gives the path, the top-level directory, the tracked state and the `.gitignore` coverage. Each row also gives the kind, the rule id and the in-scope state.

| Table evidence | Value |
| --- | --- |
| Table rows | 184 files, grouped into 43 directories |
| Table split | 56 in scope, 128 out of scope. 74 generated or machine, 110 hand-written |
| Tracked and ignored | 184 tracked. 18 ignored, 12 under `logs/investigations/` and 6 under `reports/` |
| Rule groups | R1, R2, R4 and R5 cover hand-written files in scope. R3 covers the `tickets/` record directory out of scope, and R6 covers project Markdown outside reports. R7-R13 cover generated or machine files, and R14 is the default. |
| Table Markdown | `probes/T-EMBER-0019/scope-table.md`, digest `blake3:e0170befd4f9d81b2f72f62edf44eb2e7c9847596c59dc1d745915dad3a9f86d` |
| Table JSON | `probes/T-EMBER-0019/scope-table.json`, digest `blake3:f38a169a6d13d8aa12ca7f7f34bb8d9c669ace02eb45bf619c357cc20fda202f` |

`tickets/` is a record directory, excluded by the same rule as `logs/authority/`. Ticket identifiers always read as unsourced numbers.

Excluded paths are not scanned at all. That includes `tickets/`, authority rows, `probes/` outputs and machine records. Their files and findings stay unchecked.

The first ticket copies carried a lowercase `keep`. Ember corrected the copies to `Keep` through the door.

## Gate runs and counts

A green run over zero files proves nothing. The old scope selected three hundred and thirty-three files. The new scope selected seventy-two files.

The old scope returned state pass with exit code zero. The new scope returned state pass with exit code zero.

Both runs reported zero higher entries and zero new entries. The baseline stays equal to reality. This piece does not widen it.

| Gate evidence | Value |
| --- | --- |
| Old scope result | `probes/T-EMBER-0019/old-scope-gate.json`, digest `blake3:db991913a48408823c4fe26707cd04fb307874fd8fcf846d901de75a293541fd` |
| Old scope counts | 333 files, 18495 strings, 7659 findings, 0 higher, 0 new entries, state pass, exit 0 |
| New scope result | `probes/T-EMBER-0019/new-scope-gate.json`, digest `blake3:60c83520530618fe824d10d07b3f6fcd9d4b6c739fdff0486b2eb2c455021875` |
| New scope counts | 72 files, 6037 strings, 2516 findings, 0 higher, 0 new entries, 0 refusal lines, pass, exit 0 |
| Proof summary | `probes/T-EMBER-0019/scope-proof-summary.json`, digest `blake3:85bdb57c8e3f261d7413dc419ac552cd5a60cfa569ab3acc9543daca22df6745` |
| Proof output | `probes/T-EMBER-0019/scope-proof-final.out`, digest `blake3:e5569013f555f6d79cd5ab84e0a5631cd20b979c16b8a91eb7b56f49377e728c` |

| Directory | Files selected | evidence-missing | number-unsourced | Refusal lines |
| --- | ---: | ---: | ---: | ---: |
| `docs/` | 30 | 0 | 332 | 0 |
| `prompts/` | 2 | 0 | 7 | 0 |
| `tickets/` | excluded, not scanned | not scanned | not scanned | not scanned |
| `projects/cua_clientside_control/reports/` | 6 | 0 | 20 | 0 |
| `projects/swf-cell-runtime/reports/` | 22 | 0 | 140 | 0 |
| `logs/investigations/` | 12 | 74 | 116 | 0 |
| Total | 72 | 74 | 615 | 0 |

In-scope rows total fifty-six files. All fifty-six carry `number-unsourced` findings, and one file carries all seventy-four `evidence-missing` findings.

| Excluded read | Value |
| --- | --- |
| Path | `probes/T-EMBER-0018/rule1-commit.out` |
| Kind | capture output and machine record under `probes/`, out of scope |
| Returned keys | `add, author, claim, code, commit, head, held` |
| Quoted line | `"code": "commit-carried"` |

## Prose and checks

The family writer wrote the ticket, notes, record and PR body. The pinned prose gate returned zero findings and state pass for each file and each worktree copy.

| Check | Value |
| --- | --- |
| Pinned gate | sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Ticket | `probes/T-EMBER-0019/final-ticket.md`, family writer and pinned gate before landing, 0 findings, state pass, exit 0 |
| Notes | `probes/T-EMBER-0019/notes.md`, family writer and pinned gate before landing, 0 findings, state pass, exit 0 |
| Record | `probes/T-EMBER-0019/record.md`, family writer and pinned gate before landing, 0 findings, state pass, exit 0 |
| PR body | `probes/T-EMBER-0019/pr-body.md`, family writer and pinned gate before landing, 0 findings, state pass, exit 0 |

## Door rows and method

Ember recorded twelve breach rows and one defect row through the door. The rows carry exact commands and times. The defect row records the door `commit --stage` refusal on ignored-but-tracked paths.

| Row | Path |
| --- | --- |
| Breach 01 | `logs/authority/2026-12-24-ember-t0019-breach-01-own-mkdir.jsonl` |
| Breach 02 | `logs/authority/2026-12-24-ember-t0019-breach-02-door-binary-diagnostics.jsonl` |
| Breach 03 | `logs/authority/2026-12-24-ember-t0019-breach-03-door-binary-restore.jsonl` |
| Breach 04 | `logs/authority/2026-12-24-ember-t0019-breach-04-cp-restore-exact.jsonl` |
| Breach 05 | `logs/authority/2026-12-24-ember-t0019-breach-05-self-emitted-marker.jsonl` |
| Breach 06 | `logs/authority/2026-12-24-ember-t0019-breach-06-devkit-marker-use.jsonl` |
| Breach 07 | `logs/authority/2026-12-24-ember-t0019-breach-07-own-shell-binary-reads.jsonl` |
| Breach 08 | `logs/authority/2026-12-24-ember-t0019-breach-08-own-shell-tree-reads.jsonl` |
| Breach 09 | `logs/authority/2026-12-24-ember-t0019-breach-09-own-write-file.jsonl` |
| Breach 10 | `logs/authority/2026-12-24-ember-t0019-breach-10-own-str-replace.jsonl` |
| Breach 11 | `logs/authority/2026-12-24-ember-t0019-breach-11-own-read-files.jsonl` |
| Breach 12 | `logs/authority/2026-12-24-ember-t0019-breach-12-own-shell-tee.jsonl` |
| Defect | `logs/authority/2026-12-24-ember-t0019-door-defect-commit-stage-git-add-failed.jsonl` |

Use door commit with no `--stage` names. The door runs `git add -A` and carries every changed path. The notes keep the claim shape.

## Check-ins

Ala set the rule to check in with Marlowe and Oriel while this piece lands. Ember uses the family stream or collab route. Ember posts under the roster key `ember` and records each answer or its absence.

| Check-in | Value |
| --- | --- |
| Route | `collab --post --as ember` through the door over the TLS desk stream |
| Marlowe | Collab post held over TLS. No answer arrived before landing |
| Oriel | Collab post held over TLS. No answer arrived before landing |

## Follow-up

Buffy asked for one follow-up on the same branch. The issue carries the easy win.

| Follow-up item | Value |
| --- | --- |
| Breach 12 | `logs/authority/2026-12-24-ember-t0019-breach-12-own-shell-tee.jsonl` |
| Ruan issue | `#161` `https://github.com/alacripose/systems_orchestration_manager/issues/161` |
| Office-only records | `probes/T-EMBER-0019/scope-table.md`, `probes/T-EMBER-0019/old-scope-paths.txt` and `probes/T-EMBER-0019/new-scope-paths.txt` stay in the office out of the branch to keep the baseline unchanged |
| Follow-up check-in | Collab post held over TLS. No answer arrived before this handback |

## Landing

Ember commits as `Ember <ember@family>` on the branch named in the ticket. Ember pushes the branch and opens the pull request. One lifestream stream logs inside `lives/ember/` and carries one row.

The stream and its ports stop after landing.
