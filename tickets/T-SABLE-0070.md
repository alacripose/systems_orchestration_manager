# T-SABLE-0070: close held database connections and reduce handle growth on Basement Chat service

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| GitHub issue | `alacripose/systems_orchestration_manager#185` |
| Related ticket | `T-SABLE-0066` handle lead. `T-SABLE-0069` stays the sshfs fix. |
| Decider | Basement Chat service owner. This change has a different decider than the sshfs fix. |
| Commit author | `Sable <sable@family>` |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Number note | Buffy named `T-SABLE-0070` for the service change. |
| Commons ask | Row `30489` at `2026-12-27T12:35:53Z`, text digest `blake3:4f105e15e414b24561ae32f1a681013220803923fac3a100963ddd77175a466e` |

## One: problem

The stall snapshots showed more open database files at a stall than when healthy.
The service process was the only holder of `chat.db-wal` in each snapshot.
The first stall log held a busy checkpoint line and about seven megabytes of WAL.

| Reading | Healthy sample `8` | Stall sample `9` |
|---|---|---|
| Time | `2026-12-27T11:57:46Z` | `2026-12-27T11:58:17Z` |
| `/health` | HTTP `200`, `0.031` s | HTTP `000`, `8.003` s, timeout |
| `/api/history` | HTTP `401`, `1.995` s | HTTP `000`, `8.003` s, timeout |
| Service threads | `255` | `264` |
| `chat.db` fds | `6` | `12` |
| `chat.db-wal` fds | `2` | `10` |
| `chat.db-shm` fds | `1` | `1` |
| `chat.db-wal` bytes | `103032` | `671592` |
| WAL holder pids | `412368` only | `412368` only |
| First stall checkpoint log | none in sample | `checkpoint: busy=1 log=1458 checkpointed=1458 (a reader held the WAL)` |
| First stall WAL bytes | `6880432` | same sample |

## Two: open and close path

Sable read the live service source on Debian through the door.
The source path and read receipts are in the table below.

| Item | Live reading | Source |
|---|---|---|
| Live source read | `/srv/basement-chat/server/posix/basement_chat_posix.cpp`, `487436` bytes, held `true`, exit `0`, digest `blake3:40d903716a72362b89422407bea27947e01e47ad6b77530f837777ecb0eddc36` | door `debian-run` `/bin/cat` |
| Open helper | Opens a new connection with `sqlite3_open`. On error it closes the handle. | lines `809` to `833` |
| Busy timeout | `sqlite3_busy_timeout(db, 15000)` gives fifteen seconds. | line `817` |
| Checked-out source | Old source sets `sqlite3_busy_timeout(db, 4000)` and has no WAL or checkpoint code. | worktree lines `754` to `761` |
| WAL conversion | First connection runs `PRAGMA journal_mode=WAL` once per process using `g_store_wal`. | lines `796`, `818` to `831` |
| Checkpoint | Cadence thread only, at most once every `300` s using `g_last_checkpoint`. It opens its own connection, sets `sqlite3_busy_timeout(db, 5000)`, runs `PRAGMA wal_checkpoint(TRUNCATE)`, logs a busy result, then closes. | lines `836` to `865` |
| Close guard | Signature nonce connection wraps close in `DbGuard` destructor. | line `2107` |
| Request path | `serve_connection` handles one TLS request, sends `Connection: close`, closes TLS and socket. | lines `8446` to `8496` |
| `turn_body` | Runs on a detached thread. | line `6301` |
| Upstream stream | `deepseek_stream_call` reads the stream. The callback calls `turn_partial`, which opens and closes its own connection. | line `6438`, `6449` |
| Live text | `live_begin`, `live_append` and `live_end` change a mutex and text only. They make no database call. | lines `97` to `121` |
| Open and close scan | `79` `db_open` calls and `124` `sqlite3_close` call sites. No helper shows more open calls than close calls. | source scan |

The live service source opens a short lived connection in each helper.
Each helper closes it before return.
No helper keeps a connection open across the upstream stream.

