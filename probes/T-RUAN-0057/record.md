# T-RUAN-0057 LLVM install and cleanup record

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0057` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Date | `2026-12-24` |
| Ticket digest | `blake3:cbf69384f634d14efc338e4673ad48b756a37b1819e64517bdde02c913e90ea5` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record path | `probes/T-RUAN-0057/record.md` |

## One: outcome

The door cleared four generated output trees and the downloaded LLVM archive. The toolchain root now holds clang, lld-link, the clang resource headers and the licence.

The VS and SDK check passed through the door at the compiler seat. It read outside the CSDK trees and owes one breach row.

The Blood build now reaches lld-link and stops at missing MSVC CRT import libraries. No output binary came out. The missing piece is the linker library search path.

Debian and the lifestream both refused on transport this turn.

## Two: cleanup rows

| Evidence file | Bytes | Digest |
| --- | --- | --- |
| `probes/T-RUAN-0057/dry-run.md` | `193464` | `blake3:9cf405adb8652527b5d9fcf384104a54ea480f785946bb0a77b23e798b0996eb` |

The dry-run list holds every path and size before the first removal. The table carries its byte count and digest.

| Item | Class | Method | Files | Logical or removed bytes | Free before | Free after | Free delta | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `orchestration-devkit/target/release/deps` | generated target output | door `remove-tree` | `387` | `323658385` | `1000271872` | `1159135232` | `158863360` | `proof-office-release-deps.json` |
| `build/tamsin-identity-door/release/deps` | generated target output | door `remove-tree` | `168` | `155187618` | `1158995968` | `1229418496` | `70422528` | `proof-office-tamsin-release-deps.json` |
| `F:/Documents/deadlock-model-forge-bridge/target/release/deps` | generated target output | door `remove-list` | `526` | `833170495` | `2163150848` | `2557272064` | `394121216` | `result-bridge-release-deps.json` |
| `F:/Documents/deadlock-model-forge-bridge/target/debug/deps` | generated target output | door `remove-list` | `579` | `1415762913` | `2557136896` | `3123503104` | `566366208` | `result-bridge-debug-deps.json` |
| `probes/T-RUAN-0057/llvm/clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` | duplicate archive | door `remove-list` | `1` | `942572476` | `904949760` | `2793816064` | `1888866304` | `proof-remove-archive.json` |

| Total or measurement | Value |
| --- | --- |
| Four build trees | `1660` files and `2727779411` logical bytes |
| Free bytes before cleanup | `1000267776` |
| Free bytes after four tree removals | `3123572736` |
| Free bytes after archive removal | `2793816064` |
| Bridge release result digest | `blake3:eea106d6655ae359123e4d46c17de0d75381ad0f970ca83437416bec6c94d86f` |
| Bridge debug result digest | `blake3:75b52cd74e6c1473000ea8f8d0619668f6396baf18e6a2b57915576637484e10` |

Every removal held true with one signed proof per item. The two office proofs are `proof-office-release-deps.json` and `proof-office-tamsin-release-deps.json`. The two bridge results are the evidence files named in the cleanup table.

Other machine activity moved free bytes between reads. The row deltas therefore do not sum to the overall change.

## Three: LLVM fetch and kept files

The fetch route downloads the archive through the door. The first fetch verified the archive digest and failed the unpack step on two member paths. The route then used the corrected resource path and fetched again.

The second fetch held true with the pinned digest. The archive carries no licence file. The licence route fetched the licence text from the tagged source tree.

The tool root holds the compiler binaries, the resource headers and the licence. The manifest holds the size and blake3 digest of every kept file.

| Fetch item | Value |
| --- | --- |
| LLVM version | `21.1.8` |
| Archive | `clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive URL | `https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.8/clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive SHA-256 | `749d22f565fcd5718dbed06512572d0e5353b502c03fe1f7f17ee8b8aca21a47` |
| Archive bytes | `942572476` |
| Archive route | `llvm-21.1.8-windows-x64` |
| Fetch result | `probes/T-RUAN-0057/fetch-result-2.json`, `pinned` true |
| Tool root | `F:/agent_god_build/tools/llvm-21.1.8` |
| Licence route | `llvm-21.1.8-license` |
| Licence source | `https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-21.1.8/llvm/LICENSE.TXT` |
| Licence SHA-256 | `8d85c1057d742e597985c7d4e6320b015a9139385cff4cbae06ffc0ebe89afee` |
| Licence bytes | `15141` |
| Kept manifest | `probes/T-RUAN-0057/kept-files.jsonl`, `46912` bytes, `blake3:1b8cf41faa8f17ae304994d21a8abb38bd4e35a248b4a9bd9f33f861d9cdbf6e` |
| Kept total | `317` files and `212468692` bytes |

| Kept path | Files | Bytes | Digest |
| --- | --- | --- | --- |
| `LICENSE.TXT` | `1` | `15141` | `blake3:25c0bdd35f37ec2cf58314520f2174099bd6f9e8331dadb4835d472b99962945` |
| `bin/clang.exe` | `1` | `100453888` | `blake3:8559e0dee86a171d102027b97192e7f620bc3de8eb4336c0c2eb2969bac19ae8` |
| `bin/lld-link.exe` | `1` | `68975616` | `blake3:792fab29602841b9b447cedd3ad915225637f3165bf7c5a50febc9f69ad6da2b` |
| `lib/clang/21/include` | `298` | `15547096` | per-file rows in the manifest |
| `lib/clang/21/lib/windows` | `14` | `27475658` | per-file rows in the manifest |
| `lib/clang/21/share` | `2` | `1293` | per-file rows in the manifest |

## Four: VS and SDK check

Door `run` started the compiler at the declared VS path. The compiler ran a syntax-only check with include tracing against a small source file. The check passed and the table lists the command and result.

| Check item | Value |
| --- | --- |
| Compiler program | `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207/bin/Hostx64/x64/cl.exe` |
| Arguments | `-nologo -Zs -showIncludes` with include paths for MSVC, ucrt, shared and um |
| Source | `probes/T-RUAN-0057/vs-sdk-check.c` |
| Exit | `0` |
| stdout digest | `blake3:3cf13694cd989407cac01433b5e8d5bc4057edb8c370aeff6cf2c11d0711b2b9` |
| stderr digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Result file | `probes/T-RUAN-0057/vs-sdk-check.json`, `25624` bytes, `blake3:87f59b57b75e66e6400a07e4d360845ad7f7fedfb6e5f429ba8376382812ffae` |
| Breach rows | `probes/T-RUAN-0057/breach-rows.jsonl`, `blake3:f80525f273b5c632365a3d565be6422756d495af37bc78f43d3d047e68b4fb0f` |

The check read toolchain files on C: outside the CSDK trees. The breach row file records that read. It also records an earlier shell redirect breach and its signed removal.

## Five: Blood build

| Build item | Value |
| --- | --- |
| Build command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Door program | `probes/T-RUAN-0054/build/blood/bin/blood.exe` |
| `BLOOD_CC` | `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| `BLOOD_OBJ_CACHE` | `0` |
| `TMP` and `TEMP` | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch` |
| `HOME`, `USERPROFILE`, `LOCALAPPDATA` and `APPDATA` | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| Door state | `failed`, exit `1`, refusal `run-failed` |
| stdout | empty, digest `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| stderr digest | `blake3:f591fb32eddd7191f556f5bb595fcad34b56e65bbe83645ee5d158971ff003eb` |
| Result file | `probes/T-RUAN-0057/blood-build-result.json`, `1425` bytes, `blake3:9554d18b616a5217166b7c4f11473cb7c8b5091f8f606d666d2dd05a0c340c8a` |

