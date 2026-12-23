# T-SABLE-0044 record: the table the live door reads

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0044` |
| GitHub issue | `https://github.com/alacripose/systems_orchestration_manager/issues/145` |
| Door defect issue | `https://github.com/alacripose/systems_orchestration_manager/issues/143` |
| Task issue | `https://github.com/alacripose/systems_orchestration_manager/issues/142` |
| Closure comment on issue 142 | `https://github.com/alacripose/systems_orchestration_manager/issues/142#issuecomment-8004471092` |
| Branch | `sable/digest-chain-followup` |
| Date | 2026-12-23, year 2026 |
| Commit author | `Sable <sable@family>` |

## One: ticket, issue and closure comment

Sable created this ticket before the issue.
Door `issue` created the GitHub issue in the table above with held `true`.
That issue links the door defect and states what the check proves.

Door-run `gh.exe` posted the closure comment on the task issue.
The door answer held `true` with exit `0`.
The comment links commits `8b9159c` and `d6ecce7`.

| Comment item | Value |
|---|---|
| URL | `https://github.com/alacripose/systems_orchestration_manager/issues/142#issuecomment-8004471092` |
| Body digest | `blake3:6f82dcaf3eb99b0f0630301da223b13974612f4e7ea47d89a7abbd7e05e3b444` |
| Receipt digest | `blake3:463e54bb995e909c760df2abf44d4d65294d6590cbe9b36a45528a8b131fa913` |

## Two: expected office table kept outside the check

Sable read the office table digest once through door `hash`.
Sable stored that read in the expected table file.
The file carries the read command, read output and byte count.

