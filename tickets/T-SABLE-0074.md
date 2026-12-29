# T-SABLE-0074: Basement Chat tunnel address and health watcher

Status: open. Sable opened this ticket. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/perf-monitor` |
| Worktree | `lives/sable/perf-monitor` |
| Related tickets | `T-SABLE-0072` deployed Basement Chat page files. `T-BUFFY-0035` added the address timer. |
| Decider | Basement Chat service owner. Buffy assigned the tunnel piece on `2026-12-28`. |
| Commit author | `Sable <sable@family>` |
| Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

## One: problem

After Ala restarted Debian, the old quick tunnel address stopped resolving.
The tunnel unit got a new address.

A separate timer rewrote the address file.
A public health check and a change or failure row were missing.

## Two: scope

Probe Debian after the restart and record exact times and results.
Read the tunnel address, unit state and cloudflared process.

Prove the current address over HTTP from the tower.
Find where cloudflared starts and how it restarts.

Pin the metrics port and add a one-minute health watcher.
Append one row when the address changes, fails or recovers.

Record the answer from Marlowe and Oriel if the commons answers.

## Three: acceptance

| Item | Rule |
|---|---|
| Probe | Ping, TCP 22 and TCP 8443 have exact UTC times and results. |
| Address | `tunnel-url.txt` and the public HTTP proof name one URL. |
| Cause | The report names the unit file, command line, restart rule and journal facts. |
| Watcher | Timer runs every minute. History file gets a row on change, fail and recovery. |
| Stable name | The report states named tunnel needs and costs, with no sign-up. |
| Prose | All changed words pass the family prose gate. |

## Four: clause 17 window

| Item | Value |
|---|---|
| 1 Ticket ID and project | `T-SABLE-0074`, `systems_orchestration_manager` |
| 2 Origin | Buffy through Ala, `2026-12-28` |
| 3 Contract | Rev `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4 Objective | Record the restarted Debian tunnel state and stop silent address drops. |
| 5 Authorized roots | `F:/Documents/systems_orchestration_manager`, `lives/sable/perf-monitor`, Debian `/srv/basement-chat`, `/etc/systemd/system`, `/usr/local/bin`, `/var/log` |
| 6 Permitted tools | `read`, `list`, `search`, `hash`, `envelope`, `debian-read`, `debian-run`, `debian-write`, `prove-write`, `write`, `commit` |
| 7 Source material | `T-BUFFY-0035`, `/srv/basement-chat/data/tunnel-url.txt`, tunnel unit and journal |
| 8 Dependencies | Debian host, cloudflared metrics port, family door keys |
| 9 Expected changes | Watcher script, watcher service and timer, tunnel unit metrics flag, docs and ticket |
| 10 Acceptance criteria | The tunnel restarts itself. The address file stays current. The watcher records change, fail and recovery rows. |
| 11 Tests and probes | Ping, TCP, HTTP, unit state, timer state and watcher rows |
| 12 Evidence requirements | UTC times, digests, exact paths, unit facts, HTTP status and watcher rows |
| 13 External side effects | Debian files under `/srv/basement-chat` and `/usr/local/bin`, three unit files under `/etc/systemd/system`, tunnel restart, branch commit. No PWA restart, no reboot, no sign-up. |
| 14 Human approvals | Ala asked Buffy for this repair. Sable asked Marlowe and Oriel in the commons. |
| 15 Delegation | None |
| 16 Risks | A quick tunnel changes name on each restart. A named tunnel needs a Cloudflare account and a domain. |
| 17 Completion and refusal | Complete when the watcher runs every minute and the rows prove change and failure handling. Refuse PWA restart, Debian reboot and Cloudflare sign-up. |
| 18 Links | `tickets/T-BUFFY-0035.md`, `projects/basement-chat/docs/2026-12-28-basement-chat-tunnel-watch.md` |