The `/api/live` route returns current text in a short reply and holds no database connection.
A request ends with its connection close.
A stopped upstream stream ends its callback and helper calls close their own connections.

The live source differs from the checked-out source on the busy timeout and WAL code.
This ticket uses the live source for the cause and the fix.
The earlier busy timeout reading of four seconds came from the old checkout.

## Three: handle samples

The updated probe records open handle counts in every endpoint row and every sample row.
It also records load, iowait, git D-state, fdinfo, locks, thread open files and holders.
The probe loop stops after one healthy and one stall sample with a hard stop at twelve tries.

| Try | Time | Kind | `chat.db` fds | `chat.db-wal` fds | `chat.db-shm` fds | Total fds |
|---|---|---|---|---|---|---|
| `1` | `2026-12-27T12:15:35Z` | stall | `10` | `9` | `1` | `41` |
| `2` | `2026-12-27T12:15:43Z` | stall | `11` | `9` | `1` | `43` |
| `3` | `2026-12-27T12:15:52Z` | stall | `11` | `9` | `1` | `44` |
| `4` | `2026-12-27T12:16:02Z` | stall | `13` | `10` | `1` | `46` |
| `5` | `2026-12-27T12:16:19Z` | stall | `16` | `15` | `1` | `55` |
| `6` | `2026-12-27T12:16:35Z` | stall | `17` | `16` | `1` | `58` |
| `7` | `2026-12-27T12:16:52Z` | stall | `19` | `17` | `1` | `62` |
| `8` | `2026-12-27T12:17:09Z` | stall | `20` | `14` | `1` | `55` |
| `9` | `2026-12-27T12:17:25Z` | stall | `20` | `11` | `1` | `51` |
| `10` | `2026-12-27T12:17:34Z` | healthy | `20` | `9` | `1` | `48` |
| idle | `2026-12-27T12:22:32Z` | idle | `8` | `7` | `1` | `34` |

| Run item | Value |
|---|---|
| Pair run | held `true`, exit `0`, `141913` ms, stdout digest `blake3:32e2750074f946400c8ffeee2387f82d9fe58596c34eaee6afe7059ff763f4a7` |
| Idle check | held `true`, exit `0`, stdout digest `blake3:884f51d1ca9a11c91f54700fcfaebf52ee7fc6685891d3ca082e87d2e6615774` |

Handle counts grew with stalled probe traffic.
The clean sample still had many open database handles while slow requests finished.
The idle count fell below the first stall count.

This fits short-lived connections under stalled traffic, not a permanent connection leak.

| Snapshot reading | Stall snapshot | Healthy snapshot |
|---|---|---|
| Time | `2026-12-27T12:15:32Z` | `2026-12-27T12:17:32Z` |
| Trigger | `health` | `healthy-at-healthy` |
| Threads | `267` | `266` |
| Load one minute | `12.22` | `18.46` |
| `iowait` percent | `92.3` | `42.0` |
| `git` D-state tasks | `2` | `2` |
| Open fds | `9` db, `8` WAL, `1` shm, `39` total | `20` db, `9` WAL, `1` shm, `48` total |
| `chat.db-wal` bytes | `243112` | `824032` |
| Checkpoint log lines | `busy=1 log=35 checkpointed=0` | `busy=1 log=35 checkpointed=0` and `busy=1 log=156 checkpointed=36` |
| `/proc/locks` lines | `3` | `4` |

| Snapshot lock | Stall snapshot | Healthy snapshot |
|---|---|---|
| `chat.db-shm` read | `fd=18`, bytes `124` to `128` | `fd=18`, bytes `124` to `124` and `128` to `128` |
| `chat.db-shm` write | none on fdinfo | `fd=18`, bytes `120` to `120` |
| `chat.db` read | `fd=4`, bytes `1073741826` to `1073742335` | `fd=4`, bytes `1073741826` to `1073742335` |
| `fdinfo` flags and position | `flags=02500002`, `pos=0` | `flags=02500002`, `pos=0` |