| Item | Value |
|---|---|
| Office table path | `orchestration-devkit/scope/programs.json` |
| Office table bytes | `8898` |
| Office table digest | `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |
| Expected file path | `probes/T-SABLE-0044/expected-table.txt` |
| Expected file digest | `blake3:7e3b3f61f5fc02d3675f2af606edfffcdc754833d8d972e539f3ba9fa4aee44a` |

## Three: check program and build

The check source sits in the source table below.
The binary path and digest sit in that table.
Sable built the check through door `run --program`.

Sable used the declared family `rustc.exe` and the small Rust profile flags.
The check loads `expected-table.txt` and prints that file path and digest.
The check asks the live door from the office root.

It uses `program-refresh --program stream-gate-runner.exe`.
It reads and hashes the program table path the door names.
On mismatch it prints `program-table-stale`, both paths and both digests.

It then exits non-zero.
On a match it prints `program-table-current`.
When the door names no table path, the check records the exact answer.

It records the absence of a table path.

| Build item | Value |
|---|---|
| Check source | `probes/T-SABLE-0044/check_program_table.rs` |
| Source digest | `blake3:f5c19912079b11d96a49098a993525ee0e65f3ccdaeff19b5fd314cbbc9f1442` |
| Check binary | `lives/sable/build/check-program-table.exe` |
| Binary digest | `blake3:52d681b4c812d0930b2334a3616a573374b8cc3eabcb5384481255f00ee0fd5e` |

## Four: real run now

Sable ran the check through door `run --program` from the office root.
The door run answer has held `false` and refusal `run-failed`.
The check exited `3` with the stdout digest in the run table below.

The live door names no program table path or table digest.
The check records `program-table-path-absent` and invents no path.
Sable also measured the live build-tree table through door `hash`.

Its path and digest sit in the live table below.
The live door binary digest sits in that table.
The door swap has not landed.

The check did not print `program-table-stale`.
The door named no table path to compare.

| Run item | Value |
|---|---|
| Expected table path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json` |
| Expected table digest | `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |
| Door table path answer | `none` |
| Door table digest | `none` |
| Door answer path | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| Door answer digest | `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773` |
| Door answer code | `program-digest-current` |
| Refusal | `program-table-path-absent` |
| Recording | `door-answer-names-no-program-table` |
| Check exit code | `3` |
| Stdout digest | `blake3:dc6f74a5668b14278352b5295c8e95ff6643edd8202a60ccfe6a9f67a00863dd` |
| Run receipt path | `probes/T-SABLE-0044/check-run.json` |
| Run receipt digest | `blake3:361fe0930beb7b1923e553862c494bf7a928274805e3bca8ce27a662b2055467` |

| Live item | Value |
|---|---|
| Build-tree table path | `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json` |
| Build-tree table digest | `blake3:48be2f14ff86fa4a89d251220d5c12d37158901458a17a7869e8bea121f3c1ae` |
| Door binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |

## Five: record row and AGENTS stream-output rule

Door `record` added the run row with held `true`.
The row carries the door path answer, both digests, exit code and ticket id.

| Record item | Value |
|---|---|
| Record path | `logs/authority/2026-12-23-t44-program-table-check.jsonl` |
| Record bytes | `2085` |
| Record digest | `blake3:8317cb445b641436c20d01a0a4f8a8088ee1d13bd6e2b12ff86d574696f25dc9` |
| Record code | `program-table-path-absent` |

Sable wrote the stream-output rule into office `AGENTS.md` through door `prove-write`.
The office digest moved from the before digest to the after digest.

| AGENTS item | Value |
|---|---|
| Before digest | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| After digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |

| Rule line | Text |
|---|---|
| Log location | A stream started for family work writes its log into a named folder inside the declared project. |
| Same-turn stop | The session stops the stream in the same turn. |
| No temp path | No stream log goes to `F:\Temp` or any temp, tmp or `.work` path. |
| Ticket note | `T-SABLE-0044` keeps the note in `tickets/T-SABLE-0044.md`. |

## Six: evidence files

| File | Digest |
|---|---|
| `tickets/T-SABLE-0044.md` | `blake3:bad6133523618fd8417d172fcb09b14a5b89944b7367af06dd3fd1134f7cb930` |
| `probes/T-SABLE-0044/issue-body.md` | `blake3:33f1245888e9700dac5256aeca3283516758c02ad3a671c87496b09ea773a6ae` |
| `probes/T-SABLE-0044/issue-claim.txt` | `blake3:d242aee9e418a4aaaf582400c059dfc2f24cb2dfac5e35810a2f93a5340db29e` |
| `probes/T-SABLE-0044/expected-table.txt` | `blake3:7e3b3f61f5fc02d3675f2af606edfffcdc754833d8d972e539f3ba9fa4aee44a` |
| `probes/T-SABLE-0044/check_program_table.rs` | `blake3:f5c19912079b11d96a49098a993525ee0e65f3ccdaeff19b5fd314cbbc9f1442` |
| `probes/T-SABLE-0044/check-run.json` | `blake3:361fe0930beb7b1923e553862c494bf7a928274805e3bca8ce27a662b2055467` |
| `lives/sable/build/check-program-table.exe` | `blake3:52d681b4c812d0930b2334a3616a573374b8cc3eabcb5384481255f00ee0fd5e` |
| `probes/T-SABLE-0044/comment-142.md` | `blake3:6f82dcaf3eb99b0f0630301da223b13974612f4e7ea47d89a7abbd7e05e3b444` |
| `probes/T-SABLE-0044/comment-142-receipt.json` | `blake3:463e54bb995e909c760df2abf44d4d65294d6590cbe9b36a45528a8b131fa913` |

## Seven: prose writer and pinned gate

Sable ran the family writer on the three documents.
The writer returned `pass` with no changes on each file.
Sable then ran the pinned gate through fresh streams.

Each stream logged in the probes folder and stopped in the same turn.
The gate answer files sit in the probes folder.

| Evidence | Path |
|---|---|
| Writer answers | `probes/T-SABLE-0044/writer3-1.json`, `probes/T-SABLE-0044/writer3-2.json`, `probes/T-SABLE-0044/writer3-3.json` |
| Gate answer | `probes/T-SABLE-0044/gate-t44.json` |
| Writer log | `probes/T-SABLE-0044/stream-8763.log` |
| Gate log | `probes/T-SABLE-0044/stream-8764.log` |
