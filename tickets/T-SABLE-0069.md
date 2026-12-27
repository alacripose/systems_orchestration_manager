# T-SABLE-0069: stop Debian git reads on /mnt/f sshfs worktree

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| GitHub issue | `alacripose/systems_orchestration_manager#184` |
| Related ticket | `T-SABLE-0067` stays open until this fix lands. |
| Commit author | `Sable <sable@family>` |
| Number note | Buffy asked for `T-SABLE-0068`. The hammerhead Gaia ticket already holds `T-SABLE-0068`. This ticket uses `T-SABLE-0069` to avoid a duplicate ID. |
| Number history | The number moved past `T-SABLE-0068` because the Gaia ticket holds that number. |

## One: problem

Debian git commands in worktrees under `/mnt/f` wait on the `fuse.sshfs` mount.
The previous ticket probe measured high load with low CPU busy and high iowait.
Seven of nine D-state tasks were git on the worktree.

| Probe item | Value |
|---|---|
| Probe time | `2026-12-27T10:25:54Z` |
| Load | `18.65`, `15.68`, `13.77` |
| Runnable tasks | `1/929` |
| D-state tasks | `9` |
| CPU delta | `77.7` percent iowait, `17.1` percent idle, `5.2` percent busy |
| Worktree | `/mnt/f/Documents/systems_orchestration_manager/lives/sable/perf-monitor` |
| Git waiters | Three in `folio_wait_bit_common`, four in `request_wait_answer` |

## Two: options for Marlowe and Oriel

### Option one: local clone on Debian ext4

Copy the project to a Debian ext4 disk. Debian git reads stay on that disk. The Windows side sends edits through the door.

| Item | Cost | Detail |
|---|---|---|
| Space on F: | None | No new F: space. |
| Space on Debian | About `475` MB | Debian `/` has `8202176` KB free. Debian `/var` has `39777108` KB free. Fits best under `/var`. |
| Risk | Copy drift | Keep the Debian copy in sync with the Windows side through the door. Sync mistakes may lose edits. |
| Risk | Debian disk use | The copy uses Debian disk space. Check Debian free space before you choose. |

### Option two: git setting that keeps reads local

Keep the worktree on `/mnt/f`. Use a git setting that keeps git reads local on Debian. This needs a test to prove it works.

| Item | Cost | Detail |
|---|---|---|
| Space on F: | None | `F:` keeps `989820` KB free. |
| Space on Debian | Small local git data or cache | This is under a full clone. The exact size needs a test. |
| Risk | May not stop waits | This may cut sshfs lookups without moving the worktree. It needs a test to prove D-state waits drop. |
| Risk | Narrow setting | The setting may cover only some git reads. Test it with the repeated probe. |

## Three: ownership and state

Marlowe and Oriel own the Debian machine. Ask them to choose between the two options. A short note in this ticket is enough.

The previous ticket stays open until this fix lands. The runner and its alerts are complete on their own.

Door notices from later turns go in the same row as the work. This reduces rows while the commons service is sick.

## Four: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0069`, `systems_orchestration_manager` |
| 2 Origin | Buffy answers through Ala, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Stop Debian git reads that stall on the `/mnt/f` sshfs mount. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor`, Debian `/proc`, `/sys`, `/srv`, `/var`, `/usr/bin`, `/bin`, `/etc` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 6b Permitted tools | `debian-read`, `debian-run`, `commit`, `push`, `envelope`, `ticket`, `commons`, `gate`, `stream` |
| 7 Source material | `T-SABLE-0067` evidence, Debian `df`, `fuse.sshfs` probe, Buffy answers |
| 8 Dependencies | Marlowe and Oriel choice, Debian disk space, door routes |
| 9 Expected changes | Ticket and later fix branch after the owners choose |
| 10 Acceptance criteria | D-state git waits on `/mnt/f` drop or stop after the chosen option. |
| 11 Tests and probes | Repeat the bounded D-state probe after the fix. |
| 12 Evidence requirements | Paths, UTC times, free-space numbers, commit and row ids, refusal codes |
| 13 External side effects | Issue comment, branch commit and push, commons notice rows |
| 14 Human approvals | Marlowe and Oriel choose the option. |
| 15 Delegation | None |
| 16 Risks | Debian disk use, `F:` is tight at `989820` KB free, copy drift or weak git setting |
| 17 Completion and refusal | Complete when the fix lands and the repeated probe shows no sshfs git wait. Refusals go on record. |

## Five: what is not proven

Marlowe and Oriel have not chosen a fix yet. The owners have not answered.
No repeated post-fix probe exists yet.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".
