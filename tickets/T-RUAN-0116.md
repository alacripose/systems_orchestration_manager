# T-RUAN-0116: grow the door read arm and read the desktop lock evidence

Buffy accepted the desktop lock trace at the recorded head. This ticket grows the door read arm for this project only. All acts ran through the door under this ticket.

## Branch and scope

| Item | Value |
| --- | --- |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Accepted head before this piece | `43ea9e343e05e995de1b79fa953b56d1f2519382` |
| Program table before digest | `blake3:ce615e1035b3feea6e161afc6499b32d9774692aaba7c991ccda2ae4bee19f25` |
| Program table after digest | `blake3:67f4184520e741b86cc3a0e665b66858e71ba80e687173dc9e7995a4fba72171` |
| Source before digest | `blake3:e8157868a9d5847ed46ecc7cf0c23b31d8834ca6d045c185f97ff45612d0a696` |
| Source after digest | `blake3:2d8d0c55de4792b07c45f50fb930cb16b8e680fdcaff0e62c2842b88e0e682af` |
| Rebuilt door digest | `blake3:70fc2b6c6829dbed96b73460f441e58db862771bfa1af5b97d0a93f34718d1f6` |

## Scope declarations

The program table declares three programs for `systems_orchestration_manager` only. Each runs only under a ticket with matching measured digest.

| Program | Path | Bytes | Digest | Proof |
| --- | --- | --- | --- | --- |
| `wevtutil.exe` | `C:/Windows/System32/wevtutil.exe` | `299008` | `blake3:0962a12b1b09930c4235be9fd9c59b8073e3e250a90117d1c859c5611660bf62` | `probes/T-RUAN-0116/evidence/programs-digests-t116.json` |
| `reg.exe` | `C:/Windows/System32/reg.exe` | `110592` | `blake3:0147fd7554ef9ce113fd6baa6e1fe7e4c1f3cafd09d0fccc1035baea1a1cf248` | `probes/T-RUAN-0116/evidence/programs-digests-t116.json` |
| `powercfg.exe` | `C:/Windows/System32/powercfg.exe` | `131072` | `blake3:ec4a7bd45e9b98834737bb78c98e4b3499b28f2f6b1473bf37771c27e2ee9261` | `probes/T-RUAN-0116/evidence/programs-digests-t116.json` |

The rebuild used the declared build program through the door. The build returned held true with exit zero.

| Build item | Value |
| --- | --- |
| Build program | `F:/Documents/systems_orchestration_manager/orchestration-devkit/build-family.cmd` |
| Build result | `held true`, exit `0`, state `completed` |
| Build log | `orchestration-devkit/target/build.log` |
| Build evidence | `probes/T-RUAN-0116/evidence/build-family-t116.json` |

## Write-verb refusals

A refused verb returns only `held` false and its own refusal name. No program output or body is present. Each listed verb fired through the rebuilt door.

| Refused verb | Refusal name | Response keys | Proof |
| --- | --- | --- | --- |
| `wevtutil cl` | `wevtutil-cl-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/wevtutil-cl.json` |
| `reg add` | `reg-add-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/reg-add.json` |
| `reg delete` | `reg-delete-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/reg-delete.json` |
| `reg import` | `reg-import-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/reg-import.json` |
| `powercfg /setactive` | `powercfg-setactive-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/powercfg-setactive.json` |
| `powercfg /change` | `powercfg-change-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/powercfg-change.json` |
| `powercfg /restoredefaultschemes` | `powercfg-restoredefaultschemes-refused` | `held`, `refusal` | `probes/T-RUAN-0116/evidence/refusals/powercfg-restoredefaultschemes.json` |

The guard also refuses every other non-read verb by its own generated name. Read verbs pass through the declared digest check.

## Lock evidence

Security log access returned `Access is denied` without elevation. An approved elevated door query read the log and returned no lock audit rows. A separate elevated query returned sign-in rows.

| Event | America/Denver | UTC | Strongest cause | Exact evidence |
| --- | --- | --- | --- | --- |
| Lock | `2026-12-25 23:31:03` | `2026-12-26T06:31:03.161Z` | Direct session lock | `Microsoft-Windows-Winlogon/Operational` events `811` and `812`, notification event `4`, subscribers `Sens` and `TermSrv`. `Microsoft-Windows-TerminalServices-LocalSessionManager/Operational` event `36` reports `DesktopLocked` at the same time. |
| Session return | `2026-12-26 07:18:03` | `2026-12-26T14:18:03.135Z` | Session return | `Microsoft-Windows-Winlogon/Operational` events `811` and `812`, notification event `5`, subscribers `Sens` and `TermSrv`. |

