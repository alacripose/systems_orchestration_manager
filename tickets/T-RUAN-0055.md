# T-RUAN-0055 LLVM install attempt

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0055` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0055-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0055-llvm-install` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0055/record.md` |

## One: governing words and contract

Buffy directed this piece for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: answer at a glance

| Question | Measured answer |
| --- | --- |
| LLVM release | Blood CI pins LLVM `21.1.8`. |
| LLVM archive | `clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive bytes | `942572476` |
| Archive SHA-256 | `749d22f565fcd5718dbed06512572d0e5353b502c03fe1f7f17ee8b8aca21a47` |
| Newer release check | LLVM `23.1.8` lists no Windows x64 archive. |
| Planned portable folder | `F:/agent_god_build/tools/llvm-21.1.8` |
| Planned `BLOOD_CC` | `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| Planned Blood target | `F:/agent_god_build/targets/office/blood` |
| F free before removal | `467972096` bytes |
| Blood zip bytes | `119121645` |
| Blood zip removal | Held true. One file removed. |
| F free after removal | `706551808` bytes |
| Archive shortfall | `236020668` bytes |
| Download attempt | None. Archive exceeds free space. |
| Clang version | None. `where.exe` exit `1`. No clang on PATH. |
| lld-link version | None. `where.exe` exit `1`. No lld-link on PATH. |
| VS C++ workload | Not independently verified. `build-env.json` declares it. |
| Windows SDK | Not independently verified. `build-env.json` declares it. |
| Build rerun | Exit `1`. Refusal `run-failed`. Missing clang. |
| Output binary | Absent. No `hello.exe` exists. |
| Lifestream | Refused `lifestream-not-answering`. |
| Debian read | Refused `debian-transport-failed`. |
## Three: LLVM source and archive pin

Blood CI pins one fixed LLVM release. It downloads the Windows x64 archive with `curl.exe` and unpacks it with `tar.exe` into one folder.

The archive URL and hash come from the LLVM release assets. The archive size and digest sit in the answer table.

Newer LLVM release notes mention Windows x64 assets. Its published asset list omits those Windows x64 files. This piece follows the Blood CI pin instead.

| Item | Value |
| --- | --- |
| Release tag | `llvmorg-21.1.8` |
| Archive URL | `https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.8/clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Unpack route | `tar.exe --strip-components=1` into one folder |
| Portable folder planned | `F:/agent_god_build/tools/llvm-21.1.8` |
| `clang.exe` planned | `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| `lld-link.exe` planned | `F:/agent_god_build/tools/llvm-21.1.8/bin/lld-link.exe` |
| Blood target planned | `F:/agent_god_build/targets/office/blood` |

## Four: object cache variable

Blood compiler source in `compiler/emit/cc/objcache.blood` names `BLOOD_OBJ_CACHE`. Its source comment says values matching `blood.drive_core.env_value_disabled` disable the object cache. Any other non-empty value names the cache directory.

| Item | Value |
| --- | --- |
| Compiler source | `compiler/emit/cc/objcache.blood` |
| Guide text | Values matching `blood.drive_core.env_value_disabled` disable the cache. Other non-empty values name a directory. |
| Default path | `$HOME/.cache/blood/objs` when `HOME` is non-empty |
| Disabled forms | `0`, `off` and `none` in `compiler/drive/cache/roots.blood` |
| Blood bench use | `bench/concurrency.md` exports `BLOOD_OBJ_CACHE=0` |
| Family pin | `BLOOD_OBJ_CACHE=0` for family Blood builds |

This piece pins the object cache variable for every family Blood build. The build rerun records the variable.
## Five: exact build command and real output

| Item | Value |
| --- | --- |
| Build command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Door program | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/blood/bin/blood.exe` |
| Door ticket | `T-RUAN-0055 agents=blake3:2bd5a79be7069a9be44019c7b2dc9b943b9ec3c21ed12d1622c4afed3bf6200e@systems_orchestration_manager` |
| Working directory | The door uses the nearest `AGENTS.md` root. |
| Temp env | `TMP` and `TEMP` set to `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch` |
| Home env | `USERPROFILE`, `HOME`, `LOCALAPPDATA` and `APPDATA` set to `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| Compiler env | `BLOOD_CC` set to `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| Cache env | `BLOOD_OBJ_CACHE` set to `0` |
| Build exit | Exit `1`, refusal `run-failed` |
| Build wall time | `315` ms |
| stdout | Empty |
| stdout digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| stderr digest | `blake3:a81c57a925f91b3518383681fb1aa116a1ce9a6c6a75abbb6e512e063d90caf2` |
| Output binary | Absent |
| Output size and digest | No binary produced |
| Output hash check | Door `hash` refused `hash-unreadable` |
| Target entries | `blood-db`, `home` and `linker-scratch` |
| Target listing digest | `blake3:770416e370f32b42cfaf96eac25cc3ccce66a89203e881e7b1a600c5159cc2ea` |
| Blood binary retained | `probes/T-RUAN-0054/build/blood/bin/blood.exe`, bytes `50477568`, digest `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |

The exact build command was:

```
blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe
```

The real stderr was:

```
error: [lower] rejected emit: could not start F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe. hint: check that the compiler exists and is executable. Blood requires Clang 16+ and Windows SDK / MSVC libraries: install LLVM (`winget install LLVM.LLVM` or `scoop install llvm`) and Visual Studio Build Tools (`winget install Microsoft.VisualStudio.2022.BuildTools`, selecting the C++ desktop workload and Windows SDK), put `clang.exe` on PATH, or set `BLOOD_CC=C:\Program Files\LLVM\bin\clang.exe`. To run tests without Clang, try `blood test --engine vm`. (compiler identity)
```
## Six: host tool and environment checks

| Check | Result |
| --- | --- |
| PATH clang | `where.exe clang` exit `1`, stderr `INFO: Could not find files for the given pattern(s).` |
| PATH lld-link | `where.exe lld-link` exit `1`, same stderr |
| PATH cl | `where.exe cl` exit `1`, same stderr |
| PATH vswhere | `where.exe vswhere` exit `1`, same stderr |
| Build environment file | `orchestration-devkit/scope/build-env.json`, digest `blake3:82688c32610d9eeaaac060f3c174f1fb5b67de02a5edbaf16deb7c83f3ddcea9` |
| Declared VS path | `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207/` |
| Declared Windows SDK | Version `10.0.26100.0` |
| VS C: listing | Door `list` refused `scope-out` |
| SDK C: listing | Door `list` refused `scope-out` |
| VS and SDK state | Declared by the office build environment. No independent disk check ran. |
| Breach avoidance | No read on C: outside the CSDK trees. |

## Seven: blocked paths

| Blocked path | Exact refusal |
| --- | --- |
| Debian read previous turn | Refused `debian-transport-failed`: `ssh: connect to host 192.168.0.15 port 22: Connection timed out` |
| Debian read this turn | Refused `debian-transport-failed`: `exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host` |
| Lifestream sign-in | Refused `lifestream-not-answering`: `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |

