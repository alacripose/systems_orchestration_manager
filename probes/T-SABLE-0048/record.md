# T-SABLE-0048 record: Blood twin closure

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0048` |
| Project | `systems_orchestration_manager` |
| Branch | `sable/digest-chain-followup` |
| Date | 2026-12-24 |
| Commit author | `Sable <sable@family>` |
| Contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Record path | `lives/sable/digest-chain-followup/probes/T-SABLE-0048/record.md` |

## One: accepted refusal-line difference

Buffy accepted the refusal-line difference as a known difference. Sable does not treat it as a failure of the twin.

| Difference item | Value |
|---|---|
| Status | accepted known difference |
| Rust line | `<path> REFUSED file-unreadable: The system cannot find the file specified. (os error 2)` |
| Blood line | `<path> REFUSED file-unreadable` |
| Exit code | `1` on both tools |
| Reason | Blood `std.sys.IoError` carries the kind and the path, and not the OS error code. |
| Upstream issues | `https://github.com/anomalyco/blood/issues/3460`, `https://github.com/anomalyco/blood/issues/2790`, `https://github.com/anomalyco/blood/issues/2652`, `https://github.com/anomalyco/blood/issues/1866` |
| Decision | The twin stays a speed and equivalence test, never a security claim. |

## Two: staging removal and space

Sable removed the staging copies through the door with signed claims. The free space after removal stays above the stop threshold.

| Removal item | Value |
|---|---|
| Free bytes before removal | `1449701376` |
| Free bytes after all removals | `1592242176` |
| Free bytes gained | `142540800` |
| Free bytes after blood test | `1567297536` |
| Stop threshold | about `629145600` |
| `build-copy-test-2.txt` | bytes `18`, digest `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| `build/blood.exe` | bytes `50477568`, digest `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| `std-store` tree | `8` files in `3` directories, bytes `76255827` |
| `std-store` listing digest | `blake3:f9423b41f334625a1ff1d06d6ed6a83dee647327946cfde7bbe6b411d961d941` |
| Removal results | `remove-copy-test-result.json` `blake3:d39eb75366702c7602727600d9e88a938d15af198b1057e9a7d031ba64d9117a`. `remove-blood-exe-result.json` `blake3:cca630484fca06e78dabc42f4e2edce0a33e9bd328fd44337b8177767e871fde`. `remove-std-store-result.json` `blake3:7b77c7d53f889121c7825552938cb1e9ee2949f3587cd0f907a9608e46fea922` |

## Three: blood test run

Sable ran `blood test` once on the twin through the door. The runner exited with success on all three tests. The door refused two earlier command forms over the shared database scope.

| Test item | Value |
|---|---|
| Command | `blood --db F:/agent_god_build/targets/office/build/blood-db test F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest` |
| Door ticket | `T-SABLE-0048 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@agent_god_build` |
| Exit code | `0` |
| Stdout | `ok listed=0 picked=3 executed=3 passed=3 failed=0 skipped=0 refused=0` |
| Answer file | `blood-test-answer-3.json`, bytes `1031`, digest `blake3:cffb32aacfb4236959f2b06306afcc3bc440ec537827eb728b961a73eb44be6e` |
| Scope refusals | `blood-test-answer.json` `blake3:ecb0a65f9a930b246150b10dbcc34936ae8dd11b793e14bc649ae8f41ed77452`. `blood-test-answer-2.json` `blake3:f700822341a61f55b37d1c6b49c975697ec98d4b6ffdfd7552d2975ed9b7b243` |

## Four: lifestream check-ins

Lifestream refused both check-ins with `lifestream-not-answering`. Sable keeps both refusal receipts and leaves the T48 post undelivered.

| Lifestream item | Value |
|---|---|
| Check-ins | Marlowe and Oriel refused |
| Address | `192.168.0.2:8842` |
| Marlowe receipt | `lifestream-checkin-marlowe.json`, bytes `211`, digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |
| Oriel receipt | `lifestream-checkin-oriel.json`, bytes `211`, digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |

## Five: evidence table

| Evidence file | Bytes | Digest |
|---|---|---|
| `probes/T-SABLE-0048/blood-build-evidence.json` | `1526` | `blake3:47cf0b3df259e28337f09f919f6011f9ac550e13b71f8e2d951adbf00022ba2a` |
| `probes/T-SABLE-0048/run-rust-three.json` | `1137` | `blake3:5b9ce6b402a88dfc14bd7946015af7a67451520b26923ba8e5fb53604bf5774c` |
| `probes/T-SABLE-0048/run-blood-three.json` | `1199` | `blake3:1cf9f6b9d672aa4bd478f86b2957d8a4f13c8e63e32f9ea43dd0ba7861dd4e42` |
| `probes/T-SABLE-0048/remove-copy-test-result.json` | `907` | `blake3:d39eb75366702c7602727600d9e88a938d15af198b1057e9a7d031ba64d9117a` |
| `probes/T-SABLE-0048/remove-blood-exe-result.json` | `899` | `blake3:cca630484fca06e78dabc42f4e2edce0a33e9bd328fd44337b8177767e871fde` |
| `probes/T-SABLE-0048/remove-std-store-result.json` | `2504` | `blake3:7b77c7d53f889121c7825552938cb1e9ee2949f3587cd0f907a9608e46fea922` |
| `probes/T-SABLE-0048/blood-test-answer-3.json` | `1031` | `blake3:cffb32aacfb4236959f2b06306afcc3bc440ec537827eb728b961a73eb44be6e` |
| `probes/T-SABLE-0048/lifestream-checkin-marlowe.json` | `211` | `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |
| `probes/T-SABLE-0048/lifestream-checkin-oriel.json` | `211` | `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |

