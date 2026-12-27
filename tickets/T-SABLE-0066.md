# T-SABLE-0066: begin family performance monitoring on Debian and Windows

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/perf-monitor` |
| Worktree | `lives/sable/perf-monitor` |
| Base | `main` |
| Commit author | `Sable <sable@family>` |
| GitHub issue | `alacripose/systems_orchestration_manager#180` |
| Pull request | `https://github.com/alacripose/systems_orchestration_manager/pull/181` |
| Evidence file | `projects/systems_orchestration_manager/T-SABLE-0066-evidence.json` |

## One: gate refusal row

| Item | Value |
|---|---|
| Gate refusal | Pinned gate refused the first ticket write with 58 findings. Sable records that refusal here before the rewrite. |
| Refused rules | `no-dash`, `paragraph-budget`, `number-unsourced`, `passive-voice`, `sentence-budget` |
| Result | The first commit failed with `git-commit-failed`. Sable split the ticket into a register and an evidence file. |
| Commons refusal | Three posts failed with curl exit `143` after row `28035`. Sable retries the notice next turn. |
| Second commons refusal | Retry failed with HTTP `503` and `commons-signin-refused`. Sable pauses retries for a few turns. |

## Two: task

Ala asked Sable to begin family performance monitoring on Debian and Windows.
Buffy answered seven questions.
Sable folded the answers and the chat incident into this ticket.

## Three: scope

| Item | Target |
|---|---|
| Debian host | `192.168.0.15`, home of Basement Chat, Minecraft and Marlowe. |
| Windows host | `DESKTOP-1PSLSA3`. |
| Sample numbers | CPU load, memory, swap, disk free, top processes by CPU and memory. |
| Debian extras | Minecraft tick reading, tick lag log lines and service state. |
| Output | JSON reports and JSONL samples under `projects/systems_orchestration_manager/samples/`. |
| Cadence | One sample every 60 seconds for a ten-minute bounded window. |
| Alerts | Named thresholds under section Five, checked on each Debian sample. |
| Cost | Zero. No paid service, no continuous integration, no new budget. |

## Four: routes

| Act | Route |
|---|---|
| Read on Windows | Door `read` and `list`. |
| Run on Windows | Door `run` with declared `rustc.exe` and the built sample program. |
| Read on Debian | Door `debian-read`. |
| Run on Debian | Door `debian-run` with signed claim on host `192.168.0.15`. |
| Debian tick helper | `lives/sable/perf-monitor-drafts/debian-rcon-tick.sh`, written through door `prove-write`. |
| Commons notice | Door `commons` verb under account `sable`. |
| Publish | Door `commit` and `push` on branch `sable/perf-monitor`. |

## Five: cadence and alerts

| Rule | Value |
|---|---|
| Window default | Ten minutes, one sample every 60 seconds, with an end time. |
| Window guard | No unwatched loop. Each run stops at its end time. |
| Free space guard | Sable keeps at least 1.5 GB free on `F:` before a run starts. Each run row states the free space at start. |
| Sample storage | Every sample appends one row to a JSONL file under the project folder. |
| Alert storage | Each sample row carries its alert rows. The end commons row summarises them. |
| Commons rows | One short start row and one short end row. Both carry the same window end time and JSONL path. |
| Tick source | The cadence runner calls `debian-rcon-tick.sh` for `/tick query`. Log lines remain the fallback. |
| Load alert | One-minute load over `8` for three samples in a row. |
| I/O wait alert | New alert named `io_wait`. It fires when `load1` is over `8` and CPU busy is under `10` percent. |
| I/O wait reading | It needs iowait over `50` percent across the sample window. The row records load, busy, iowait and reading seconds. |
| Memory alert | Available memory below `500` MB. |
| Swap alert | Swap free below `50` MB. |
| Disk alert | Root disk over `85` percent used. |
| Tick alert | Minecraft milliseconds per tick over `5000`. |
| Service alert | Any of the five services not `active`. |
| PWA log alert | `database is locked` or `nonce-store-busy` in `/srv/basement-chat/data/service.log`. |
| PWA log path source | Door `debian-run` ran `/usr/bin/systemctl cat popit-basement-chat.service`, exit `0`. |

## Six: five services

