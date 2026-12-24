# T-EMBER-0019: settle the office-wide prose scope

## What changed

This branch settles the office-wide prose scope in words and a table. It changes no prose file. The baseline stays equal to the old-scope scan.

The scope covers tracked Markdown files in four reader-facing directories. This branch excludes `tickets/` as a record directory, by the same rule as `logs/authority/`. Excluded paths are not scanned at all.

## Evidence

The scope table lists every baseline file with either target finding. It groups rows by directory and marks each row by a named path rule. Each exclusion names its path and its reason.

| Item | Value |
| --- | --- |
| Old scope | 333 files, 18495 strings, 7659 findings, 0 higher, 0 new entries, state pass, exit 0 |
| New scope | 72 files, 6037 strings, 2516 findings, 0 higher, 0 new entries, 0 refusal lines, state pass, exit 0 |
| Table rows | 184 files, 43 directories, 56 in scope, 128 out. 74 generated or machine, 110 hand-written |
| Table Markdown | `probes/T-EMBER-0019/scope-table.md`, digest `blake3:e0170befd4f9d81b2f72f62edf44eb2e7c9847596c59dc1d745915dad3a9f86d` |
| Table JSON | `probes/T-EMBER-0019/scope-table.json`, digest `blake3:f38a169a6d13d8aa12ca7f7f34bb8d9c669ace02eb45bf619c357cc20fda202f` |
| Rule for `tickets/` | `R3`: record directory out of scope, same rule as `logs/authority/` |
| Ticket | `T-EMBER-0019`, `tickets/T-EMBER-0019.md` |
| Record | `probes/T-EMBER-0019/record.md` |
| Notes | `probes/T-EMBER-0019/notes.md` |

The old and new gate results both report zero higher entries and zero new entries. Per-directory refusal lines stay at zero in every selected directory. The scope leaves `tickets/` out and does not scan it.

## Checks

The family writer wrote the ticket, notes, record and PR body. The pinned prose gate returned zero findings and state pass for each file and each copy.

| Check | Value |
| --- | --- |
| Gate pin | sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Stream log | `lives/ember/t-ember-0019-landing-stream.log` |
| Lifestream row | One row through the door after the proof and gate runs |

Keep this pull request open for Ala.
