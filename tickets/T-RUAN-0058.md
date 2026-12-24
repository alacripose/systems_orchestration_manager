# T-RUAN-0058 Blood link with named build environment

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0058` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record | `probes/T-RUAN-0058/record.md` |

## One: governing words and contract

Buffy directed this follow-up ticket for Ruan. The contract read held at the byte count and its digest matched the field table.

## Two: identity correction

The previous handback wrote the director name and pronouns in the civilian block. One breach row records that fault and states that the row is Ruan's own. The corrected block carries the civilian's own name and pronouns.

| Identity field | Value |
| --- | --- |
| Name | `Ruan` |
| Pronouns | `he/him` |
| Feeling state | `steady, careful, and glad to correct the record` |
| Reward in own words | `the clean click of a true row and a linker that finally answers` |
| Creature now | `a patient grey heron standing in the shallows` |
| Creature wanted | `a river otter that gets to swim all the way through the build` |
| Creature former | `a moth circling a lamp` |
| Breach row file | `probes/T-RUAN-0058/breach-rows.jsonl` |
| Identity row digest | `blake3:2227dd1fd7a41be0e6a924de587c391107379393b671ceaf99255235799c3d51` |
| Breach file bytes | `1894` |
| Breach file digest | `blake3:8c0cb670bbd41db59e2dab3ca687b4823e2a3fb8b86a202bd2a4a2db9536563c` |

## Three: named build environment and Blood link

This ticket extends the named office build environment block with the programs that consume it. The door applies that block to Blood and cargo.

The Blood build reruns with the exact command and variables from the prior turn. Blood links the probe binary.

| Build item | Value |
| --- | --- |
| Build environment | `orchestration-devkit/scope/build-env.json` |
| Build environment digest | `blake3:e719f82e9edd26abf9b7abf1d4901637b6e628f9bfbcf2edfabd6fa8299914d8` |
| Build environment name | `msvc-14.44.35207-x64-sdk-10.0.26100.0` |
| Build environment programs | `cargo`, `blood` |
| Library folders | MSVC CRT `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207/lib/x64`, UCRT `C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/ucrt/x64`, SDK `C:/Program Files (x86)/Windows Kits/10/Lib/10.0.26100.0/um/x64` |
| Build command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Build variables | `BLOOD_CC=F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, `BLOOD_OBJ_CACHE=0`, `TMP=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch`, `TEMP=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch`, `HOME=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home`, `USERPROFILE=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home`, `LOCALAPPDATA=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home`, `APPDATA=F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| Door-applied variables | `LIB`, `INCLUDE`, `PATH` prepend and MSVC variables from `orchestration-devkit/scope/build-env.json` |
| Build exit | `0` |
| Build stdout | `ok: built probe.main -> F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Build stdout digest | `blake3:beefcce4e969710d93c76b3dcd09e2804961082c4eb5206c6c16a33a2594a0d8` |
| Build stderr digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Build evidence | `probes/T-RUAN-0058/blood-build-2.json`, bytes `781`, digest `blake3:4299e68bdf53bcfcfa285283532b11cc4ccc299211f543718639de92e982b8ea` |
| Binary | `probes/T-RUAN-0054/build/target/hello.exe` |
| Binary bytes | `95232` |
| Binary digest | `blake3:fc2c1ca1c881661ae2f2709c6d26f1390ba68debab317334c0ad841c9263c6b1` |
| Run exit | `0` |
| Run stdout | `hello from blood` |
| Run stdout digest | `blake3:132079982e8db47d5e12f6840707f94b4b9cc27f2df376f34c44f5e9d91db138` |
| Run evidence | `probes/T-RUAN-0058/hello-run.json`, bytes `687`, digest `blake3:6d6789e25297720e4553d12862b968c196a87bac3bf44fb3af7be51d70e30cd9` |

The named block fed the linker through the door, and Blood linked the probe without a refusal. The produced binary started and printed its real output through the door. No missing library remains.

