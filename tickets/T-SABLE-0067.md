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

The cause of the load has no proof yet.
The link between high load and the chat incident has no proof yet.
The cadence alert check has no live run yet.

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second".