The build command and door program sit in the table. The build reached lld-link. lld-link could not open `legacy_stdio_definitions.lib`, `msvcrt.lib` and `vcruntime.lib`.

The missing piece is the MSVC CRT and SDK library search path for the linker. The build command set no `LIB` variable.

No output binary exists in the target directory. The binary did not run and printed nothing.

## Six: Debian and lifestream retries

| Surface | Call | Refusal | Detail |
| --- | --- | --- | --- |
| Debian read | `/etc/hostname` | `debian-transport-failed` | `exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host` |
| Lifestream | `ping` as `ruan` | `lifestream-not-answering` | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |

Both calls refused at the transport and neither call waited.

## Seven: evidence and landing

| Evidence item | Value |
| --- | --- |
| Routes register | `orchestration-devkit/routes.json`, `3146` bytes, `blake3:8c2cfbc91147d5f91eb33a210cb185b35a4ef1295684ce0e7ab5574dd85c9f6b` |
| Routes held | `llvm-21.1.8-windows-x64` and `llvm-21.1.8-license` |
| Cleanup rows | `probes/T-RUAN-0057/cleanup.jsonl`, `blake3:8d54cefebd0e0fd3bc99604c75315a15fcec097db5d907c8668a7651c864c366` |
| Breach rows | `probes/T-RUAN-0057/breach-rows.jsonl` |
| Kept file rows | `probes/T-RUAN-0057/kept-files.jsonl` |
| Dry-run list | `probes/T-RUAN-0057/dry-run.md` |
| Prose gate | `probes/T-RUAN-0057/gate-prose.json` |
| Ticket | `tickets/T-RUAN-0057.md` |
| Landing branch | `ruan/t-ruan-0057-llvm-install` |
| Commit author | `Ruan <ruan@family>` |

The pinned family gate passed on the staged ticket and record copies with zero findings. The live door and office marker stay untouched.
