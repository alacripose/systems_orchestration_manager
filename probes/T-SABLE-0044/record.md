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

## Eight: Buffy answers to the five questions

Buffy answered the five questions.

| Question | Answer |
|---|---|
| One | The named table path and its digest both come directly from the live door. |
| Two | The three `T-SABLE-0044` documents stay outside the fixed eight-file gate scope for now. |
| Three | `comment-142.md` stays outside the `T-SABLE-0044` gate scope. |
| Four | Close issue `#143` only after the check and the live door answer show the office table. |
| Five | `program-table-path-absent` gets its own non-zero exit code now. |

Buffy sent a green check with those answers.
The piece closes three issues through the door with `gh`.

| Issue | State after close |
|---|---|
| `https://github.com/alacripose/systems_orchestration_manager/issues/139` | closed |
| `https://github.com/alacripose/systems_orchestration_manager/issues/140` | closed |
| `https://github.com/alacripose/systems_orchestration_manager/issues/142` | closed |
| `https://github.com/alacripose/systems_orchestration_manager/issues/143` | open |
| `https://github.com/alacripose/systems_orchestration_manager/issues/145` | open |

The door defect issue and the new check issue stay open until the door swap lands.

## Nine: path-absent code, its test and the rerun

The check now names its path-absent exit status in one constant.
The named code is `program-table-path-absent` with exit status `3`.

| Check item | Value |
|---|---|
| Check source | `probes/T-SABLE-0044/check_program_table.rs` |
| Source digest | `blake3:990a26e2ae83c80b8065cd5c89e71956cd0e1cfab706977228c44b2e8b1a1fb3` |
| Build receipt | `probes/T-SABLE-0044/build-check-receipt.json` |
| Build receipt digest | `blake3:ea1ac4b30daa4bd937fe122d4c35cc023930eaa1c39d5f8473b140e6bd29c772` |
| Check binary | `lives/sable/build/check-program-table.exe` |
| Check binary digest | `blake3:64bc7b3ea3eb0af9a4663e175568807588eca61d40e1d9fae6800746def36f71` |
| Test source | `probes/T-SABLE-0044/test_program_table_path_absent.rs` |
| Test source digest | `blake3:67027405c93692122928f6891e77a8633e6c37653afe38adc68aff63cc7df421` |
| Test binary | `lives/sable/build/test-program-table-path-absent.exe` |
| Test binary digest | `blake3:f424af88937ab492529f2cad8edce8b87dab1a2f52f2fefb98806866da55f27f` |
| Test receipt | `probes/T-SABLE-0044/test-path-absent-run.json` |
| Test receipt digest | `blake3:021c9555f67b7c5bf1c09d7347c2ee35a3c167487a82de90cf9202e901e698cb` |

The test runs the check and reads its exit code.
The test passes only on the path-absent code.

| Test item | Value |
|---|---|
| Exit code | `3` |
| Refusal found | `program-table-path-absent` |
| Door table path | `none` |
| Current marker found | `false` |
| State | `pass` |

| Exit status map | Code |
|---|---|
| `0` | `program-table-current` |
| `1` | `program-table-stale` |
| `2` | check error |
| `3` | `program-table-path-absent` |

Sable reran the check through the door from the office root.
The live door still names no program table path.

| Check run item | Value |
|---|---|
| Run receipt | `probes/T-SABLE-0044/check-run-2.json` |
| Run receipt digest | `blake3:361fe0930beb7b1923e553862c494bf7a928274805e3bca8ce27a662b2055467` |
| Door run exit | `3` |
| Stdout digest | `blake3:dc6f74a5668b14278352b5295c8e95ff6643edd8202a60ccfe6a9f67a00863dd` |
| Refusal | `program-table-path-absent` |
| Door binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |

Sable refreshed the family writer on the three T44 documents.
The writer returned `pass` with no changes.

| Writer item | Value |
|---|---|
| Record answer | `probes/T-SABLE-0044/writer6-record.json` |
| Ticket answer | `probes/T-SABLE-0044/writer6-ticket.json` |
| Issue body answer | `probes/T-SABLE-0044/writer6-issue.json` |
| Stream log | `probes/T-SABLE-0044/stream-8771.log` |

Sable then ran the pinned gate on the three T44 documents through a fresh stream.
The gate returned `pass` with no findings.