Proved: one lock occurred at the first time and one session return at the second time. Possible but not proved: a manual action or startup policy caused the lock. The measured values below do not support a timeout cause.

| Security read | Result | Evidence |
| --- | --- | --- |
| Ordinary door read | `run-failed`, exit `5`, `Access is denied.` | `probes/T-RUAN-0116/evidence/security-read-denied-t116.json` |
| Elevated `4800` query | zero rows, exit `0`, held true | `probes/T-RUAN-0116/evidence/security-elevated-4800-raw-t116.txt` |
| Elevated `4801` query | zero rows, exit `0`, held true | `probes/T-RUAN-0116/evidence/security-elevated-4801-raw-t116.txt` |
| Elevated `4624` query | rows returned, exit `0`, held true | `probes/T-RUAN-0116/evidence/security-elevated-4624-raw-t116.txt` |
| Elevated latest events | latest event `4798` at `2026-12-26T15:41:06.040Z` | `probes/T-RUAN-0116/evidence/security-elevated-latest-raw-t116.txt` |
| Log configuration | enabled true, max size `20971520` | `probes/T-RUAN-0116/evidence/security-log-config-raw-t116.txt` |

## Desktop, policy and power settings

| Setting | Value | Evidence |
| --- | --- | --- |
| `ScreenSaveActive` | `1` | `probes/T-RUAN-0116/evidence/reg-screensave-active-raw-t116.txt` |
| `ScreenSaveTimeOut` | absent | `probes/T-RUAN-0116/evidence/reg-desktop-all-raw-t116.txt` |
| `ScreenSaverIsSecure` | absent | `probes/T-RUAN-0116/evidence/reg-desktop-all-raw-t116.txt` |
| `InactivityTimeoutSecs` | absent | `probes/T-RUAN-0116/evidence/reg-policy-system-raw-t116.txt` |
| Active power scheme | `e9a42b02-d5df-448d-aa00-03f14749eb61` (`Ultimate Performance`) | `probes/T-RUAN-0116/evidence/test-powercfg-t116.json` |
| Display off after, mains | `0x00000000` (never) | `probes/T-RUAN-0116/evidence/powercfg-query-raw-t116.txt` |
| Display off after, battery | `0x000000b4` (`180` seconds, three minutes) | `probes/T-RUAN-0116/evidence/powercfg-query-raw-t116.txt` |
| Sleep after, mains | `0x00000000` (never) | `probes/T-RUAN-0116/evidence/powercfg-query-raw-t116.txt` |
| Sleep after, battery | `0x00000258` (`600` seconds, ten minutes) | `probes/T-RUAN-0116/evidence/powercfg-query-raw-t116.txt` |
| Missing value query error | `ERROR: The system was unable to find the specified registry key or value.` | `probes/T-RUAN-0116/evidence/reg-missing-timeout-t116.json`, `probes/T-RUAN-0116/evidence/reg-missing-secure-t116.json`, `probes/T-RUAN-0116/evidence/reg-missing-inactivity-t116.json` |

The full desktop dump and policy dump hold no such value. The active scheme has no mains display-off timeout and no mains sleep timeout.

## System events and Windows Update

| Event | America/Denver | UTC | Evidence |
| --- | --- | --- | --- |
| Logoff notification | `2026-12-25 23:29:27` | `2026-12-26T06:29:27.870Z` | Winlogon `811` and `812`, notification event `3` |
| Event log stop | `2026-12-25 23:29:54` | `2026-12-26T06:29:54.251Z` | System `6006` |
| Shutdown transition | `2026-12-25 23:29:59` | `2026-12-26T06:29:59.183Z` | System Kernel-Power `109` |
| Shutdown | `2026-12-25 23:30:25` | `2026-12-26T06:30:25.523Z` | System Kernel-General `13` |
| Operating system start | `2026-12-25 23:30:45` | `2026-12-26T06:30:45.802Z` | System Kernel-General `12` |
| Event log start | `2026-12-25 23:31:00` | `2026-12-26T06:31:00.127Z` | System `6005` |
| Logon notification | `2026-12-25 23:31:02` | `2026-12-26T06:31:02.732Z` | Winlogon `811` and `812`, notification event `2` |
| Lock notification | `2026-12-25 23:31:03` | `2026-12-26T06:31:03.161Z` | Winlogon `811` and `812`, notification event `4` |
| Session return | `2026-12-26 07:18:03` | `2026-12-26T14:18:03.135Z` | Winlogon `811` and `812`, notification event `5` |
| Sleep records | none | none | System query `EventID=42` returned zero rows |
| Wake records | none | none | System query `EventID=107` returned zero rows |
| Unexpected shutdown records | none in window | none in window | latest System `41` is `2026-12-24T20:04:38.128Z` |
| Power-Troubleshooter wake source | none | none | channel query exit `15007`, message in refusal table |