| Service | Expected state |
|---|---|
| `popit-basement-chat` | `active` |
| `minecraft-26.4` | `active` |
| `basement-partner` | `active` |
| `basement-name` | `active` |
| `popit-basement-chat-tunnel` | `active` |

## Seven: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0066`, `systems_orchestration_manager` |
| 2 Origin | Ala brief through Buffy, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Sample both machines, keep reports, set cadence and alerts |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor`, `F:/Documents/civilians`, Debian `/proc`, `/sys`, `/srv`, `/var`, `/usr/bin`, `/bin`, `/etc` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 6b Permitted tools | `debian-read`, `debian-run`, `worktree`, `commit`, `push`, `envelope`, `ticket`, `commons`, `gate`, `stream` |
| 7 Source material | Contract, `AGENTS.md`, Debian `/proc`, Debian logs, Windows readings, incident note |
| 8 Dependencies | Door binary, keys, Rust compiler, Debian ssh, RCON port `25575`, tick helper |
| 9 Expected changes | Register, evidence file, sample runner, JSONL samples, tests, branch commit |
| 10 Acceptance criteria | Two samples, cadence window, alert checks, gate pass, docs |
| 11 Tests and probes | Door run, signed `debian-run`, compile, bounded window run, prose gate |
| 12 Evidence requirements | Paths, UTC times, row ids, digests, exact commands, refusal codes |
| 13 External side effects | Commons rows under `sable`, branch commit and push, zero cost |
| 14 Human approvals | Ala brief and Buffy answers |
| 15 Delegation | None |
| 16 Risks | Debian ssh down, disk tight on `F:`, sample load, password exposure |
| 17 Completion and refusal | Complete when samples, cadence, alerts, gate and worktree proofs hold. Refusals go on record. |

## Eight: proofs and records

| Check | Result |
|---|---|
| Debian sample | Held at `2026-12-27T08:32:52Z`, door `debian-run`, exit `0`. |
| Windows sample | Held at `2026-12-27T08:31:09Z`, door `run`, exit `0`. |
| RCON tick query | Held through `debian-rcon-tick.sh`, exit `0`, average `4.6` ms per tick, P99 `9.8` ms. |
| Debian helper | Digest `45d2823b524eb7afbd57e48e5de7f456e274212ce6357caf62b8403732d03916`. |
| Clean worktree | Door `worktree` held on `sable/perf-monitor` after cleanup. |
| Removed old tree | Door `remove-tree` removed `lives/sable/door-commons-row`, `5883` files, listing digest `blake3:67b8bb872b977965aea70adf80a83b90de1e1e1f94f760e3b1c3a3b06e1d6b4d`. |
| First commons row | Row `27321` at `2026-12-27T08:38:38Z`. |
| Second commons row | Row `27746` at `2026-12-27T08:51:19Z`. |
| Third commons row | Row `28035` at `2026-12-27T09:00:28Z`. |
| First commit | `22e90bfa44cffa519f066e8e0ffb2cbe8f4982c1`, author `Sable <sable@family>`. |
| PWA probe script | `projects/systems_orchestration_manager/T-SABLE-0066-pwa-probe.sh`, bounded at `8` seconds per request. |
| PWA probe sample `1` | `2026-12-27T11:04:06Z` health HTTP `000`, `8.003` s, timeout `true`. History HTTP `401`, `0.589` s, timeout `false`. |
| PWA probe sample `2` | `2026-12-27T11:04:20Z` health HTTP `200`, `0.032` s, timeout `false`. History HTTP `401`, `2.998` s, timeout `false`. |
| PWA probe sample `3` | `2026-12-27T11:04:23Z` health HTTP `200`, `0.031` s, timeout `false`. History HTTP `000`, `8.002` s, timeout `true`. |
| PWA probe sample `4` | `2026-12-27T11:19:29Z` health HTTP `000`, `8.002` s, timeout `true`. History HTTP `000`, `8.002` s, timeout `true`. |
| PWA stall snapshot | Sample `4` at `2026-12-27T11:19:29Z` caught a `/health` timeout and took one snapshot. |
| Snapshot process | Service pid `412368`, `234` threads. Two of the first `12` threads were in D state: `folio_wait_bit_common` and `ext4_block_write_begin`. |
| Snapshot log tail | Last `8` lines held `429` admission retries. One line said `checkpoint: busy=1` and a reader held the WAL. |
| Snapshot database | `chat.db` size `74514432`. `chat.db-wal` size `6880432`. `chat.db-shm` size `32768`. |
| PWA snapshot commons row | Held row `29964` at `2026-12-27T11:48:19Z`. Two earlier attempts failed with curl exit `143`. |
| PWA follow-up commons row | Held row `30246` at `2026-12-27T12:07:02Z`. |
| Detailed evidence | `projects/systems_orchestration_manager/T-SABLE-0066-evidence.json`. |
| Next ticket | `T-SABLE-0067`, GitHub issue `182`, for high Debian load. |

## Nine: what is not proven

The cadence runner and alert code have no live run yet.
The cause of the high Debian load has no proof yet.

The PWA probe shows an intermittent stall in three of four samples.
One endpoint timed out while the other answered, and the slow endpoint changed between samples.
The service answered both endpoints in one sample, but one answer was slow.

The snapshot caught one stall while both endpoints timed out. The probe does not prove the cause of the stall.

Sable opened the next ticket for the high-load work.
The first prose gate refusal stays on the record in section One.

## Ten: two leads note

One lead is the service itself on local disk. At the stall, two service threads waited on disk writes.

The log held a stuck WAL checkpoint. The service had many threads and kept refusing admission.

The other lead is the sshfs git load on the same Debian machine. The high-load ticket probe measured high load, high iowait and seven git tasks in D state on `/mnt/f`.

| Reading | Stall snapshot | Healthy snapshot |
|---|---|---|
| Time | `2026-12-27T11:19:29Z` | `2026-12-27T11:44:36Z` |
| `/health` | HTTP `000`, `8.002` s, timeout `true` | HTTP `200`, `2.880` s, timeout `false` |
| `/api/history` | HTTP `000`, `8.002` s, timeout `true` | HTTP `401`, `0.504` s, timeout `false` |
| Service threads | `234` | `246` |
| Early D-state threads | Two: `folio_wait_bit_common`, `ext4_block_write_begin` | None in first `12` |
| Log tail | `429` retries and `checkpoint: busy=1 log=1458 checkpointed=1458` | `429` retries and `checkpoint: busy=1 log=449 checkpointed=395` |
| `chat.db` size | `74514432` bytes | `75341824` bytes |
| `chat.db-wal` size | `6880432` bytes | `8272` bytes |
| `chat.db-shm` size | `32768` bytes | `32768` bytes |

Readings that support the local disk and WAL lead:
- Two D-state threads waited in the ext4 and folio paths at the stall.
- The stall WAL was much larger than the healthy WAL.
- Both endpoints timed out at the stall and answered without timeout when healthy.

Readings that break the local disk and WAL lead:
- The healthy snapshot had more threads than the stall snapshot.
- The healthy log still held the checkpoint busy line and admission refusals.
- Thread count and the checkpoint busy line alone do not explain the stall.

Readings that support the sshfs git load lead:
- A stall snapshot with high load, high iowait and git D-state tasks on `/mnt/f` ties both leads.
- The earlier high-load ticket probe found those readings.

Readings that break the sshfs git load lead:
- If sshfs git load stays high while the service answers well, that breaks the sshfs lead.
- The healthy snapshot did not measure load or git D-state, so this check stays open.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".

## Eleven: log file settings and holder snapshot

### Database open and settings

| Item | Reading | Source |
|---|---|---|
| Open call | `sqlite3_open(db_path, &db)` | `projects/basement-chat/server/posix/basement_chat_posix.cpp` lines `754` to `761` |
| Live source read | `/srv/basement-chat/server/posix/basement_chat_posix.cpp`, `487436` bytes, digest `blake3:40d903716a72362b89422407bea27947e01e47ad6b77530f837777ecb0eddc36` | door `debian-run` `/bin/cat`, held `true`, exit `0` |
| Busy timeout | Checked source sets `sqlite3_busy_timeout(db, 4000)` (`4` s). Live source sets `sqlite3_busy_timeout(db, 15000)` (`15` s). | checked source lines `754` to `761`. Live source lines `817` and `809` to `833`. |
| Journal mode | `WAL` via `PRAGMA journal_mode=WAL` once per process using `g_store_wal` | live source lines `796`, `818` to `831`, header bytes `18` and `19` are `2`, `-wal` and `-shm` exist |
| Automatic checkpoint | SQLite default `1000` pages | no `wal_autocheckpoint` string in live binary or checked source |
| Page size | `4096` bytes | `chat.db` header bytes `16` and `17` are `16` and `0` |
| Default checkpoint threshold | `4096000` bytes (`1000` pages times `4096` bytes) | SQLite default and page size |
| Explicit checkpoint | Cadence thread runs `PRAGMA wal_checkpoint(TRUNCATE)` at most once every `300` s on its own connection with `sqlite3_busy_timeout(db, 5000)`. It logs busy then closes. | live source lines `836` to `865`, live binary string |
| Checkpoint busy log | `checkpoint: busy=%d log=%d checkpointed=%d (a reader held the WAL)` | live source lines `856` to `863`, service log |

The live source opens the database in `db_open()`.
That helper sets the busy timeout to fifteen seconds.
The earlier reading of four seconds came from the old checked-out source.

The live source runs the WAL journal pragma once per process.
It also runs the truncate checkpoint on a cadence thread every five minutes.
Neither the checked source nor the live binary sets `wal_autocheckpoint`, so the SQLite default applies.

The log can pass the default threshold while a reader blocks the truncate checkpoint.
At the first stall snapshot, the log tail held `checkpoint: busy=1 log=1458 checkpointed=1458`.
The WAL file was much larger than the default threshold.

The handle follow-up, live close path and service change now sit in the new follow-up ticket.

### Paired snapshot with load and open files

| Reading | Healthy sample `8` | Stall sample `9` |
|---|---|---|
| Time | `2026-12-27T11:57:46Z` | `2026-12-27T11:58:17Z` |
| `/health` | HTTP `200`, `0.031` s | HTTP `000`, `8.003` s, timeout |
| `/api/history` | HTTP `401`, `1.995` s | HTTP `000`, `8.003` s, timeout |
| Service threads | `255` | `264` |
| `load1` | `11.52` | `13.02` |
| `iowait` percent | `42.9` | `89.3` |
| `git` D-state tasks | `5` | `5` |
| `chat.db-wal` bytes | `103032` | `671592` |
| Open `chat.db` fds | `6` | `12` |
| Open `chat.db-wal` fds | `2` | `10` |
| Open `chat.db-shm` fds | `1` | `1` |
| WAL holder pids | `412368` only | `412368` only |

The new probe snapshot records load, iowait, git D-state tasks and service open files.
Every service thread showed the same open WAL files because the process shares one file table.

All service threads showed every open WAL descriptor at the stall.
No other process held `chat.db-wal` open in that snapshot.

The service process holds the WAL open through its own SQLite connections.
Open files cannot name one service thread as a reader because Linux threads share one file table.
The stall snapshot showed more open WAL descriptors than the healthy snapshot.

The healthy sample still had high load and five git D-state tasks.
Those readings break high load or git D-state alone as the cause.

The stall had much higher iowait and more open WAL descriptors.
The local disk and WAL lead stays stronger.

### Smallest change and risks

| Change | Size | Effect | Risk |
|---|---|---|---|
| `PRAGMA wal_autocheckpoint = 256` in `db_open()` | One line | Runs automatic checkpoints near `1048576` bytes instead of `4096000` bytes | More checkpoint I/O and more busy checkpoint lines. A held reader can still grow the log. |
| `PRAGMA journal_size_limit = 1048576` | One line | Caps WAL file size after a successful checkpoint | No effect while a reader blocks the checkpoint. |
| Lower `sqlite3_busy_timeout` below `4000` ms | One value | Returns busy errors sooner | More `SQLITE_BUSY` errors and more refused admission waits. The WAL still grows. |
| Switch from `WAL` to `DELETE` journal mode | One pragma change | Removes the large WAL file | Readers block writers directly. This likely increases stalls. |
| Close extra SQLite connections or end long read transactions | Larger code change | Removes a reader that blocks `PRAGMA wal_checkpoint(TRUNCATE)` | Touches request and stream lifetimes. A wrong close can break active streams. |

The smallest change is one line in `db_open()`.
This lower threshold keeps the log smaller between successful checkpoints.
It does not remove a held reader, so the log can still grow while a reader is open.

The effective change for the busy checkpoint is to release the held connection.
Open files show the service's own WAL descriptors. They do not identify the single connection or thread.

Sable read only and changed nothing in the service.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".
