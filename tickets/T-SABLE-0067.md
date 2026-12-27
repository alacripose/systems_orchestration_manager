# T-SABLE-0067: high Debian load on 2026-12-27

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/high-debian-load` |
| Worktree | `lives/sable/perf-monitor` |
| Base | `sable/perf-monitor` at `085e16e` |
| Commit author | `Sable <sable@family>` |
| GitHub issue | `alacripose/systems_orchestration_manager#182` |
| Evidence file | `projects/systems_orchestration_manager/T-SABLE-0067-evidence.json` |

## One: task

Find the cause of high load on the Debian host.
Buffy named this work next after the monitoring cadence.
The `08:09` to `08:10` incident starts the record.

## Two: starting evidence

| Item | Value |
|---|---|
| Debian sample | `2026-12-27T08:32:52Z`, door `debian-run`, exit `0` |
| Load | `8.06`, `10.64`, `12.05` for one, five and fifteen minutes |
| Alert value | One-minute load `8.06` |
| Memory | Available `1838240` kB of `5983268` kB |
| Swap | Free `1980` kB of `717992` kB |
| Root disk | `80` percent used, `8406261760` bytes free |
| Services | `popit-basement-chat`, `minecraft-26.4`, `basement-partner`, `basement-name`, `popit-basement-chat-tunnel` active |
| Top CPU | `python3` pid `338319` at `20.5` percent, `java` pid `1238` at `14.2` percent |
| Lag lines | `40431ms` or `808` ticks at `01:31:19`, `37230ms` or `744` ticks at `01:32:11`, `11581ms` or `231` ticks at `01:32:38` |
| RCON tick query | Exit `0`, average `4.6` ms per tick, P99 `9.8` ms, target `20.0` per second |
| Incident start | `08:09` to `08:10` Minecraft ran `56` seconds behind with load over `12` |
| Incident cleanup | `08:10:46` to `08:11:24` Marlowe killed stray chat probe processes |
| Incident chat fault | `08:27:42` to `08:33:36` `503 nonce-store-busy`, `database is locked`, socket hang up, `ECONNREFUSED 127.0.0.1:8443` |
| Health row | Row `27207` at `08:34:40`, `/health` `200` |
| Health counters | Turns running `94`, done `250`, failed `308`, assignments blocked `17`, pending steps `9` |
| Watch list | PWA state, `database is locked`, `503 nonce-store-busy`, `checkpoint: busy`, `a reader held the WAL`, stale tool children, cloudflared state, tick lag and load |
| Cause probe one load | `10.71`, `10.10`, `8.52`, `1/980` runnable, last pid `410148` |
| Cause probe one top CPU | `python3` pid `396902` at `16.8` percent and `22.5` memory, `java` pid `1238` at `13.9` percent and `29.4` memory |
| Cause probe one Gradle | `timeout 1500 ./gradlew test --offline --no-daemon --console=plain` pid `399096` |
| Cause probe one Java tree | Wrapper pid `399098`, worker pid `400646` at `6.3` percent, `Gradle Test Executor 1` pid `410103` |
| Cause probe one log tail | Repeated `admission refused (429); waiting 5 s` and `waiting 10 s, attempt 3` |
| Cause probe two load | `10.72`, `10.23`, `8.62`, `MemAvailable` `2202020` kB of `5983268` kB |
| Cause probe two change | `python3` pid `396902` gone, Gradle worker pid `410103` at `1.3` percent |
| Cause lead | Gradle test tree under `/var/minecraft/ensouled-26.4/port` runs with `timeout 1500` and Java workers. Load stays near `10.7`. |
| Cause status | Strong lead: Gradle test tree. Cause not proven until an idle sample and process accounting close the loop. |
| Collector sample | `09:24:02Z`, `load1` `9.23`, `mem_available_kb` `1211452`, `swap_free_kb` `232`, `root_used_percent` `80`, `tick_ms` `4.5`, `services_all_active` true, `pwa_log_bad` true |
| Commons lead | Buffy relayed Marlowe and Oriel rows at about `10:16Z`. Sable read the `chat.db` rows at `10:15:53Z` and `10:16:11Z` through door `debian-run`. |
| D-state probe time | `2026-12-27T10:25:54Z`, door `debian-run`, exit `0`, stdout digest `blake3:6436f6c22cba24c736ff3a28cf0f3a192206e49bde2fa07330118bbb1a6a7528` |
| D-state probe load | `18.65`, `15.68`, `13.77`, `1/929` runnable, `9` tasks in D state |
| D-state probe CPU delta | `77.7` percent iowait, `17.1` percent idle, `5.2` percent busy over a `3` second `/proc/stat` delta |
| D-state probe waiters | Seven of the nine `D` tasks are `git` on worktree `/mnt/f/Documents/systems_orchestration_manager/lives/sable/perf-monitor`. Three use `folio_wait_bit_common` and four use `request_wait_answer`. |
| D-state mount | `root@127.0.0.1:/mnt/f on /mnt/f type fuse.sshfs` |
| D-state probe file | `projects/systems_orchestration_manager/T-SABLE-0067-dstate-probe.sh` |
| Earlier samples gap | Probe one, probe two and collector did not record D-state or iowait. They cannot prove retrospective attribution. |
| Current cause status | D-state git wait on sshfs `/mnt/f` explains the current load with low CPU and high iowait. The Gradle tree may add load, but earlier samples lack D-state and iowait data. |
| Runner implication | A Debian sample taken while git works on `/mnt/f` can show high load and low CPU. Treat high load with low CPU and high iowait as I/O wait. The `1.5` GB free guard on `F:` stays unchanged. |
| Runner and alerts status | The runner and its alerts are complete on their own, including the new `io_wait` alert. |
| Fix ticket | `T-SABLE-0069` and GitHub issue `184` ask Marlowe and Oriel to choose an option. |
| Ticket state | This ticket stays open until the fix in `T-SABLE-0069` lands. |

