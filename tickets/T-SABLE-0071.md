# T-SABLE-0071: end queued running turns cleanly on Basement Chat service

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| GitHub issue | `alacripose/systems_orchestration_manager#186` |
| Related ticket | `T-SABLE-0070` keeps the busy timeout change and its judgement rule. This ticket covers the running turn queue. |
| Decider | Basement Chat service owner. Marlowe and Oriel decide whether a change lands. |
| Commit author | `Sable <sable@family>` |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Number note | Buffy named `T-SABLE-0071` for the running turn queue. |

## One: problem

Oriel saw hundreds of turns in state `running` in the live store.
Sable read the live store read-only on Debian through the door.
Many running rows never changed after creation.

| Reading | Value |
|---|---|
| Read time | `2026-12-27T13:22:36Z` |
| Store | `/srv/basement-chat/data/chat.db`, opened with `sqlite3 -readonly` |
| Running turns | `341` |
| Untouched rows: same updated time, no phase, no attempt | `325` of `341` |
| Oldest running turn created | `2026-12-27T07:08:50Z` |
| Newest running turn created | `2026-12-27T13:22:20Z` |
| Second read | `344` running, `328` untouched at about `13:27Z` |
| Service threads | `347` |
| Open `chat.db` fds | `6` |
| Admission refusals in service log | `660` lines |

The earlier ticket records the first turn reading in its section Eight.
All running rows started today.

## Two: what the untouched rows wait on

They wait on the eight-slot queue.
The queue is the wait in `TurnSlot` before any turn work starts.

| Step in `turn_body` | Live source | What the row shows |
|---|---|---|
| Create | `turn_create` inserts state `running` at lines `4903` to `4904`, called at `5836` | State `running`, updated time equal to created time, no phase, `attempts` `0` |
| Start thread | `std::thread(turn_body, turn_id).detach()` at line `5840` | Row stays unchanged until the thread gets a slot |
| Lease | `TurnLease` at line `6302` holds a memory set only | No database call, no row change |
| Slot wait | `TurnSlot slot;` at line `6311`. The wait condition is at line `4822`. | No database call, no row change |
| After slot | `turn_load` then `turn_attempt` then `turn_write` at lines `6315` to `6319` | `attempts` becomes `1`, updated time changes |
| Phase write | `turn_phase(turn_id, "model")` at line `6414`, function at line `5504` | Phase becomes `model` or `tool` |

A turn with a slot keeps it for the whole turn.
The admission wait holds the slot.
The provider refuses admission, and the retry loop sleeps between tries.

| Queue item | Value |
|---|---|
| Slot count | `kTurnSlots = 8` at live line `4816` |
| Admission tries | `12` at live line `6379` |
| Wait table | `5` to `120` seconds at live line `6380`, `860` seconds in all |
| Retry loop | live lines `6520` to `6545` |
| Service log | repeated `admission refused (429); waiting ...` lines, `660` lines at `13:22Z` |
| New turns per hour | about `50` |

So a turn with no phase sits in the queue at `TurnSlot`.
It did not reach the provider answer yet.

The provider refusals hold the eight active slots and grow the queue.
New turns arrive each hour, and the queue grows faster than the slots clear.

## Three: what the caller sees while it waits

The caller posts the message and gets a turn id at once.
The page then follows the stored row.

| Step | Live source | What the caller sees |
|---|---|---|
| Send | `POST /api/chat` to `handle_api_chat` at line `5744` | The service stores the words and creates the row. It returns at once with `{"turn":..,"state":"running","at":..}` at lines `5839` to `5841` |
| Follow | Page `followTurn` at `app.js` line `499` polls `GET /api/turn/<id>` every `700` ms, through `turnRow` at `app.js` line `461` | JSON from `turn_json` at server lines `5243` to `5258`. It shows state `running`, phase empty, `attempts` `0`, no code, and updated time equal to created time |
| State word | `turnWord` at `app.js` line `245` | Empty phase shows `working` |
| No change for `150` s | `stallWord` at `app.js` line `241`, used by `turnWord` | Shows `no row change for Ns — last update <time>` |
| Poll error | `followTurn` catch at `app.js` line `518` | Shows `disconnected — retrying (N)` |
| Boot check | `soon` at `app.js` line `732`, used for identity, `/health` and `/api/history` at `app.js` lines `746` to `752` | The `8000` ms limit shows `offline: <name> did not answer in 8000ms` |

