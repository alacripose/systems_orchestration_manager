## Rebase onto origin/main

Buffy asked Ruan to put the branch on top of `origin/main`. All work ran in the lane worktree through the door.

The old branch head and the fetched upstream head sit in the table below.

Ruan ran `git rebase origin/main` first. It stopped at a commit on the main door source.

Ruan aborted that run and ran `git rebase -X ours origin/main`. That run replayed every old commit and stopped on no conflict.

In this rebase, `ours` is the upstream main side. A conflicting hunk kept main.

The door tree then still held old branch source. That source did not build against newer main door APIs.

Ruan took the door code files from `origin/main`. Ruan kept the branch README because its prose passes the gate. Ruan put this ticket's read arm back on top.

Ruan added the `auditpol.exe` read arm and the four declared program rows. Ruan then rebuilt. No other person's commit changed.

| Rebase item | Value |
| --- | --- |
| Old branch head | `c6e5656fd79befa076091781bc930e20dbbe7bc9` |
| `origin/main` head | `196c49305ac8949c1893bffc2c9b8197f794c36c` |
| Rebased head before this record commit | `715051a74ca9b486826563b5ca29460045208b51` |
| New pushed head | The branch head pushed for this record, read back in `probes/T-RUAN-0116/evidence/push-rebase-t116.json` |
| Commits replayed | `76` |
| Rebase method | plain rebase first, then `git rebase -X ours origin/main` |
| Old branch door files | Door code from `origin/main`, branch README, then read arm and auditpol rows added |

### Conflict list

The plain rebase stopped on the first row. The full list comes from a `git merge-tree` replay of the same old commits onto `origin/main`.

Each row names one commit and one conflicted file. Main won each conflict. The read arm for this ticket sits on top.

| Commit | File | Subject | Resolution |
| --- | --- | --- | --- |
| `6ce1715` | `orchestration-devkit/src/main.rs` | T-RUAN-0061 worktree add route | `main` won, then the read arm went on top |
| `1b35b83` | `orchestration-devkit/src/act.rs` | T-RUAN-0062 contour and root guard | `main` won, then the read arm went on top |
| `4a845a7` | `orchestration-devkit/src/act.rs` | Registry path resolves the office root at run time | `main` won, then the read arm went on top |
| `6ff12c0` | `orchestration-devkit/src/main.rs` | Door-held record commit | `main` won, then the read arm went on top |
| `6967c2a` | `orchestration-devkit/src/main.rs` | Add door issue-comment route with body digest store | `main` won, then the read arm went on top |
| `45a3668` | `orchestration-devkit/src/verbs.rs` | Add write-ahead comment claim and commit receipts | `main` won, then the read arm went on top |
| `0ea4d85` | `orchestration-devkit/src/main.rs` | Carry dispatch arm and evidence copies on W57 | `main` won, then the read arm went on top |
| `d897b8d` | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/verbs.rs` | Add recovery route and stale-backup guard | `main` won, then the read arm went on top |
| `1197ef5` | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/verbs.rs` | Add read-only doctor route for recover states | `main` won, then the read arm went on top |
| `a9f4445` | `orchestration-devkit/src/main.rs` | T-RUAN-0078 add swap route and record proof | `main` won, then the read arm went on top |
| `1dee721` | `orchestration-devkit/src/main.rs` | T-RUAN-0083 add one declared C sharp oracle route | `main` won, then the read arm went on top |
| `de1c55b` | `orchestration-devkit/src/main.rs` | T-RUAN-0093 make candidate answer help with a usage line | `main` won, then the read arm went on top |
| `7d23c6f` | `orchestration-devkit/src/main.rs` | T-RUAN-0109 commit Option B accepted-head source fix | `main` won, then the read arm went on top |
| `c6e5656` | `orchestration-devkit/src/act.rs` | T-RUAN-0116 grow read arm and trace desktop lock evidence | `main` won, then the read arm went on top |

### Build and selftest proof

| Build item | Value |
| --- | --- |
| Build program | `F:/Documents/systems_orchestration_manager/orchestration-devkit/build-family.cmd` |
| Build target | Shared target `F:/Documents/systems_orchestration_manager/orchestration-devkit/target` |
| Build manifest | Worktree `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/Cargo.toml` |
| Build result | `held true`, exit `0`, state `completed`, profile `release` |
| Build log | `orchestration-devkit/target/build.log` ends with `Finished release profile [optimized] target(s) in 25.79s` and `exit=0` |
| Build evidence | `probes/T-RUAN-0116/evidence/build-family-rebase6-t116.json` |
| Rebuilt door digest | `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f` |
| Marker after rebuild | digest `blake3:bd91103add0558c4b266476a7cd7d86cbbda747577b4f25b91dde951ad6a57ac`, accepted head `715051a74ca9b486826563b5ca29460045208b51`, source digest `blake3:727cd6bdb0481361907f16242eccf9855ef9e0f29e611b81ea1b7ad8b3d1a273`. Evidence `probes/T-RUAN-0116/evidence/drift-emit-after-build2-rebase-t116.json` |
| Selftest result | `held true`, exit `0`, `438/438 held`, `0` refused |
| Selftest raw log | `probes/T-RUAN-0116/evidence/selftest-rebase2-raw-t116.txt`, `59120` bytes, lane evidence only |

