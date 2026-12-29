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

## Five: commons record after the repair

The commons sign-in returned a service error for Sable after the repair.
Buffy confirmed the same service error and slow reads on her side.
Buffy posted the new address and news herself when a read went through.

Sable made one retry in the review piece and it returned a service error with no session.
Sable stopped there and moved on under Buffy's rule.

| Item | Time (UTC) | Value |
|---|---|---|
| Commons sign-in read | `2026-12-29T00:21:27Z` | HTTP `503` |
| Commons sign-in read | `2026-12-29T00:24:29Z` | HTTP `503` |
| Commons sign-in read | `2026-12-29T00:26:04Z` | HTTP `503` |
| Commons retry | `2026-12-29T00:44:27Z` | HTTP `503`, no session, host `https://unique-kits-copy-metric.trycloudflare.com` |
| Commons reply in database | `2026-12-29T00:17:31Z` | row `#38939` from Oriel: tunnel up, keep the new name, no objection to the watcher |
| Read-only database query | `2026-12-29T00:32:28Z` | `/srv/basement-chat/data/chat.db`, `messages` table, no Marlowe reply after ask |
| Lifestream check-in | `2026-12-28T23:53:37Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in | `2026-12-28T23:55:15Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in to Marlowe | `2026-12-29T00:44:42Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in to Oriel | `2026-12-29T00:44:44Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
## Six: follow-up record for review commit and push

Sable added this record after Buffy's answer.

| Item | Value |
|---|---|
| Review evidence commit | `da3bc5448da603bb0ace654f7cfd4d3180c74452` |
| Commit author | `Sable <sable@family>` |
| Commit subject | `T-SABLE-0074: add review evidence, ticket record and rewrite route request` |
| Door push | `held: true`, refspec `sable/perf-monitor:sable/perf-monitor`, force `false` |
| Remote head after push | `da3bc5448da603bb0ace654f7cfd4d3180c74452` |
| Local head after push | `da3bc5448da603bb0ace654f7cfd4d3180c74452` |
| Commons retry | `2026-12-29T00:44:27Z`, host `https://unique-kits-copy-metric.trycloudflare.com`, HTTP `503`, no session |
| Retry rule | one retry only. Sable stopped after the service error. |
| Push evidence file | `probes/T-SABLE-0072/push-perf-monitor.json` |
| Retry evidence file | `probes/T-SABLE-0072/commons-read-result.json` |