| Windows Update event | America/Denver | UTC | Result | Evidence |
| --- | --- | --- | --- | --- |
| `.NET Framework Security Update KB5137282` | `2026-12-25 23:31:21` | `2026-12-26T06:31:21.183Z` | Installation failure `0x80073712` | System WindowsUpdateClient `20` |
| `Defender definition KB2267602 Version 1.467.182.0` | `2026-12-25 23:41:11` to `23:41:18` | `2026-12-26T06:41:11.148Z` to `06:41:18.148Z` | Installation successful `19` | System WindowsUpdateClient `43`, `44`, `19` |
| `2026-12 Security Update KB5143579` | `2026-12-25 23:46:25` to `23:47:44` | `2026-12-26T06:46:25.777Z` to `06:47:44.801Z` | Installation failure `0x800F0831` | System WindowsUpdateClient `43`, `20` |

The System query holds those install results. The Windows Update operational query holds searches and downloads in the same period.

## Refusals and resolved limits

| Refusal | Where | Quote | Resolution |
| --- | --- | --- | --- |
| `drift-source-changed` | first cargo build | `the marker carries blake3:05251abbe8c73170755666543ad197465f256a5a5b1345239e8c19e7a3e545d9 and this door is blake3:f27800e8a82fbbc77b59c418cbfb04bfa66601c5369c7b1cfd2764560426a3c5` | re-emitted marker through door `drift --emit` with ticket and keys |
| `run-failed` | first direct cargo build | exit `101` with warning output | rebuilt with declared `build-family.cmd` |
| `run-timed-out` | System last `500` query | `run-timed-out` | used targeted ID queries |
| `run-timed-out` | Winlogon `200` query | `run-timed-out` | used Winlogon `80` query |
| `run-failed` | Security query without elevation | exit `5`, `Access is denied.` | approved elevated door query |
| `run-failed` | Power-Troubleshooter channel | exit `15007`, `The specified channel could not be found.` | System provider query returned zero rows |
| `run-failed` | broad System date filter | exit `15001` | used targeted ID queries |
| `run-failed` | missing registry value queries | exit `1`, `ERROR: The system was unable to find the specified registry key or value.` | full key dumps confirm absence |
| `script-failed` | prose gate first call | exit `2`, `unrecognized arguments` | reran with the `--root` option |
| `script-failed` | prose gate second call | exit `1`, `prose-refused`, eight findings | edited the ticket wording and numbers, then gate passed |
| `foreign-paths-staged` | first commit call | `the index holds staged paths this commit did not name` | named every lane file individually on the next call |
| `git-commit-failed` | second commit call | `prose-checker refused raw text with 1948 findings` | unstaged raw text and staged source, ticket, proofs, scripts and JSON evidence |

The refusal log holds every recorded row in the evidence folder.

## Limits and remaining checks

This piece proves the door declarations, the named verb refusals, and the measured log times. It does not prove why the user locked the session or whether the lock was manual. It does not prove audit policy state because the scope does not declare `auditpol.exe`.

| Remaining check | What it answers |
| --- | --- |
| Add `auditpol.exe` and query `Logon/Logoff` | whether the empty `4800` and `4801` rows match audit policy |
| Read the Security log without elevation | how the ordinary door read can report lock rows |

## Check-in, gate, commit and push

Ruan checked in with Marlowe and Oriel. Both calls succeeded over TLS. Ruan ran the pinned prose gate and committed the named branch.

| Check-in item | Value |
| --- | --- |
| Check-in time | `2026-12-26T22:47:36Z` |
| Marlowe result | `held true`, TLS, exit `0` |
| Oriel result | `held true`, TLS, exit `0` |
| Check-in evidence | `probes/T-RUAN-0116/evidence/checkin-marlowe-raw-t116.json`, `probes/T-RUAN-0116/evidence/checkin-oriel-raw-t116.json` |

| Gate item | Value |
| --- | --- |
| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate outcome | pass, zero findings |
| Gate receipt | `probes/T-RUAN-0116/evidence/gate-raw-t116.json` |
| Gate stage | `probes/T-RUAN-0116/gate-stage/T-RUAN-0116.md` |

| Commit and push item | Value |
| --- | --- |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Commit author | `Ruan <ruan@family>` |
| Merge | none |

## Questions

Should `auditpol.exe` join the door scope? This check would explain the empty lock audit rows. Should the Security log keep the ordinary refusal, or need a named elevated route?