### Audit policy declaration and read proof

| Program | Path | Bytes | Digest | Proof |
| --- | --- | --- | --- | --- |
| `auditpol.exe` | `C:/Windows/System32/auditpol.exe` | `61440` | `blake3:f72e32ce0498ec61f53a89e2566d2f594cf218447f4f38311f4cbd9145110308` | `probes/T-RUAN-0116/evidence/auditpol-measure-t116.json` |

The program table now declares four programs for `systems_orchestration_manager`: `wevtutil.exe`, `reg.exe`, `powercfg.exe` and `auditpol.exe`.

The branch table has `14` rows. Each row carries its measured digest.

| Auditpol call | Result | Evidence |
| --- | --- | --- |
| Ordinary door `/get /category:Logon/Logoff` | `run-failed`, exit `1314`, `Error 0x00000522 occurred: A required privilege is not held by the client.` | `probes/T-RUAN-0116/evidence/auditpol-read3-rebase-t116.json` |
| Approved elevated door `/get /category:Logon/Logoff` | `held true`, exit `0`, `763` bytes, digest `blake3:dba893689b2bc14a58beb5403779778dcc24dcee131eef600b53e96e5b693f01` | `probes/T-RUAN-0116/evidence/auditpol-read-elevated-t116.json`, raw log `probes/T-RUAN-0116/evidence/auditpol-read-elevated-raw-t116.txt` lane evidence only |
| Door `/set /category:Logon/Logoff /success:enable` | refusal `auditpol-set-refused` | `probes/T-RUAN-0116/evidence/refusals/auditpol-set3-rebase-t116.json` |
| Door `/clear` | refusal `auditpol-clear-refused` | `probes/T-RUAN-0116/evidence/refusals/auditpol-clear2-rebase-t116.json` |

The elevated read returned `System audit policy` for `Logon/Logoff`. `Logon` reads `Success and Failure`, `Logoff` reads `Success`, and `Account Lockout` reads `Success`. `Special Logon` reads `Success`, and `Network Policy Server` reads `Success and Failure`.

The rows `Other Logon/Logoff Events`, `User / Device Claims`, `Group Membership`, `Access Rights`, `IPsec Main Mode`, `IPsec Quick Mode` and `IPsec Extended Mode` read `No Auditing`.

The approved elevation ran one door read command for auditpol. It added no door route and did not read the Security log.

### New refusals in this rebase

| Refusal | Where | Quote | Resolution |
| --- | --- | --- | --- |
| `script-failed` | first fetch via WSL git with a missing token argument | Python `IndexError` on argument index | reran with the token as the next argument and fetched `origin/main` |
| `drift-source-changed` | marker check before a rebase step | marker digest did not match the new measured source digest | re-emitted the marker through door `drift --emit` |
| `drift-accepted-head-lost` | early marker emit on a detached head | the old accepted head was not contained in the then branch head | waited for the rebased branch head and re-emitted the marker with an accepted head in that branch |
| `rebase-conflict` | plain `git rebase origin/main` | stopped at `6ce1715` in `orchestration-devkit/src/main.rs` | aborted and reran `git rebase -X ours origin/main` |
| `run-script-arg-outside-office` | first rebuild with `F:/agent_god_build/targets/office` | `ticket-does-not-name-the-project: F:\agent_god_build\targets\office is under agent_god_build` | used the shared office target under the declared project |
| `run-failed` | rebuild while old branch source remained | exit `101`, `VERBS` array length `76` did not match `79` names | took `origin/main` door files and reapplied the read arm |
| `run-failed` | next rebuild while old branch source remained | exit `101`, `13` compile errors | took `origin/main` door files and reapplied the read arm |
| `program-digest-mismatch` | rebuild after taking `origin/main` table | build-family row declared `c63b...` and measured `7050...` | updated the row to the measured runtime script digest `7050...` |
| `auditpol-c:/program files/git/get-refused` | first auditpol read through Git Bash | Git Bash rewrote `/get` into a Windows path | reran with `MSYS2_ARG_CONV_EXCL=*` |
| `auditpol-c:/program files/git/set-refused` | first auditpol `/set` refusal test | Git Bash rewrote `/set` into a Windows path | reran with `MSYS2_ARG_CONV_EXCL=*` |
| `run-script-arg-outside-office` | auditpol `/get` before the flag allowance | `scope-out: F:\get is outside the office root` | added `auditpol` to the slash-flag allowance and rebuilt |
| `run-failed` | ordinary auditpol `/get /category:Logon/Logoff` | exit `1314`, `Error 0x00000522 occurred: A required privilege is not held by the client.` | approved elevated door run proved the read |

The full refusal log sits in the evidence folder for this ticket.

### Check-in, gate, commit and push for the rebase

| Check-in item | Value |
| --- | --- |
| Check-in times | `2026-12-26T23:47:36Z`, `2026-12-26T23:55:00Z` and `2026-12-27T00:10:00Z` |
| Marlowe result | `held true`, TLS, exit `0` |
| Oriel result | `held true`, TLS, exit `0` |
| Check-in evidence | `probes/T-RUAN-0116/evidence/checkin-marlowe-rebase-t116.json`, `checkin-oriel-rebase-t116.json`, `checkin-marlowe2-rebase-t116.json`, `checkin-oriel2-rebase-t116.json` |
