# T-EMBER-0019: settle the office-wide prose scope

## What changed

This branch settles the office-wide prose scope in words and a table. It changes no prose file. The baseline stays equal to the old-scope scan.

The scope covers tracked Markdown files in four reader-facing directories. This branch excludes `tickets/` as a record directory, by the same rule as `logs/authority/`. Excluded paths are not scanned at all.

The follow-up commit adds breach row twelve and updates the ticket and record. The branch now records twelve breach rows.

## Evidence

The scope table lists every baseline file with either target finding. It groups rows by directory and marks each row by a named path rule. Each exclusion names its path and its reason.

| Item | Value |
| --- | --- |
| Landing commit | `3c73d14d86039d2e14e35b0d517d36787858dd91` |
| Follow-up commit | `f0f3a758788d794999f71ce9826bab83fd608882` |
| Old scope | 333 files, 18495 strings, 7659 findings, 0 higher, 0 new entries, state pass, exit 0 |
| New scope | 72 files, 6037 strings, 2516 findings, 0 higher, 0 new entries, 0 refusal lines, state pass, exit 0 |
| Table rows | 184 files, 43 directories, 56 in scope, 128 out. 74 generated or machine, 110 hand-written |
| Table JSON | `probes/T-EMBER-0019/scope-table.json`, digest `blake3:f38a169a6d13d8aa12ca7f7f34bb8d9c669ace02eb45bf619c357cc20fda202f` |
| Table Markdown | `probes/T-EMBER-0019/scope-table.md`, digest `blake3:e0170befd4f9d81b2f72f62edf44eb2e7c9847596c59dc1d745915dad3a9f86d`, office-only |
| Rule for tickets | `R3`: record directory out of scope, same rule as `logs/authority/` |
| Ticket | `tickets/T-EMBER-0019.md` |
| Record | `probes/T-EMBER-0019/record.md` |
| Notes | `probes/T-EMBER-0019/notes.md` |
| Breach rows | `logs/authority/2026-12-24-ember-t0019-breach-01` through `-12`, plus one defect row |
| Related work | `#161`, the door commit prose gate defect for Ruan |

The old and new gate results both report zero higher entries and zero new entries. Per-directory refusal lines stay at zero in every selected directory. The scope leaves `tickets/` out and does not scan it.

## Known gap

Three machine records stay in the office and out of this branch to keep the baseline unchanged. The branch carries the table JSON with the same rows.

| Office-only path | Reason |
| --- | --- |
| `probes/T-EMBER-0019/scope-table.md` | new prose baseline entries would widen the baseline |
| `probes/T-EMBER-0019/old-scope-paths.txt` | machine path list, baseline unchanged |
| `probes/T-EMBER-0019/new-scope-paths.txt` | machine path list, baseline unchanged |

## Related work

The door commit prose gate defect for Ruan counts as related work. It is not a closing item for this pull request. The issue points back at the branch ticket.

## Checks

The family writer and pinned prose gate ran on the PR body. They also ran on the ticket, record and issue text. All returned zero findings and state pass.

The scope proof and both gate runs ran through the door. The stream logs sit in the lives folder under `lives/ember/` and stop after this handback. This body pins evidence to commit `3c73d14` and commit `f0f3a75`.

| Check | Value |
| --- | --- |
| Gate pin | sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Follow-up stream log | `lives/ember/t-ember-0019-followup-stream.log` |
| PR body stream log | `lives/ember/t-ember-0019-pr-body-stream.log` |
| Lifestream row | One row through the door after the proof and gate runs |

Keep this pull request open for Ala.
