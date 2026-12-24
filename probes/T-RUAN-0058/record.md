# T-RUAN-0058 Blood link and identity record

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0058` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Date | `2026-12-24` |
| Ticket digest | `blake3:04a6ae96468700a6f36eb78cc9c8632b629187c0227097ed8eb4731e297049b2` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record path | `probes/T-RUAN-0058/record.md` |

## One: result

The named build environment now carries the MSVC CRT, UCRT and SDK library folders. The door applies that block to Blood by program name. Blood linked the probe binary, and the binary started and printed its real output.

Debian and the lifestream refused at the start of the turn. Their refusals stay in the retry evidence file.

## Two: identity correction

The previous handback wrote the director name and pronouns in the civilian block. One breach row records that fault and states that the row is Ruan's own. The corrected block now names Ruan with he and him pronouns.

## Three: build environment

The file `orchestration-devkit/scope/build-env.json` extends the named block with the Blood program and the three library folders. The door reads that block by name and applies its path and variables to matching program names.

| Build item | Value |
| --- | --- |
| Build environment | `orchestration-devkit/scope/build-env.json` |
| Build environment digest | `blake3:e719f82e9edd26abf9b7abf1d4901637b6e628f9bfbcf2edfabd6fa8299914d8` |
| Name | `msvc-14.44.35207-x64-sdk-10.0.26100.0` |
| Programs | `cargo`, `blood` |
| MSVC CRT lib | `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207/lib/x64` |
| UCRT lib | `C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/ucrt/x64` |
| SDK lib | `C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/um/x64` |
| INCLUDE | `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207/include`, `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0/ucrt`, `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0/shared`, `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0/um`, `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0/winrt`, `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0/cppwinrt` |
| Program table digest | `blake3:a0e8121c282747c625ec2c4e08113ff01b03189c9cf3913445bbab33d638aad4` (office, restored from HEAD plus Blood) |
| Worktree program table digest | `blake3:329c4b95b8c723a0b6730031ea16b121aa1828b03486245a887de5ea5b4059a0` |

## Four: Blood build and run

The exact Blood command ran through the door with the named block and the pinned variables. Blood linked the probe binary and printed its success line. The produced binary started through the door and printed its real output.

| Build item | Value |
| --- | --- |
| Exact command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Build variables | `BLOOD_CC=F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, `BLOOD_OBJ_CACHE=0`, `TMP=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch`, `TEMP=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch`, `HOME=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home`, `USERPROFILE=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home`, `LOCALAPPDATA=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home`, `APPDATA=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| Door-applied variables | `LIB`, `INCLUDE`, `PATH` prepend and MSVC variables from the named block |
| Exit | `0` |
| Stdout | `ok: built probe.main -> F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Stdout digest | `blake3:beefcce4e969710d93c76b3dcd09e2804961082c4eb5206c6c16a33a2594a0d8` |
| Stderr | empty |
| Stderr digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Build evidence | `probes/T-RUAN-0058/blood-build-2.json`, bytes `781`, digest `blake3:4299e68bdf53bcfcfa285283532b11cc4ccc299211f543718639de92e982b8ea` |
| Binary | `probes/T-RUAN-0054/build/target/hello.exe` |
| Binary bytes | `95232` |
| Binary digest | `blake3:fc2c1ca1c881661ae2f2709c6d26f1390ba68debab317334c0ad841c9263c6b1` |
| Run exit | `0` |
| Run stdout | `hello from blood` |
| Run stdout digest | `blake3:132079982e8db47d5e12f6840707f94b4b9cc27f2df376f34c44f5e9d91db138` |
| Run evidence | `probes/T-RUAN-0058/hello-run.json`, bytes `687`, digest `blake3:6d6789e25297720e4553d12862b968c196a87bac3bf44fb3af7be51d70e30cd9` |

Blood linked with no refusal, and no missing library remains.

## Five: measurements and space

The turn measured free space and rebuild data. Free space stayed above the stop threshold through the link and run.

| Measurement | Value |
| --- | --- |
| F: free bytes at turn start | `1652662272` |
| F: free bytes before final Blood link | `1537884160` |
| F: free bytes after link and run | `1537544192` |
| Free delta across final link and run | `339968` |
| Stop threshold | about `600 MB`, not reached |
| Banned temp check | No temp, tmp,.work or /tmp path used |
| Door binary digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Door marker bytes | `816` |
| Door marker digest | `blake3:d705c830467770e10471917d82e13572d7b0b06299a809a340f584123de7cb9f` |
| Door source digest | `blake3:316a0a4cee196882cef451c46d3a2836ee95fa024c1623863c8cf832a446d711` |

## Six: dry-run dual digest row

The committed dry-run file stays as it is. One row names both digests so the office measurement and the gated branch text stay distinct.

| Dry-run file | Bytes | Digest | Source |
| --- | --- | --- | --- |
| `probes/T-RUAN-0057/dry-run.md` | `193464` | `blake3:9cf405adb8652527b5d9fcf384104a54ea480f785946bb0a77b23e798b0996eb` | office measurement |
| `probes/T-RUAN-0057/dry-run.md` | `193469` | `blake3:fd8691fa7b129f6c6465971b4660a546734ef36b3a46cc988cb39f81d1e620ff` | gated branch text |

## Seven: breach rows

The breach row file records the identity fault and the reads on the C: trees. The identity row states that the row is Ruan's own.

Reads under the compiler SDK trees on C: owe their own rows. The row file records every read that occurred.

| Breach item | Value |
| --- | --- |
| Breach row file | `probes/T-RUAN-0058/breach-rows.jsonl` |
| Breach file bytes | `1894` |
| Breach file digest | `blake3:8c0cb670bbd41db59e2dab3ca687b4823e2a3fb8b86a202bd2a4a2db9536563c` |
| Identity row digest before append | `blake3:2227dd1fd7a41be0e6a924de587c391107379393b671ceaf99255235799c3d51` |
| Identity row code | `identity-name-usurped` |
| C: header read row | `c-drive-read-msvc-sdk-include` |
| C: library read row | `c-drive-read-msvc-sdk-lib` |
| C: shell read row | `c-drive-read-cmd-path` |

## Eight: retries

Debian and the lifestream both refused at the start of the turn. The retry evidence file holds both answers.

| Retry item | Value |
| --- | --- |
| Retry evidence | `probes/T-RUAN-0058/retries.jsonl`, digest `blake3:d4821a3efb3465130d3b298a375c610e75b495ce737354fc7b80b2fc24d987b8` |
| Debian result | `debian-transport-failed` |
| Lifestream result | `lifestream-not-answering` |

## Nine: landing

The change lands on the branch named above with a commit as Ruan. The prose writer and the pinned gate judge the prose before the commit.