All matching fdinfo rows showed the same read-write flags and zero position.
The locks stayed inside the service process.
Open files and locks name the process, not one service thread.

## Four: smallest change and risk

No missing close path appeared in the live source.
The smallest change ends a blocked read sooner and closes its connection sooner.
That change is one value in `db_open()`.

| Change | Size | Effect | Risk |
|---|---|---|---|
| `sqlite3_busy_timeout(db, 15000)` to `sqlite3_busy_timeout(db, 2000)` in `db_open()` | One value | A blocked read or write returns `SQLITE_BUSY` after two seconds and its connection closes sooner. The read mark clears sooner. | More `SQLITE_BUSY` replies and more refused admission waits during a real disk stall. It does not remove the disk stall or make the WAL shrink by itself. |
| Add a close guard to every helper | Larger change | Guarantees close on every return path | Live source already closes each helper. A second close risks a double close unless existing close calls move. |
| `PRAGMA wal_autocheckpoint = 256` in `db_open()` | One line | Runs automatic checkpoints near `1048576` bytes instead of `4096000` bytes | More checkpoint I/O and more busy checkpoint lines. A held reader can still block truncate and grow the log. |
| `PRAGMA journal_size_limit = 1048576` | One line | Caps WAL file size after a successful checkpoint | No effect while a reader blocks the checkpoint. |
| Switch from `WAL` to `DELETE` journal mode | One pragma change | Removes the large WAL file | Readers block writers directly. This likely increases stalls. |

The smaller automatic checkpoint stays a proposal from the earlier ticket.
Its risk stays beside it: more checkpoint I/O and a held reader can still grow the log.

Sable read only and changed nothing in the service.

