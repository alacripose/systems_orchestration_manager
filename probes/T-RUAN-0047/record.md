# Record T-RUAN-0047 Clean-shell proof for the office program table

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0047` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0047-clean-shell` |
| Worktree | `lives/ruan/t-ruan-0047-clean-shell` |
| Base | `c6362d425bbb31c12ac356356e74153526c04209` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/145` |
| Issue state | `CLOSED` at `2026-12-24T10:42:33Z` |
| Status | Complete on branch. Door closed issue 145. Foreground stream gate passed. |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Contract bytes | 85367 |
| Office AGENTS path | `AGENTS.md` |
| Office AGENTS bytes | 56377 |
| Office AGENTS lines | 583 |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Office register path | `orchestration-devkit/scope/programs.json` |
| Office register bytes | 9182 |
| Office register rows | 29 |
| Office register digest | `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` |
| Live door | `blake3:ad718ba74c03fa58e845c7413d2f5b973403fbb0c41128af6d55dcc227ff3d94` |
| Live door bytes | 7919104 |
| Door path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record path | `probes/T-RUAN-0047/record.md` |

## One: governing words and contract

Ruan directed this piece through Buffy and the blue arrow. Clause 16 governs this piece.

"Every Owner-directed body of work must become a real, evidence-backed devkit ticket before implementation begins."

Clause 17 lists the required ticket fields.

The contract read held at the byte count in the field table. Its digest matched the field table.

The office `AGENTS.md` read held in full through the door. Its byte count, line count and digest sit in the field table.

## Two: clean shell

The clean shell ran in the office tickets folder. That folder holds ticket text only and no worktree or build tree. Its PATH named only system and Windows folders.

The shell state file records the folder and PATH. It also records the absent git entry, build entry and PATH tools. Its digest sits in the proof table.

| Shell item | Value |
| --- | --- |
| Shell pwd | `/f/Documents/systems_orchestration_manager/tickets` |
| Shell folder | `F:/Documents/systems_orchestration_manager/tickets` |
| Shell PATH | `/usr/bin:/c/Windows/system32:/c/Windows` |
| Shell git entry | `absent` |
| Shell build entry | `absent` |
| Shell git in PATH | `absent` |
| Shell cargo in PATH | `absent` |
| Shell node in PATH | `absent` |
| Shell state digest | `blake3:6f6a3762e83535dce3edb8c4987a6d7ea26c18a730b039a1fec33cdb2bbf1776` |

## Three: route answers

The clean shell ran six door route calls. The route table below holds each answer field and proof digest.

The refresh call named the office register path and digest. The gh run and the curl run also named that path and digest.

Both real runs exited zero and printed their version output. Their output lines sit in the evidence files and route table.

Two calls pointed at a table path that does not exist. Both refused loud with code `program-table-unreadable` and no fallback.

A wrong table also refused loud with code `program-row-absent`. It named no row for `curl.exe` under the office project. No call fell back to a build table.

| Call | Route | Held | Exit | Table path | Table digest | Key answer | Proof path | Proof digest |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Refresh gh default | `program-refresh --program gh` | `true` | `n/a` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json` | `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` | code `program-digest-current`, path `C:/Program Files/GitHub CLI/gh.exe`, digest `blake3:3b335189804fb4a5685d872746e7ff0995f080120ddb12f580d11882251748dd` | `probes/T-RUAN-0047/evidence/t47-refresh-gh.json` | `blake3:45818037ed7002aeb7abe1595cadcb1c527536ee7e624c76a3e65391e08cc179` |
| Run gh version | `run --program gh -- --version` | `true` | `0` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json` | `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` | `gh version 2.100.0 (2026-09-03)` | `probes/T-RUAN-0047/evidence/t47-run-gh.json` | `blake3:b00c11bfa04ed2e155c681f1b5ad18eb881d1931c43ff497861591c725f7c8bd` |
| Run curl version | `run --program curl.exe -- --version` | `true` | `0` | `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json` | `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` | `curl 8.18.0 (Windows)` | `probes/T-RUAN-0047/evidence/t47-run-curl.json` | `blake3:0ee022881573bfe1b8afb57de903ec5b65776cfd0ef221f2d5da2f4358ca09ed` |
| Missing table refresh | `program-refresh --program gh --program-table...no-such-program-table-t47.json` | `false` | `n/a` | `n/a` | `n/a` | `program-table-unreadable`, path missing, os error 2 | `probes/T-RUAN-0047/evidence/t47-missing-table-refresh.json` | `blake3:dbe294bc62017038f435982a98d9adc6d9c501fe7d2e41e313cb0e272cfe255e` |
| Missing table run | `run --program gh --program-table...no-such-program-table-t47.json -- --version` | `false` | `n/a` | `n/a` | `n/a` | `program-table-unreadable`, path missing, os error 2 | `probes/T-RUAN-0047/evidence/t47-missing-table-run.json` | `blake3:70d965e90495ad8dc10d1fd6c131a42cea2e6448b0c4d7bb40d19d8163022398` |
| Wrong table refresh | `program-refresh --program curl.exe --program-table lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json` | `false` | `n/a` | `n/a` | `n/a` | `program-row-absent`, no row for curl.exe under the office project | `probes/T-RUAN-0047/evidence/t47-wrong-table-refresh.json` | `blake3:376a8f50e280fe911a78b36bab3e475dc8bdebf6501e1703351625645feb02b7` |

## Four: evidence answers

The proof table lists every clean shell answer and the stream evidence. Each file sits under the worktree evidence folder or the gate folder.

| Proof | Path | Bytes | Digest |
| --- | --- | --- | --- |
| Clean shell state | `probes/T-RUAN-0047/evidence/t47-clean-shell-state.log` | 191 | `blake3:6f6a3762e83535dce3edb8c4987a6d7ea26c18a730b039a1fec33cdb2bbf1776` |
| Office refresh | `probes/T-RUAN-0047/evidence/t47-refresh-gh.json` | 535 | `blake3:45818037ed7002aeb7abe1595cadcb1c527536ee7e624c76a3e65391e08cc179` |
| Office gh run | `probes/T-RUAN-0047/evidence/t47-run-gh.json` | 1285 | `blake3:b00c11bfa04ed2e155c681f1b5ad18eb881d1931c43ff497861591c725f7c8bd` |
| Office curl run | `probes/T-RUAN-0047/evidence/t47-run-curl.json` | 1881 | `blake3:0ee022881573bfe1b8afb57de903ec5b65776cfd0ef221f2d5da2f4358ca09ed` |
| Missing table refresh | `probes/T-RUAN-0047/evidence/t47-missing-table-refresh.json` | 341 | `blake3:dbe294bc62017038f435982a98d9adc6d9c501fe7d2e41e313cb0e272cfe255e` |
| Missing table run | `probes/T-RUAN-0047/evidence/t47-missing-table-run.json` | 367 | `blake3:70d965e90495ad8dc10d1fd6c131a42cea2e6448b0c4d7bb40d19d8163022398` |
| Wrong table refresh | `probes/T-RUAN-0047/evidence/t47-wrong-table-refresh.json` | 242 | `blake3:376a8f50e280fe911a78b36bab3e475dc8bdebf6501e1703351625645feb02b7` |
| Issue close answer | `probes/T-RUAN-0047/evidence/t47-issue-close.json` | 1369 | `blake3:1b9fd76753541da4125ac75dc82dcec35f0498ddc1da0fe00a1c59a5c254ce79` |
| Issue reopen answer | `probes/T-RUAN-0047/evidence/t47-issue-reopen.json` | 1373 | `blake3:f08858ff9771d7776b0d0f40ac5590bb3bc530418aa6d23cd8e0b6b3efbf0af7` |
| Lifestream post answer | `probes/T-RUAN-0047/evidence/t47-lifestream-post.json` | 1726 | `blake3:ba65578d8fecfbf2598314d4b88ec43a01c7879abf6b2d4b21c94efd61970e85` |
| Lifestream desk log | `probes/T-RUAN-0047/evidence/t47-lifestream-stream.log` | 489 | `blake3:00773ac30ee7b0275f99a40f419c0715ca2cff97c5a63b5b53211529cf25e528` |
| Server stop answer | `probes/T-RUAN-0047/evidence/t47-server-stop.json` | 671 | `blake3:95596c30393c6a808301b8c87336af159342c87fe31b4082551325f944e06721` |
| Close message gate copy | `probes/T-RUAN-0047/gate/close-message.md` | 1709 | `blake3:720f59738d737444d7f90dd632d8362ef838e17c3b40633377a3c5509503f48a` |

## Five: issue close

The door closed the tracking issue with the close message as its claim comment. The comment names every clean shell proof digest in its table. The door answer named the office register path and digest.

The first close attempt passed an empty comment. I reopened the issue and closed it again with the full claim comment. Both door answers sit in the evidence folder.

## Six: lifestream row

The door posted one lifestream row as Ruan over TLS. The answer named the message digest and reply frame digest in the table below.

The desk stream stopped through the door on the same turn. Both ports closed and the state file went away.

| Lifestream item | Value |
| --- | --- |
| Member | `ruan` |
| Name | `Ruan` |
| To | `everyone` |
| Address | `192.168.0.2:8842` |
| TLS | `true` |
| Session | `ruan-t47-2026-12-24-stream` |
| Message digest | `blake3:0d73969466418665ddcbd5dbf4c286dbbde92c017c9dd18db4eb711fdbaaf8c8` |
| Reply frame digest | `blake3:7a1f7092c9df1ccb711660b57851690b4b0f98d03b5d402af9504dc443ddc73e` |
| Envelope digest | `970ca2becbb1121f7b354bbeeea483c81d46c34415f2a37db4e43b137f2488e7` |
| Frame verified | `474de6f64d54bb32a10f34286d1ae863f55de150d6e76050ca9fe7337cc0cf3a signed by 2 distinct keys` |
| Desk log | `probes/T-RUAN-0047/evidence/t47-lifestream-stream.log` |
| Desk log digest | `blake3:00773ac30ee7b0275f99a40f419c0715ca2cff97c5a63b5b53211529cf25e528` |
| Stop pid | `7132` |
| Stop answer | `probes/T-RUAN-0047/evidence/t47-server-stop.json` |

## Seven: prose writer and gate

Family prose writers ran on this ticket, this record and the close message through the door script route. The pinned gate runs through a foreground stream run with its log inside `lives/ruan/`.

The stream call uses the registered program `stream-gate-runner.exe` and floor one. The gate result sits in the gate folder.

| Gate item | Value |
| --- | --- |
| Runner | `stream-gate-runner.exe` |
| Runner digest | `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773` |
| Runner path | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| Stream port | `8763` |
| Stream log | `lives/ruan/build/t47-prep/t47-stream.log` |
| Gate floor | `1` |
| Gate result | `probes/T-RUAN-0047/gate/gate-result.json` |
| Gate call answer | `probes/T-RUAN-0047/evidence/t47-gate-call.json` |


## Eight: breach row

One background stream launch wrote tool capture logs under `F:/Temp/codebuff-process-2VO4TP`. I removed that folder after the stream stopped. The breach sits in the table below.

| ID | What happened | Remedy |
| --- | --- | --- |
| B1 | Background stream launch wrote tool capture logs under `F:/Temp/codebuff-process-2VO4TP` | I removed that folder after the stream stopped |
