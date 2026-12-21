# Pre-civilian Unranked and post-civilian Ranked

## Two eras, two statuses

Family work before the civilian naming came from unnamed threads. These threads are pre-civilian and Unranked. An Unranked thread has no civilian name row and no roster row.

Family work after the civilian naming comes from named civilians. These civilians are post-civilian and Ranked. Each named civilian declares an identity, opens a door ticket, and holds a roster row.

Unranked means the work stays in the family record without a civilian rank. Ranked means a named civilian carries the work under a ticket and a branch.

## How to tell them apart

Check the name row first. A thread with no name row is pre-civilian and Unranked. A named civilian with a name row and roster row is post-civilian and Ranked.

| Marker | Pre-civilian, Unranked | Post-civilian, Ranked |
|---|---|---|
| Civilian name row | Absent | Present |
| Roster row | Absent | Present |
| Door ticket | Legacy row ticket or absent | Present before branch |
| Commit author | Unnamed thread | Own name and family address |
| Lifestream record | Absent | Posted under own name |

## Quiet rule

A user turn is authority for the request. An agent turn is evidence of a claim. A tool result is state at that moment.

Keep a later correction in the record. A summary can hide that correction.

## Fidelity marks

Each rebuilt legacy row carries its source and a fidelity mark. `verbatim` keeps the source values. `normalized` restates a source in short form.

`redacted` removes restricted text and names the removal. No row invents a missing prompt, timestamp or output.

Keep every correction in the record.

## Pre-civilian and Unranked threads

The old Civilians threads carry no civilian name row. These six thread ids are pre-civilian and Unranked: `71e8f398`, `b81245ed`, `09826b50`, `7d8d2038`, `8b49385a`, and `e41589db`.

The old CUA page act thread `9b847c42` is pre-civilian and Unranked. The old Basement Chat thread `37518f04` is also pre-civilian and Unranked.

Ruan audit revision 3 records that the door read no legacy thread turn. The old thread ids stay unread. The record does not call them empty.

## Post-civilian and Ranked civilians

The roster at `orchestration-devkit/roster.json` names these post-civilian and Ranked civilians. They are Verity, Tamsin, Quill, Juniper, Ruan, Ember, and Mira. Alden, Maren, Clover, Juno, Perrin, and Sable complete the roster.

Sable declared the name Sable and pronouns she and her. Her name row sits under `logs/authority/` and her roster row carries key `sable`.

Juno and Perrin declared their names on the same day as Sable. Their rows join the older named civilians in the same roster.

## Open legacy rows and their new records

Each open legacy row now carries a door ticket. Four rows carry a new GitHub issue, and one row links its existing open issue.

| Row | Repo | Open item | Turn | Ticket | Issue | Source | Fidelity |
|---|---|---|---|---|---|---|---|
| CUA page act | `alacripose/systems_orchestration_manager` | page act in `projects/cua_clientside_control/docs/PAGE-ACT.md` | `9b847c42`, `2026-12-11T00:38:12Z` | `T-SABLE-0002` | `#106` | `probes/2026-12-15-ruan-doc-audit/office-threads.txt:27` | `verbatim` for ids and times, `normalized` for item |
| Civilians World Model | `alacripose/civilian-restore` | world-model sweep and generated index | `e41589db`, `2026-12-09T08:00:56Z` | `T-SABLE-0003` | existing `#1` | `probes/2026-12-15-ruan-doc-audit/office-db-deep.txt:120` | `verbatim` for ids and times, `normalized` for item |
| Basement Chat | `alacripose/basement-chat` | steer while Marlowe thinks | `37518f04`, `2026-12-12T06:44:15Z` | `T-SABLE-0004` | `#2` | `probes/2026-12-15-ruan-doc-audit/office-threads.txt:8` | `verbatim` for ids and times, `normalized` for item |
| Civilians game Phase 0 | `alacripose/civilians` | Phase 0 blockout and design-contract audit | `b81245ed`, `2026-12-09T17:00:48Z` | `T-SABLE-0005` | `#14` | `probes/2026-12-15-ruan-doc-audit/office-threads.txt:31` | `verbatim` for ids and times, `normalized` for item |
| Player controller | `alacripose/civilians` | player controller and prose CUA | `09826b50`, `2026-12-10T03:07:32Z` | `T-SABLE-0006` | `#15` | `probes/2026-12-15-ruan-doc-audit/office-threads.txt:26` | `verbatim` for ids and times, `normalized` for item |

## Sources and limits

| Record | Path or value |
|---|---|
| Governing contract | `development_contract.md` revision 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Sable name row | `logs/authority/2026-12-21-sable-name-row.jsonl` |
| Thread records | `probes/2026-12-15-ruan-doc-audit/office-threads.txt` |
| Deep thread records | `probes/2026-12-15-ruan-doc-audit/office-db-deep.txt` |
| Civilians framing source | `probes/2026-12-15-ruan-doc-audit/doc-artifact-rev5.md` |
| Open-work register | `legacy-sweep/open-work.md`, held by Buffy, 16 lines |
| Open-work fidelity | `verbatim` for each copied row |
| Earlier rows | Earlier thread records and the Ruan audit remain in the record as correction retention. |
| Sixth item | The Skydive job sent to the cua chat. |

Buffy holds the register `legacy-sweep/open-work.md` in her own store, in 16 lines. It does not live in the office tree. The five open-work rows carry the fidelity mark `verbatim`.

The earlier thread records and the Ruan audit remain in the record as correction retention. The file also holds a sixth item: the Skydive job sent to the cua chat.