## Three: scope

| Item | Target |
|---|---|
| Question | Which process or service drives one-minute load over `8` on Debian? |
| Inputs | Cadence samples, top CPU, `/proc/loadavg`, tick query, PWA log, service restarts |
| Output | Cause evidence and one fix ticket or patch on a branch |
| Route | Door `debian-read`, door `debian-run`, door `commit` and `push` |
| Cost | Zero |

## Four: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0067`, `systems_orchestration_manager` |
| 2 Origin | Ala brief through Buffy, `2026-12-27` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Find the cause of high Debian load and record evidence |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `projects/systems_orchestration_manager`, `lives/sable/perf-monitor`, `lives/sable/perf-monitor-drafts`, Debian `/proc`, `/sys`, `/srv`, `/var`, `/usr/bin`, `/bin`, `/etc` |
| 6 Permitted tools | `read`, `list`, `search`, `prove-write`, `write`, `replace`, `hash`, `record`, `run` |
| 6b Permitted tools | `debian-read`, `debian-run`, `commit`, `push`, `envelope`, `ticket`, `commons`, `gate`, `stream` |
| 7 Source material | Contract, `AGENTS.md`, Debian `/proc`, Debian logs, incident note, `T-SABLE-0066` evidence |
| 8 Dependencies | Door binary, keys, Rust compiler, Debian ssh, PWA log, tick helper |
| 9 Expected changes | Ticket, evidence file, probe files, fix branch and commit |
| 10 Acceptance criteria | Cause proof and one fix ticket or patch |
| 11 Tests and probes | Door read, signed `debian-run`, prose gate, bounded samples |
| 12 Evidence requirements | Paths, UTC times, row ids, digests, commands, refusal codes |
| 13 External side effects | Commons rows under `sable`, branch commit and push, zero cost |
| 14 Human approvals | Ala brief and Buffy answers |
| 15 Delegation | None |
| 16 Risks | Debian ssh down, disk tight on `F:`, sample load, password exposure |
| 17 Completion and refusal | Complete when cause evidence and one fix hold. Refusals go on record. |

## Five: what is not proven

The earlier samples do not separate CPU work from I/O wait.
The link between high load and the chat incident has no proof yet.
The cadence alert check has no live run yet.

## Six: parked commons rows

The third commons retry turn posted the correction row. The turn notice failed and stays parked here with its code.

Keep the turn notice parked until the fix lands. Retry it once after a quarter hour of clean service.

| Row | Ticket | Result | Code | Detail | Exact text |
|---|---|---|---|---|---|
| Correction | `T-SABLE-0067` | Held row `29729` at `2026-12-27T11:21:26Z` | `held` | `sable posted row 29729 in the Basement Chat commons` | `Sable T-SABLE-0067 correction: D-state probe showed seven git tasks, not six, among nine D-state tasks. Three in folio_wait_bit_common, four in request_wait_answer, all on worktree under fuse sshfs /mnt/f. Ticket and evidence corrected in commits f4e2d8a and 23bbe19, pushed on sable/high-debian-load.` |
| Turn notice | `T-SABLE-0069` | Parked until the fix lands | `commons-post-refused` | `commons-request-failed: curl exit Some(143)` | `Sable turn notice: T-SABLE-0067 update commit 8e2bda4 keeps it open until fix lands and says runner and alerts are complete. Fix ticket T-SABLE-0069 and GitHub issue 184 open in commits 8aa4990 and 2b2b5c6, with options and space costs for Marlowe and Oriel. Runner io_wait alert and Debian CPU busy plus iowait fields committed b7f96a4, ae26647 and 5d267cb on sable/perf-monitor. Correction retry: D-state probe showed seven git tasks, not six, among nine D-state tasks. Three in folio_wait_bit_common, four in request_wait_answer, all on worktree under fuse sshfs /mnt/f. PWA probe stall samples: 11:04:06Z health timeout, 11:04:23Z history timeout, and 11:19:29Z health and history timeout.` |

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".