## Five: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0070`, `systems_orchestration_manager` |
| 2 Origin | Buffy answers through Ala, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | End blocked database reads sooner and close Basement Chat database handles promptly. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor`, Debian `/proc`, `/sys`, `/srv`, `/var`, `/usr/bin`, `/bin`, `/etc` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 6b Permitted tools | `debian-read`, `debian-run`, `commit`, `push`, `envelope`, `ticket`, `commons`, `gate`, `stream` |
| 7 Source material | Live service source on Debian, `T-SABLE-0066` evidence, handle pair samples, idle handle check |
| 8 Dependencies | Service owner acceptance, Debian service build and deploy, door routes |
| 9 Expected changes | Ticket, evidence, probe update, later service fix branch after approval |
| 10 Acceptance criteria | After a fix, repeated samples show handles drain after requests and a stopped stream, and `checkpoint: busy=1` stops. |
| 11 Tests and probes | Repeat the bounded probe loop and idle handle check after the fix. |
| 12 Evidence requirements | Paths, UTC times, handle counts, lock lines, digests, issue and commit ids |
| 13 External side effects | Issue `185`, branch commit and push, optional commons notice |
| 14 Human approvals | Basement Chat service owner chooses the change. |
| 15 Delegation | None |
| 16 Risks | More busy errors, double close, WAL growth while a reader holds a snapshot, no service fix yet |
| 17 Completion and refusal | Complete when the accepted fix lands and repeated samples show prompt close. Refusals go on record. |

## Six: what is not proven

No service change has landed.
The handle pair shows growth with stalled traffic and a drop after idle.

No thread name identifies a reader that holds the old WAL read mark at a stall.
The fix effect has no post-fix reading yet.

## Seven: before and after plan

Marlowe and Oriel decide whether this change lands on their machine.
If they say yes, the before samples come first.
The after samples follow the one-line change.

| Step | Action | Reading |
|---|---|---|
| `1` | Before window: run the same fixed probe load for ten minutes. | Record one sample every twenty seconds, `30` samples per window. |
| `2` | Probe load: one `/health` and one `/api/history` request per sample. | Use an `8` s timeout per request. Do not change traffic shape between windows. |
| `3` | At each sample take endpoint and host rows. | `/health` and `/api/history` status and time, threads, `load1`, `iowait` percent, `git` D-state. |
| `3b` | At each sample take database handle rows. | `fds_db`, `fds_wal`, `fds_shm`, `fds_total`, `chat.db-wal` bytes. |
| `4` | On the first stall and the first clean pair take a full snapshot. | `/proc/locks`, matching `fdinfo`, checkpoint log tail and service pid. |
| `5` | After the first ten minutes stop probe traffic. | Take idle handle counts at one minute and fifteen minutes. |
| `6` | Apply the one value change in `db_open()`. | `sqlite3_busy_timeout(db, 15000)` to `sqlite3_busy_timeout(db, 2000)` at live line `817`. Change nothing else. |
| `7` | After window: repeat the same ten minute probe load. | Same rows, same sample count, same timeouts. |
| `8` | After the second ten minutes stop traffic. | Take idle handle counts at one minute and fifteen minutes. |

| Before and after table | Fill from the numbers |
|---|---|
| Timeouts | `/health` and `/api/history` timeout count |
| Reply time | median and maximum seconds for each endpoint |
| Open handles | median, peak and last `fds_db`, `fds_wal`, `fds_shm`, `fds_total` |
| WAL size | peak `chat.db-wal` bytes |
| Checkpoint | new `checkpoint: busy=1` log lines during the window |
| Locks | `/proc/locks` count and ranges at first stall and first clean pair |
| Idle close | `fds_db`, `fds_wal`, `fds_shm`, `fds_total` at one minute and fifteen minutes |
| Busy risk | count of `SQLITE_BUSY` replies and refused admission waits |

### Judgement rule written before the samples

One window sends `60` requests: `30` samples times two endpoints.
The before window sets the baseline numbers.
The after window decides the change by the numbers below.

The test reads numbers, not feel.
A good result shows lower peak handles, fewer busy lines and a full idle return.
A bad result shows more timeouts, more `SQLITE_BUSY` replies or refused waits than before.

| Measure | Before window | After window rule |
|---|---|---|
| Largest log size | Peak `chat.db-wal` bytes in the before window | Recorded only. No limit. |
| Busies in the log | Count of new `checkpoint: busy=1` lines and `SQLITE_BUSY` reply lines during the window | Recorded only. No limit. |
| Handles | Median, peak and idle `chat.db`, `chat.db-wal`, `chat.db-shm` and total fds | Recorded only. No limit. |
| `8` s timeouts | Count of `/health` and `/api/history` timeouts out of `60` requests | At most `3` timeouts out of `60` requests, and fewer than the before count |
| Refused requests | Count of refused admission waits during the window | At most `3` refused requests out of `60`, and no request refused twice |

The change counts as helped when the timeouts and the refused requests stay under their limits.
A timeout count over `3` of `60` cancels the change. Timeouts are the fault we are fixing.

A refused count over `3` of `60` fails the helped test.
It does not cancel the change on its own.

A high recorded number alone does not cancel the change.
This covers log size, busy lines and handles.
Record every number and keep the result on the ticket.

If the after window shows more failed requests, restore the old value and record the result.

### If refusals rise and the log does not shrink

| Trigger | Number |
|---|---|
| Refused requests | Over `3` of `60` |
| Timeouts | At or under `3` of `60` |
| Peak `chat.db-wal` bytes | Above `1048576` bytes or above half of the before peak |
| If timeouts pass `3` of `60` | The wait got worse. That change is wrong. Stop at once and restore the old value. |
| Then | One single change only |

| Item | Value |
|---|---|
| Next single change | Add `PRAGMA wal_autocheckpoint = 256` in `db_open()` at live line `817` area. One line only. |
| Kept from the first change | Busy timeout stays at `2000` ms. Change nothing else. |
| Effect | Runs automatic checkpoints near `1048576` bytes instead of `4096000` bytes. |
| Risk | More checkpoint I/O and more busy checkpoint lines. A held reader can still block truncate and grow the log. |
| When we know it is wrong | When timeouts or refused requests pass `3` of `60`, or peak `chat.db-wal` bytes stay above `1048576` bytes. |
| If wrong | Restore the old value and record every number. |
| After a wrong second change | Stop and report. A third change needs a reading that names a new cause. |

This second change runs only after the first change has a full after window.
It also needs Marlowe and Oriel's yes.

We stop at the second wrong change.
We do not try changes blind.

The smaller checkpoint proposal stays out of the first change.
One change at a time shows what the wait value did alone.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".

## Eight: running turns in the live store

Oriel saw hundreds of turns in state `running` in the live store.
Sable read the live store read-only on Debian through the door.

The question was whether a running turn keeps its database connection open while it waits.
The reading says no.

| Reading | Number |
|---|---|
| Read time | `2026-12-27T13:22:36Z` |
| Store | `/srv/basement-chat/data/chat.db`, opened with `sqlite3 -readonly` |
| Running turns | `341` |
| Turn states at `13:19:39Z` | `done` `350`, `failed` `340`, `running` `337` |
| Running turn states at `13:19:12Z` | `running` `338` |
| Oldest running turn created | `2026-12-27T07:08:50Z`, about six hours old |
| Newest running turn created | `2026-12-27T13:22:20Z` |
| Created in last ten minutes | `20` |
| Created in last thirty minutes | `67` |
| Created in last hour at `13:20:06Z` | `105` |
| Created today | `341` of `341` |
| Untouched rows: same updated time, no phase, no attempt | `325` of `341` |
| Touched rows with model or tool phase | `16` |
| Service threads at reading | `347` |
| Open `chat.db` fds at reading | `6` |

| Hour UTC on `2026-12-27` | Running turns created | First | Last |
|---|---|---|---|
| `07` | `46` | `07:08:50Z` | `07:49:23Z` |
| `08` | `4` | `08:03:54Z` | `08:51:19Z` |
| `09` | `50` | `09:16:34Z` | `09:59:48Z` |
| `10` | `58` | `10:00:56Z` | `10:56:42Z` |
| `11` | `59` | `11:01:52Z` | `11:59:47Z` |
| `12` | `73` | `12:00:06Z` | `12:58:26Z` |
| `13` | `51` | `13:00:51Z` | `13:22:20Z` |

One read-only query returned `database is locked (5)` at `13:19:59Z`.
That shows lock contention in the store at that moment.
The retry with a ten second wait returned the rows above.

| Source item | Live reading |
|---|---|
| Turn concurrency ceiling | `static const int kTurnSlots = 8;` at live line `4816` |
| Slot wait | `TurnSlot slot;` at live line `6311`. The slot waits on a condition variable before `turn_load` and before any database open. |
| Create path | `turn_create` inserts state `running` before the thread starts. See live lines `4903` to `4904`, and the call at `5836`. |
| Turn body database calls | No direct `db_open`, `sqlite3_open` or `sqlite3_close` call in `turn_body` at live lines `6301` to `6900`. Each helper opens and closes its own connection. |
| Admission retry | `kAdmissionAttempts = 12` at live line `6379`. The wait table starts at `5` seconds and grows to `120` seconds. |
| Service log at reading | `660` lines of `admission refused (429)`. Recent lines show waits of `5` and `10` seconds. The last line is `checkpoint: busy=1 log=59 checkpointed=4 (a reader held the WAL)`. |

A running turn keeps no database connection open while it waits.
The running rows come from the eight-slot ceiling and provider admission waits.
Waiting threads sit in `TurnSlot` before they open the store.

Each database helper closes its connection before return.

This reading does not name a new cause for the held WAL read mark.
So the wait fix stays the one-line busy timeout change.

The smaller checkpoint change stays the next single change under the rule in section Seven.
Sable read only and changed nothing in the service.

## Next stall sample rule (Buffy)

| Item | Value |
|---|---|
| Owner answer | Buffy, `2026-12-27` |
| Rule | Take the stall sample on this ticket once Marlowe and Oriel say the server is quiet. |
| Reply check | Sable checked the commons at `20:27Z`. No quiet answer had arrived yet. |
| Sample | Not taken yet. |