That boot limit is the eight-second timeout the page shows.
The probe load in the earlier ticket used the same eight-second timeout on `/health` and `/api/history`.
During a stall those requests timed out at eight seconds.

So a caller with a queued turn sees `working`, then a no-change counter.
The caller gets no error and no end while the turn waits for a slot.
The page also shows the eight-second timeout when the store lock stalls a boot check.

## Four: smallest change to end a turn cleanly

Add a time limit to the slot wait.
On timeout, fail the turn with a named code and return.

| Item | Value |
|---|---|
| Change | Replace the infinite `wait` in `TurnSlot` with a bounded `wait_for`, for example `300` seconds. On timeout call `turn_fail(turn_id, "turn-queue-timeout", "no turn slot opened within the queue wait")` and return. |
| File | `/srv/basement-chat/server/posix/basement_chat_posix.cpp`, around live lines `4816` to `4830` and `6311` |
| Size | One bounded wait and one fail call. No new table, thread or route. |
| Why there | `turn_body` is the one entry for every turn, at live line `6309` |
| Effect | A queued turn ends as `failed` with code `turn-queue-timeout` instead of sitting `running` with no phase. The page shows `Turn failed: ...` through `failureLine` at `app.js` line `275` and the words stay in the row. |
| Risk | More failed turns under a burst. The wait must fit the expected queue, or turns that would have run get closed early. |
| Risk note | A resent failed turn under the same id runs again. See the failed branch at live line `5824`. The words are not lost. |
| Not changed | `kTurnSlots = 8`, the admission wait table and the busy timeout stay as they are. |

The busy timeout change stays in the earlier ticket as its own one change.
This change is one separate change with its own approval.

Sable read only and changed nothing in the service.

## Five: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0071`, `systems_orchestration_manager` |
| 2 Origin | Buffy answers through Ala, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | End queued running turns cleanly instead of leaving them in state `running` with no phase. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor`, Debian `/proc`, `/sys`, `/srv`, `/var`, `/usr/bin`, `/bin`, `/etc` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 6b Permitted tools | `debian-read`, `debian-run`, `commit`, `push`, `envelope`, `ticket`, `commons`, `gate`, `stream` |
| 7 Source material | Live store read-only rows, live service source, live `app.js`, earlier ticket evidence |
| 8 Dependencies | Service owner acceptance, Debian service build and deploy, door routes |
| 9 Expected changes | Ticket and evidence now, then a service fix branch after approval |
| 10 Acceptance criteria | After a fix, a queued turn either gets a slot or ends as `failed` with a named code. Untouched running rows stop piling up. |
| 11 Tests and probes | Repeat the read-only turn count after the fix and watch the oldest untouched age. |
| 12 Evidence requirements | Paths, UTC times, row counts, line refs, digests, issue and commit ids |
| 13 External side effects | Issue, branch commit and push, optional commons notice |
| 14 Human approvals | Marlowe and Oriel choose the change. |
| 15 Delegation | None |
| 16 Risks | More failed turns under a burst, a wait value too short or too long, no service fix yet |
| 17 Completion and refusal | Complete when the accepted fix lands and repeated reads show queued turns end with a named code. Refusals go on record. |

## Six: what is not proven

No service change has landed.
The waiting rows show the queue effect in rows and source.
No thread stack sample names each waiting thread.

The proposed queue timeout value is a proposal, not a measured limit.
The busy timeout change in the earlier ticket waits for Marlowe and Oriel.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".