Debian SSH refuses on its port. Debian waits until that path answers again.

The desk lifestream refuses at the desk address. Lifestream work stays blocked at the transport.

## Eight: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0055`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Install portable LLVM on F:, verify tools, and rerun the Blood build. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/agent_god_build`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `prove-write`, `envelope`, `remove`, `run`, `script`, `worktree`, `commit`, `push`, `lifestream`, `debian-read` |
| 7. Source material | Contract, office AGENTS.md, Blood docs and source, LLVM release assets. |
| 8. Dependencies | Door, release keys, prose writer and gate, disk space, host tools. |
| 9. Expected changes | Ticket, record, Blood zip removal, branch commit and push. |
| 10. Acceptance criteria | Ticket names the LLVM version, digest, checks, build refusal and target directory. |
| 11. Tests and probes | Door hash, `where.exe` checks, build rerun and Debian read attempt. |
| 12. Evidence requirements | Archive digest, free space, tool checks, build streams, refusals and commit digest. |
| 13. External side effects | One Blood zip removal under the office probe, one branch commit and push. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Low disk space, missing compiler, missing VS or SDK and unreachable hosts. |
| 17. Completion and refusal | Record every measured answer. Name the exact missing piece and stop that path. |

## Nine: evidence and refusal rows

| Check | Result |
| --- | --- |
| Contract read | Held, rev 1.2, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS read | Held, digest `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Blood zip removal | Held, path `probes/T-RUAN-0054/build/blood/blood-0.0.22-windows-x86_64.zip` |
| Zip listing after removal | Zip absent. Blood binary and extracted files remain. |
| Blood binary hash | `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| Blood directory listing | Digest `blake3:87b4fd201f519450866aee4919878a90afd3c41b9df48d633cc1c08b8c7469bd` |
| Build rerun command | Held through door, exit `1`, refusal `run-failed` |
| Build output check | No `hello.exe`. Door `hash` returned `hash-unreadable`. |
| LLVM fetch route | None added. No fetch ran. |
| Live Rust door | Read only, left untouched. |
| Office marker | Read only, left untouched. |
| Breach rows owed | None this turn. |

## Ten: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.

The office checkout exceeds free space on `F:`. The worktree uses door `--exclude` patterns.

```
projects
lives
logs
runlogs
evidence
artifacts
docs
legacy-devkit
registers
upload.cloud-attachments.freebuff.publish.scratch.work
build
probes/T-RUAN-0054/build
```
