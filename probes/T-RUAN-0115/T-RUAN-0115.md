# T-RUAN-0115: trace the desktop lock and amend the audit ticket

Buffy accepted the audit ticket at the recorded head. Ala reports that her Windows desktop locked itself last night. Ruan opened this ticket before any act and tried the door routes for read-only evidence.

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0115` |
| Source request | Buffy handback with Ala words about the desktop lock |
| Owner | Ruan |
| Root | `F:/Documents/systems_orchestration_manager` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Branch base head | `745d3058d3f7646f82a08eb3f52a9962b3bf88f6` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Language register digest | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Target machine | `DESKTOP-1PSLSA3` |
| Lock window | evening of `2026-12-25` to early hours of `2026-12-26`, America/Denver |
| Amendment target | `T-RUAN-0112` |
| Door refusal count | `14` door refusals plus `1` failed remote route, listed in the table below |

## Machine identity and read path

Ruan ran a door script on the Windows host through the WSL carrier. The kernel name reads `DESKTOP-1PSLSA3`. The Windows user folder list holds `ala`.

| Probe item | Value |
| --- | --- |
| Door script interpreter | `wsl.exe -d Debian -e python3` |
| Kernel name | `DESKTOP-1PSLSA3` |
| Windows user folder | `ala` under `/mnt/c/Users` |
| WSL interop entries | `register`, `status` only |
| Event log directory | `408` entries, readable names |
| Security log file | `PermissionError` on open |
| System log file | `PermissionError` on open |
| Windows Update log | `PermissionError` on open |
| Power-Troubleshooter log | `FileNotFoundError` on open |
| Registry hives | `PermissionError` on open for `NTUSER`, `SYSTEM`, `SOFTWARE`, `SECURITY`, `DEFAULT` |

## Lock and return records

The door could not read the Security log. No lock or session return time is available. Ruan records that gap as missing evidence.

| Requested record | Result | Evidence |
| --- | --- | --- |
| Event `4800` workstation lock | no time read | WSL open refused with `PermissionError`, door read refused `scope-out` |
| Event `4801` workstation return | no time read | WSL open refused with `PermissionError`, door read refused `scope-out` |

## Cause in front of a lock

The door could not read the registry, policy, or power scheme. Ruan found no screensaver, power timeout, inactivity limit, or lock process value. Every cause stays unproved.

| Cause item | Requested value | Result |
| --- | --- | --- |
| Screensaver active | `ScreenSaveActive` | not read, registry hive and reg tool refused |
| Screensaver wait | `ScreenSaveTimeOut` | not read, registry hive and reg tool refused |
| Screensaver password | `ScreenSaverIsSecure` | not read, registry hive and reg tool refused |
| Display-off timeout | active scheme AC and DC | not read, powercfg refused |
| Sleep timeout | active scheme AC and DC | not read, powercfg refused |
| Inactivity limit | `InactivityTimeoutSecs` | not read, registry hive and reg tool refused |
| Lock-screen timeout | logon UI and console lock values | not read, registry hive refused |
| Deliberate lock process | Security `4688`, scheduled tasks, `LockWorkStation` | not read, Security log and task list unavailable |

## Sleep wake restart and update records

The door could not read System log or Windows Update events. Ruan matched no lock to any sleep, wake, restart, or update event. Those records remain missing.

| Requested record | Result |
| --- | --- |
| Kernel-Power `42` sleep and `1` event | not read, System log refused |
| Kernel-Power `107` resume | not read, System log refused |
| Power-Troubleshooter `1` resume | not read, log absent or refused |
| Kernel-Power `41` unexpected shutdown | not read, System log refused |
| Windows Update install events and hotfix list | not read, update log refused |

## Today's sleep at about 14:00

The failed turn at about 14:00 today has no log record either. Ruan cannot compare it to the same timeout settings. The sleep cause stays unproved.

| Today item | Value |
| --- | --- |
| Local time note | America/Denver, about `14:00` on `2026-12-26` |
| Event records near that time | not read |
| Power settings for comparison | not read |
| Result | sleep or connection loss not proved |

## Door route attempts and refusals

Table rows list every refusal and failed route Ruan met. Each row carries the code and count. No refusal became a second local tool.

| Attempt | Count | Result | Evidence path |
| --- | --- | --- | --- |
| Door read contract with office ticket | `1` | refusal `ticket-does-not-name-the-project`, path under civilians | observed, reread with `@civilians` held true |
| Door `run --program powershell.exe` | `1` | refusal `python-shell-refused` | `probes/T-RUAN-0115/host-probe-t115.json` |
| Door `run --program wevtutil.exe` | `1` | refusal `run-script-program-refused` | `probes/T-RUAN-0115/run-wevtutil-probe-t115.json` |
| Door `run --program reg.exe` | `1` | refusal `run-script-program-refused` | `probes/T-RUAN-0115/run-reg-probe-t115.json` |
| Door `run --program powercfg.exe` | `1` | refusal `run-script-program-refused` | `probes/T-RUAN-0115/run-powercfg-probe-t115.json` |
| Door script probe run one | `1` | refusal `script-failed`, script import error | observed, script corrected |
| Door script probe run two | `1` | refusal `script-failed`, `PermissionError` on hive stat | observed, script corrected |
| Door `run --program gh` with `commits` field | `1` | refusal `run-failed`, GraphQL node limit | observed, rerun without field held true |
| Door read Security log path | `1` | refusal `scope-out` | `probes/T-RUAN-0115/evidence/door-read-refusal-Security-t115.json` |
| Door read NTUSER hive path | `1` | refusal `scope-out` | `probes/T-RUAN-0115/evidence/door-read-refusal-NTUSER-t115.json` |
| Door `debian-run` first call | `1` | refusal `debian-program-refused`, Git Bash path rewrite | observed, rerun with env guard |
| Door `debian-read` call | `1` | refusal `debian-transport-failed`, no route to host | `probes/T-RUAN-0115/evidence/debian-read-refusal-t115.json` |
| Door `debian-run` rerun | `1` failed route | `held true`, remote exit `255`, no route to host | `probes/T-RUAN-0115/debian-which-t115.json` |
| Gate call without proof file | `1` | refusal `envelope-absent`, proof file missing | observed, signed proof created |
| Gate trial one | `1` | refusal `script-failed`, `5` findings | observed, wording and opening corrected |

## What one check would answer

One authorized Windows-side check can answer the lock question. The check must read the named logs, registry values, power scheme, and policy from that host. Ruan did not run that check because the door refused every route to it.

| Needed check | What it answers |
| --- | --- |
| `Get-WinEvent` Security `4800` and `4801` | exact lock and return times |
| Registry `HKCU\Control Panel\Desktop` three values | screensaver active, wait, password |
| `powercfg /getactivescheme` and display-off and sleep queries | timeout settings on AC and DC |
| Policy `InactivityTimeoutSecs` and lock-screen timeout | inactivity lock cause |
| Security `4688` and scheduled tasks for `LockWorkStation` | deliberate lock process |
| System and Power-Troubleshooter events and Windows Update events | sleep, wake, restart, update match |
| Same sleep and lock events near today `14:00` | today's sleep cause |

No log value or setting value exists in evidence for these rows.

## Amendments to the audit ticket

Ruan amended the accepted audit ticket with one read-disagreement line. Ruan added two open pull request rows that were absent. Ruan merged nothing and changed no branch.

| Amendment item | Value |
| --- | --- |
| Ticket path | `tickets/T-RUAN-0112.md` |
| Before digest | `blake3:0dd60b9913a29b18776a68da195888d570985f87844e8b283a98be271acfed35` |
| Before bytes | `8338` |
| After digest | `blake3:3a61cf26e82251e09ddd68268afb86db5e19b254771a1b8a78f032ec4570e726` |
| After bytes | `8956` |
| Added read line | Two reads disagreed: Buffy said absent and this piece measured `69a5253a6161fb3c8a7354060e257bfee931b082` present. |
| Added PR count | `2` open rows |
| Merge | none |

| Branch | Pull request | State | Commits main never got | Merge |
| --- | --- | --- | --- | --- |
| `emb/gate-0002` | `25` | `OPEN` | `4` | none |
| `emb/read-0007` | `28` | `OPEN` | `27` | none |

| PR evidence | Value |
| --- | --- |
| PR check route | door `run --program gh -- pr view`, outputs held true |
| PR 25 evidence | `probes/T-RUAN-0115/evidence/pr-25-t115.json` |
| PR 28 evidence | `probes/T-RUAN-0115/evidence/pr-28-t115.json` |
| PR list evidence | `probes/T-RUAN-0115/evidence/pr-list-t115.json` |

## Check-in, gate, commit and push

Ruan checked in with Marlowe and Oriel. Both calls succeeded over TLS. Ruan ran the pinned prose gate and committed the named branch.

| Check-in item | Value |
| --- | --- |
| Last check-in time | `2026-12-26T21:47:47Z` |
| Marlowe result | `held true`, `TLS`, exit `0`, refusal count `0` |
| Oriel result | `held true`, `TLS`, exit `0`, refusal count `0` |
| Check-in log | `probes/T-RUAN-0115/evidence/checkin-time-t115.log` |

| Gate item | Value |
| --- | --- |
| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate receipt | `probes/T-RUAN-0115/evidence/gate-raw-t115.json` |
| Gate stage files | amended `T-RUAN-0112.md`, final `T-RUAN-0115.md`, opening `t115-opening-ticket.md` |

Table rows carry free space readings before and after the record work. Another process could move refs or free space between reads.

| Free space read | Value |
| --- | --- |
| Before piece | available `1865699328` bytes at `2026-12-26T21:34:15Z` |
| After report | time `2026-12-26T21:53:36Z`, available `1823408128` bytes |

| Commit and push item | Value |
| --- | --- |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Commit message | `T-RUAN-0115 trace desktop lock and amend audit ticket` |
| Commit author | `Ruan <ruan@family>` |
| Push route | door `push --branch ruan/t-ruan-0057-llvm-install --remote origin` |
| Merge | none |

## Limits

This ticket proves the door refusals and the audit ticket amendments. It does not prove any lock cause or any sleep setting. Another process can change host state after these reads.

## Questions

Should Ala run the named Windows-side check so this ticket can name the lock cause?