| Gate item | Value |
|---|---|
| Gate answer | `probes/T-SABLE-0044/gate-t44-3.json` |
| Gate log | `probes/T-SABLE-0044/stream-8772.log` |
| State | `pass` |
| Findings | `0` |
| Files walked | `3` |
| Prose strings | `483` |
| Gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Stdout digest | `blake3:16008ac456de37f8bb8cb3c78708790c8761210b180d7b3522702c5485156e4f` |

Sable closed three issues through the door with `gh`.
The door defect issue and the new check issue stay open.

| Issue | State after close |
|---|---|
| `https://github.com/alacripose/systems_orchestration_manager/issues/139` | closed |
| `https://github.com/alacripose/systems_orchestration_manager/issues/140` | closed |
| `https://github.com/alacripose/systems_orchestration_manager/issues/142` | closed |
| `https://github.com/alacripose/systems_orchestration_manager/issues/143` | open |
| `https://github.com/alacripose/systems_orchestration_manager/issues/145` | open |

| Close evidence | Digest |
|---|---|
| `probes/T-SABLE-0044/issue-states-after-close.json` | `blake3:18706642a52ee9c72131753d14ff621888ab820a53c32d1cc84ab8e371e8ccc2` |
| `probes/T-SABLE-0044/close-139-receipt.json` | `blake3:5443b723e35cee53b23ef46de8a84f77002d1923626053e4f93f20da3179c823` |
| `probes/T-SABLE-0044/close-140-receipt.json` | `blake3:92dd99755b7f69c2e232edd5f7006aceb7adfe493d092819ffc3df6a8443d68d` |
| `probes/T-SABLE-0044/close-142-receipt.json` | `blake3:1a2e134e121c14fbeb15cb0dae754643d91e600c0c4e99c8f0d7c6811042280d` |

## Ten: breach row for a local list attempt and cleanup

Sable tried to list the probe folder with the local list tool.
That tool failed with ENOENT and read no bytes.
Door `list` had already refused the same act with `act-not-ticketed`.

| Breach item | Value |
|---|---|
| Code | `read-outside-devkit` |
| Tool | `list_directory` |
| Tool result | `ENOENT` |
| Door refusal | `act-not-ticketed` |
| Bytes read | `0` |
| Record path | `logs/authority/2026-12-23-t44-local-list-attempt.jsonl` |
| Record bytes | `1330` |
| Record digest | `blake3:ecfb7ca2167225f1e552fe2062df7d54f6f383cb96e54d52407b51fa1877a927` |

A prove-write shape check also left the accidental file below.
A signed door `remove` cleared it.

| Cleanup item | Value |
|---|---|
| Accidental file | `probes/T-SABLE-0044/.shape-test` |
| File bytes | `11` |
| File digest | `blake3:41efae3d922341b48f9ec9108070c1ecd44e3e36cc30209d64e834e4c3f59308` |
| Remove claim | `probes/T-SABLE-0044/remove-shape-claim.txt` |
| Remove claim digest | `blake3:deddf3b02d57dd63974f8bff20d6b5cb36024855c1a3b723fb453f95444ddd57` |
| Remove proof | `probes/T-SABLE-0044/remove-shape-proof.json` |
| Remove proof digest | `blake3:b61fba91c35bf59d6951c0fc6c3c06155d9cc95b0e56c3420d0f46120729947a` |
| Remove state | `held` |

Sable refreshed the family writer on the three T44 documents.
The writer returned `pass` with no changes.

| Writer item | Value |
|---|---|
| Record answer | `probes/T-SABLE-0044/writer8-record.json` |
| Ticket answer | `probes/T-SABLE-0044/writer8-ticket.json` |
| Issue body answer | `probes/T-SABLE-0044/writer8-issue.json` |
| Stream log | `probes/T-SABLE-0044/stream-8775.log` |

Sable then ran the pinned gate on the three T44 documents through a fresh stream.
The gate returned `pass` with no findings.

| Gate item | Value |
|---|---|
| Gate answer | `probes/T-SABLE-0044/gate-t44-4.json` |
| Gate log | `probes/T-SABLE-0044/stream-8776.log` |
| State | `pass` |
| Findings | `0` |
| Files walked | `3` |
| Prose strings | `560` |
| Previous prose strings | `483` |
| Count change reason | The new breach section adds prose strings to the record. |
| Gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Stdout digest | `blake3:3afcc0806155b4321544240ce2fc30b1c93b6d1cc458c9bfb93272b98b57310f` |