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
| Program table digest | `blake3:c1cd30efdd2cb7c0a7eb42264fb5bd0fd4835e2ad1ee8e61eb46d1397aa08c14` (office, repaired to 30 rows and 9488 bytes) |
| Worktree program table digest | `blake3:c1cd30efdd2cb7c0a7eb42264fb5bd0fd4835e2ad1ee8e61eb46d1397aa08c14` |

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
| Breach file bytes | `3190` |
| Breach file digest | `blake3:f3d8d3aaf88631fb72e345e15e622da92ae47be1edc4b6cbcbcdb86c0e03668e` |
| Accidental zeroing row | `programs-table-zeroed-accidental` |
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
## Ten: program table repair

The accidental zeroing damaged the office program table. The saved T-DLMOUNT snapshot holds the pre-edit rows. The dirty table also held the `gh` row.

The repaired table adds `gh` and keeps `blood`. It refreshes the `build-family` digest to match the copy-mode fix. The whole text went through door prove-write and came back whole.

| Repair item | Value |
| --- | --- |
| Source snapshot | `lives/ruan/build/t46-office-programs.json.txt`, bytes `8898`, rows `28`, digest `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |
| Original dirty table before zero | bytes `9182`, rows `29` |
| Added `gh` row digest | `blake3:3b335189804fb4a5685d872746e7ff0995f080120ddb12f580d11882251748dd` |
| Retained `blood` row digest | `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| Repaired file | `orchestration-devkit/scope/programs.json` |
| Repaired bytes | `9488` |
| Repaired rows | `30` |
| Repaired digest | `blake3:c1cd30efdd2cb7c0a7eb42264fb5bd0fd4835e2ad1ee8e61eb46d1397aa08c14` |
| Readback check | Whole file read back and parsed. row by row check ran against `probes/T-RUAN-0058/office-programs-head.json` |

Every HEAD row appears in the repaired table. Seven HEAD rows keep their values. Two HEAD rows differ in one digest field.

| Changed HEAD row | HEAD digest | Repaired digest |
| --- | --- | --- |
| `deadlock-model-forge-bridge` | `blake3:ed45a2876da1bd7e972f1b281b4858398e00b1eb891ac4ff3d2bbe8dd7874eb5` | `blake3:2d6370939d7744a86dea7f52ec9118de79eac0409d97f27c2ae6953454f7132b` |
| `build-family` | `blake3:5d0443cc4c51e44a31904bbf459a6c883459b458f26848d4fc74f6302cbd73bc` | `blake3:7050e6ad457176b9fbf011ac06815778c8885a67b9ea9239bcedc25d780f897e` |

The remaining rows came from the saved snapshot plus the retained `blood` row. They include three `dotnet.exe` rows, `netstat.exe`, `stream-gate-runner.exe`, `MountingPatcher.exe`, the sbox rows and the comfyui rows. No original row is missing.

## Eleven: accidental zeroing breach row and prevention rule

The breach file holds five rows now. The new row is `programs-table-zeroed-accidental` in Ruan own name.

It states what the zeroing lost and how the repair rebuilt the table. It also names a second zeroing during repair.

| Breach item | Value |
| --- | --- |
| Breach file | `probes/T-RUAN-0058/breach-rows.jsonl`, bytes `3190`, digest `blake3:f3d8d3aaf88631fb72e345e15e622da92ae47be1edc4b6cbcbcdb86c0e03668e` |
| New row | `programs-table-zeroed-accidental`, name `Ruan` |
| Original loss | bytes `9182`, rows `29` |
| Repair result | bytes `9488`, rows `30`, digest `blake3:c1cd30efdd2cb7c0a7eb42264fb5bd0fd4835e2ad1ee8e61eb46d1397aa08c14` |

Read the whole file before any edit. Build the complete replacement text in memory. Check its byte count and row count before the write.

Write the whole text with one prove-write command. Never redirect prove-write stdin to `/dev/null` or a failed generator.

Read the whole file back after the write. Hash it and compare every row with the baseline.

## Twelve: checkout sparse rebuild, free space and removed old door copies

Door `life --open` rebuilt the life checkout sparse after signed removal of the old record and tree. The rebuilt life check held and records the live door digest.

| Space or removal item | Value |
| --- | --- |
| F: free bytes before sparse rebuild | `1532211200` |
| F: free bytes after sparse rebuild | `1145217024` |
| Free delta across rebuild | `-386994176` |
| Life sparse files after rebuild | `662` |
| Life index total | `4695` |
| Old door copy `.hold4` | removed with signed proof, before digest `blake3:1fddc1a6bc4713908a94f11e9a122d743f5085360f56de5c95b0e3a1be1ee5c0` |
| Old door copy `.hold13` | removed with signed proof, before digest `blake3:550aa2e51b955c145927f0128d495da9127f2756ffefe80db262eace809177f8` |
| Live door digest after all work | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

## Thirteen: Sable Blood recipe

Copy these steps for Sable.

| Step | Value |
| --- | --- |
| Build-env block name | `msvc-14.44.35207-x64-sdk-10.0.26100.0` in `orchestration-devkit/scope/build-env.json` |
| `BLOOD_CC` | `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| `BLOOD_OBJ_CACHE` | `0` |
| Scratch folders `TMP` and `TEMP` | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch` |
| Home folders `HOME`, `USERPROFILE`, `LOCALAPPDATA` and `APPDATA` | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| Command form | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| First successful stdout | `ok: built probe.main -> F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` with exit `0` |
| Binary and run | `95232` bytes digest `blake3:fc2c1ca1c881661ae2f2709c6d26f1390ba68debab317334c0ad841c9263c6b1`. run printed `hello from blood` |

## Fourteen: follow-up door patch ticket

The follow-up ticket lands the door source patch on the branch named above. The live door was not installed or replaced.

| Follow-up item | Value |
| --- | --- |
| Ticket | `T-RUAN-0059` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Files | `orchestration-devkit/src/act.rs`, `orchestration-devkit/build-family.cmd` |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
