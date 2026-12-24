# T-RUAN-0055 LLVM install record

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0055` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0055-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0055-llvm-install` |
| Date | `2026-12-24` |
| Ticket digest | `blake3:cf6aa75d373b90b3ec06abf67406f16b706c76f944d7f7ff7288d09f6d5e71ad` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record path | `probes/T-RUAN-0055/record.md` |

## One: outcome

LLVM portable install stays blocked by F: free space. Blood build rerun refuses at missing clang. Debian and lifestream stay blocked.

No `hello.exe` came out. The refusal is the answer for this piece.

## Two: measured answers

| Item | Measured value |
| --- | --- |
| LLVM pin | Blood CI pins LLVM `21.1.8`. |
| Archive | `clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive URL | `https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.8/clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive bytes | `942572476` |
| Archive SHA-256 | `749d22f565fcd5718dbed06512572d0e5353b502c03fe1f7f17ee8b8aca21a47` |
| Newer release | LLVM `23.1.8` lists no Windows x64 archive. |
| F free before removal | `467972096` bytes |
| Blood zip removal | Held true. One file removed. |
| Blood zip bytes | `119121645` |
| Blood zip digest | `blake3:c5367364996ce27770d94aad423380ebeffb76ecb1d8d41f99b8f985a06f0d73` |
| F free after removal | `706551808` bytes |
| Archive shortfall | `236020668` bytes |
| Download | None. Archive exceeds free space. |
| Portable folder planned | `F:/agent_god_build/tools/llvm-21.1.8` |
| Blood target planned | `F:/agent_god_build/targets/office/blood` |
| Clang version | None. `where.exe` exit `1`. |
| lld-link version | None. `where.exe` exit `1`. |
| VS C++ workload | Declared in `build-env.json` at `.../2022/Community/VC/Tools/MSVC/14.44.35207/`. No disk check ran. |
| Windows SDK | Declared version `10.0.26100.0`. No disk check ran. |
| Build exit | Exit `1`, refusal `run-failed`. |
| Build duration | `315` ms. |
| stdout digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| stderr digest | `blake3:a81c57a925f91b3518383681fb1aa116a1ce9a6c6a75abbb6e512e063d90caf2` |
| Output binary | Absent. No `hello.exe`. |
| Output hash check | Door `hash` refused `hash-unreadable`. |
| Blood binary retained | Bytes `50477568`, digest `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0`. |
| Blood directory listing | Digest `blake3:87b4fd201f519450866aee4919878a90afd3c41b9df48d633cc1c08b8c7469bd`. |
| Target listing | `blood-db`, `home` and `linker-scratch`, digest `blake3:770416e370f32b42cfaf96eac25cc3ccce66a89203e881e7b1a600c5159cc2ea`. |

## Three: cache variable confirmation

Blood compiler source names `BLOOD_OBJ_CACHE` in `compiler/emit/cc/objcache.blood`. Its comment says values matching `blood.drive_core.env_value_disabled` disable the object cache. Any other non-empty value names a cache directory.

| Item | Value |
| --- | --- |
| Disabled forms | `0`, `off` and `none` in `compiler/drive/cache/roots.blood` |
| Default path | `$HOME/.cache/blood/objs` when `HOME` is non-empty |
| Blood bench use | `bench/concurrency.md` exports `BLOOD_OBJ_CACHE=0` |
| Family pin | `BLOOD_OBJ_CACHE=0` |

## Four: blocked paths

| Path | Exact refusal |
| --- | --- |
| Debian read previous turn | Refused `debian-transport-failed`: `ssh: connect to host 192.168.0.15 port 22: Connection timed out` |
| Debian read this turn | Refused `debian-transport-failed`: `exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host` |
| Lifestream sign-in | Refused `lifestream-not-answering`: `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |

Debian SSH refuses on its port. Debian waits until that path answers again.

The desk lifestream refuses at the desk address. Lifestream work stays blocked at the transport.

## Five: build environment rows

| Variable or setting | Value |
| --- | --- |
| `TMP` and `TEMP` | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch` |
| `USERPROFILE`, `HOME`, `LOCALAPPDATA` and `APPDATA` | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| `BLOOD_CC` | `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| `BLOOD_OBJ_CACHE` | `0` |
| Build command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Door program | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/blood/bin/blood.exe` |
| Door ticket | `T-RUAN-0055 agents=blake3:2bd5a79be7069a9be44019c7b2dc9b943b9ec3c21ed12d1622c4afed3bf6200e@systems_orchestration_manager` |

## Six: evidence rows

| Check | Result |
| --- | --- |
| Contract read | Held, rev 1.2, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS read | Held, digest `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Build environment read | Held, digest `blake3:82688c32610d9eeaaac060f3c174f1fb5b67de02a5edbaf16deb7c83f3ddcea9` |
| VS and SDK C: listing | Door `list` refused `scope-out` for both paths |
| PATH inspectors | `where.exe` exit `1` for clang, lld-link, cl and vswhere |
| Blood zip removal | Held. Zip absent. Extracted files and binary remain. |
| Build rerun | Held through door. Exit `1`. No output binary. |
| C: reads | None outside the CSDK trees. |
| Breach rows owed | None this turn. |
| Live Rust door and office marker | Read only, left untouched. |
| Ticket gate | Pass. Zero findings. `259` prose strings. |