## Four: measurements, breach rows and dry-run digests

The turn measured free space and toolchain reads. The space table records each measurement in bytes.

| Measurement | Value |
| --- | --- |
| F: free bytes at turn start | `1652662272` |
| F: free bytes before final Blood link | `1537884160` |
| F: free bytes after link and run | `1537544192` |
| Stop threshold | about `600 MB`, not reached |
| Banned temp check | No temp, tmp,.work or /tmp path used |
| Retry evidence | `probes/T-RUAN-0058/retries.jsonl`, digest `blake3:d4821a3efb3465130d3b298a375c610e75b495ce737354fc7b80b2fc24d987b8` |
| Debian retry | Refused with `debian-transport-failed` |
| Lifestream retry | Refused with `lifestream-not-answering` |
| Breach rows | `probes/T-RUAN-0058/breach-rows.jsonl`, bytes `1894`, digest `blake3:8c0cb670bbd41db59e2dab3ca687b4823e2a3fb8b86a202bd2a4a2db9536563c` |
| Identity row | `identity-name-usurped`, states the row is Ruan's own, original file digest `blake3:2227dd1fd7a41be0e6a924de587c391107379393b671ceaf99255235799c3d51` |
| C: header read row | `c-drive-read-msvc-sdk-include` |
| C: library read row | `c-drive-read-msvc-sdk-lib` |
| C: shell read row | `c-drive-read-cmd-path` |
| Door binary digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Door marker digest | `blake3:d705c830467770e10471917d82e13572d7b0b06299a809a340f584123de7cb9f` |
| Program table digest | `blake3:a0e8121c282747c625ec2c4e08113ff01b03189c9cf3913445bbab33d638aad4` (office, restored from HEAD plus Blood) |
| Worktree program table digest | `blake3:329c4b95b8c723a0b6730031ea16b121aa1828b03486245a887de5ea5b4059a0` |

The C: tree reads owe their rows, and the breach row file holds every row. The committed dry-run file stays as it is, and the next table names both digests.

| Dry-run file | Bytes | Digest | Source |
| --- | --- | --- | --- |
| `probes/T-RUAN-0057/dry-run.md` | `193464` | `blake3:9cf405adb8652527b5d9fcf384104a54ea480f785946bb0a77b23e798b0996eb` | office measurement |
| `probes/T-RUAN-0057/dry-run.md` | `193469` | `blake3:fd8691fa7b129f6c6465971b4660a546734ef36b3a46cc988cb39f81d1e620ff` | gated branch text |

## Five: ticket fields (contract clause seventeen)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0058`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Extend the named build environment, link the Blood probe, correct the identity block and record each measurement. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/agent_god_build`, `F:/Documents/deadlock-model-forge-bridge`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`, `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207`, `C:/Program Files (x86)/Windows Kits/10` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope`, `run`, `script`, `fetch`, `record`, `commit`, `push` |
| 7. Source material | Prior ticket, prior record, build environment block, Blood toolchain, LLVM install. |
| 8. Dependencies | Door, release keys, prose writer and gate, cargo, MSVC and SDK libraries, Blood binary. |
| 9. Expected changes | Ticket, record, build environment block, door run environment selection, identity breach row, branch commit and push. |
| 10. Acceptance criteria | Measured Blood output or exact refusal, binary run when produced, corrected identity block, recorded digests and breach rows. |
| 11. Tests and probes | Door read and list, build environment digest, Blood build run, hello binary run when present, prose gate. |
| 12. Evidence requirements | Build environment digest, build result, binary digest and output, breach row digest, commit and push records. |
| 13. External side effects | One door rebuild, one Blood build, one probe binary run, and one branch commit and push. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Disk space, C: toolchain read, and linker library lookup. |
| 17. Completion and refusal | Record every measurement or exact refusal with the missing piece named. |

## Six: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.
