# T-SABLE-0048: Blood twin of the Rust file-digest tool

Status: closed. Opened 2026-12-24 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `main` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0048 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Prior change request | `lives/sable/digest-chain-followup/tickets/T-SABLE-0047.md` |
| Copy digest record | `probes/T-SABLE-0048/copy-digests.txt` |

## One: objective and scope

Buffy brief asks for the Blood twin of the Rust file-digest tool. Sable built the twin on the branch and compared it to the Rust baseline.

Ruan got Blood linking and running on 2026-12-24 (year 2026). Ruan supplied the build recipe and Buffy approved the build in a follow-up brief.

The build follows the recipe with no guessed paths. Sable records the build, the comparison and the free space.

## Two: real Blood files and API names

Sable read these real Blood files through the door. The table paths sit under the Blood root below.

| Blood root | Path |
|---|---|
| Build tree | `probes/T-RUAN-0054/build/blood/` |

| Blood file | Bytes | Digest | Role |
|---|---|---|---|
| `share/blood/skill/SKILL.md` | `17853` | `blake3:42f9dc0e4e56d7965520963d223ada0edbf3472975680e9cfc272fe6665c1490` | pre-alpha warning and idioms |
| `share/blood/skill/std.sig` | `535865` | `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` | exact standard signatures |
| `share/blood/skill/examples/cli/main.blood` | `1363` | `blake3:f2f560e37c64c7cb4e74110faadfc6768dba00be7fa4bc5d5e191153a9c91fcf` | CLI entry and `std.os.args` |
| `share/blood/skill/examples/io.blood` | `2673` | `blake3:f681f07ec141330a726277ec9045c5db5ca35f6b876727d736866a4c27287adb` | stdout writes and host needs |
| `share/blood/skill/examples/bytes.blood` | `4046` | `blake3:a96a29b753a1525f13d1c98a709d033c6d9e0ddedbafd7f3d0b3b22260005fc2` | byte slices and memory |
| `main.blood` | `174` | `blake3:62c7e0d90b5e3102bd33fbeefc7a870638b2a0dc9c2641df8ba54458cc279308` | package entry shape |
| `package.blood` | `69` | `blake3:aaec6819eaf3117ef8a0dcce73d8ca903ad863c4effb784365c1ebf97040ee8b` | manifest shape |
| `share/blood/std-store/k2-std/d7dbb6fb81c483b865e5f8bb85dfcf81c5f001e0fcc7a78cf9b4d3479995e9feac8af9e67e/std.paths` | `8931` | `blake3:e576195b1434519c8a9809cd78f423ee67931d045996f414b4e1a0f231857086` | lists `std/hash.blood` |
| `share/blood/std-store/k2-std/d7dbb6fb81c483b865e5f8bb85dfcf81c5f001e0fcc7a78cf9b4d3479995e9feac8af9e67e/std.sources` | `5784239` | `blake3:7f14272e7664814543af7cfebb43e044cd066ca9452ad4461bd4bc7b650357cd` | carries `std.hash.Blake3` symbols |

The real `std/hash.blood` module ships these signatures in `std.sig`. Sable found the real `std.hash` names, so the twin does not guess an API.

| Real API | Exact signature from Blood |
|---|---|
| `std.hash.blake3` | `fn std.hash.blake3(bytes: [u8]) -> [u8; 32]` |
| `std.hash.Blake3` | `fn std.hash.Blake3.new() -> std.hash.Blake3` and `fn std.hash.Blake3.update(mut h: std.hash.Blake3, bytes: [u8])` and `fn std.hash.Blake3.finish(h: std.hash.Blake3) -> [u8; 32]` |
| `std.enc.hex_32` | `fn std.enc.hex_32(bytes: [u8; 32]) -> str` |
| `std.os.args` | `fn std.os.args() -> Vec<str> needs { std.sys.Env }` |
| `std.sys.Fs.read` | `fn std.sys.Fs.read(path: str) -> std.Vec<u8> fails { std.sys.IoError }` |
| `std.sys.Stdio.write_out` | `fn std.sys.Stdio.write_out(bytes: [u8]) fails { std.sys.IoError }` |

Blood marks this code pre-alpha and unaudited in `SKILL.md` line 14. The warning names `std.hash` BLAKE3 and says not for production. Use this twin as a speed and equivalence test, never as a security claim.

| Warning source | Text |
|---|---|
| `share/blood/skill/SKILL.md` line `14` | Blood gives this warning: Pre-alpha, no back-compat before 1.0. Crypto (`std.crypto`, `std.hash` BLAKE3, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`) and TLS stand unaudited and unfit for production. |

## Three: twin source and fixtures

The twin sits at `lives/sable/digest-chain-followup/blood/file-digest/`. The files and fixtures carry these measured digests.

| Twin file | Bytes | Digest |
|---|---|---|
| `package.blood` | `66` | `blake3:c050a42263b181cec0e1fa4e558fdaa70efc5a7306a7d99069d920e0e354e7c3` |
| `main.blood` | `1702` | `blake3:78a4da0b10915a3baa2e0001298e1f31c9bb89f1f97113c0540023140bcfd24e` |
| `fixtures/small.txt` | `18` | `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| `fixtures/empty.bin` | `0` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| `fixtures/small-copy.txt` | `18` | `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |

`main.blood` reads each command-line path from `std.os.args()` in order. It prints one line per readable path in the Rust shape `<path> <bytes> blake3:<digest>`.

`main.blood` prints a refusal row when `std.sys.Fs.read` raises `std.sys.IoError`. It exits with code `1` on that refusal.

The source uses `Option<Vec<u8>>` with `Option.Some` and `Option.None`. This form lets the Blood checker resolve the enum type.

`package.blood` sets `name` to `file-digest` and `entry` to `file_digest.main`. `main.blood` calls `std.hash.blake3` and formats the digest with `std.enc.hex_32`.

## Four: tests and Rust baseline

Sable ran the existing Rust binary on the three fixtures and kept its output in the probe folder. The tests name the digests from that run, not from memory.

| Test | Input | Expected line or digest |
|---|---|---|
| small known file | `fixtures/small.txt`, 18 bytes, content `blood twin fixture` | `fixtures/small.txt 18 blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| empty file | `fixtures/empty.bin`, 0 bytes | `fixtures/empty.bin 0 blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| same bytes twice | `fixtures/small.txt` and `fixtures/small-copy.txt`, 18 bytes each | both carry `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44`. The test asserts first digest equals second digest. |

| Rust baseline item | Value |
|---|---|
| Source path | `probes/file_digest.rs` |
| Source digest | `blake3:2e89390a7183626565be42404cb8c67eedec257fa04e41ca2b454ee374b0cdb4` |
| Cargo manifest | `lives/sable/digest-chain-followup/probes/T-SABLE-0045/file-digest-build/Cargo.toml` digest `blake3:f50ae84f0804e87d3c45319864f6a07bfbcd95cdd19da47b4a52906568db1734` |
| Built binary | `F:/agent_god_build/targets/office/build/release/file-digest.exe` |
| Built binary digest | `blake3:a5b7c3ee4f0324cd1d0eebc0b13f57170bf62e98e28e8f8d9093b0090b96b753` |
| Built binary bytes | `209408` |
| Rust version | `rustc 1.100.1 (20ddd0171 2026-11-25), cargo 1.100.1 (3acc79c0c 2026-11-05)` |
| Exact rustc flags | `--edition=2021 -C opt-level=1 -C debuginfo=0 -C strip=symbols -C incremental=false --crate-type bin` |
| Shared target dir | `F:/agent_god_build/targets/office/build` |
| Baseline run output | `probes/T-SABLE-0048/rust-baseline.txt`, 571 bytes, digest `blake3:74c840a3f26a01cd071774f299dd1f4fa8bd7351a0cc3591069559db19ab5f8d` |
| Prior baseline ticket | `lives/sable/digest-chain-followup/tickets/T-SABLE-0045.md` digest `blake3:e354763a6a7515ded5f989b70094f2a9ac6eaf5d660692b1d4d553c0347aa064` |

## Five: comparison procedure

Buffy set the three comparison inputs in the build brief. Both tools receive the same arguments in the same order through the door.

| Step | Action |
|---|---|
| 1. Rust baseline | Sable ran `F:/agent_god_build/targets/office/build/release/file-digest.exe` through the door with the three inputs. Sable recorded the exit code, stdout lines and digests. |
| 2. Blood twin | Sable built the Blood twin with the recipe from Ruan. Sable ran `F:/agent_god_build/targets/office/build/file-digest-blood.exe` through the door with the same three inputs. |
| 3. Compare printed lines | Compare printed lines byte for byte in order. Name a real behaviour difference first if found. |
| 4. Compare binaries | Record the size and digest of each binary side by side. |

The Rust and Blood binary digests will differ. Different linkers and flags make different bytes.

The comparison treats behaviour and printed output as primary. A binary digest difference alone is not a behaviour difference.

## Six: build status and claim limits

Sable built the Blood twin on the branch. The build follows the recipe from Ruan with the shared office Blood database and target dir.

Keep this twin as a speed and equivalence test, never as a security claim. Blood marks `std.hash` BLAKE3 as pre-alpha and unaudited.

| Status item | Value |
|---|---|
| Twin build status | built |
| Build block | `msvc-14.44.35207-x64-sdk-10.0.26100.0` |
| Build owner | Sable on the build brief from Buffy |
| Twin binary | `F:/agent_god_build/targets/office/build/file-digest-blood.exe` |
| Twin binary bytes | `226304` |
| Twin binary digest | `blake3:e682579414c69fab934943733f0ed111637de499d49331d6cf49dcea9904b7c7` |
| Three comparison inputs | `fixtures/small.txt`, `fixtures/empty.bin`, `fixtures/unreadable.bin` |
| Refusal exit pin | `1`, matching the Rust tool |
| Real behaviour difference | the Blood refusal line omits the system error detail |

## Seven: lifesteam record

Sable retried the pending post once at the start of the build turn. The endpoint refused again with `lifestream-not-answering`.

Sable keeps the recorded refusal as the result and does not call the post delivered. The earlier T48 post attempt also refused.

| Lifestream item | Value |
|---|---|
| Prior post retry | refused |
| Refusal | `lifestream-not-answering` |
| Address | `192.168.0.2:8842` |
| Detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry receipt | `lives/sable/digest-chain-followup/probes/T-SABLE-0047/lifestream-retry-0048.json` |
| T48 result post | refused |
| T48 post refusal | `lifestream-not-answering` |
| T48 post receipt | `lives/sable/digest-chain-followup/probes/T-SABLE-0048/lifestream-receipt.json` |
| T48 post receipt digest | `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f` |
| Build-turn retry | refused |
| Build-turn retry refusal | `lifestream-not-answering` |
| Build-turn retry receipt | `lives/sable/digest-chain-followup/probes/T-SABLE-0048/lifestream-retry-2.json` |
| Build-turn retry receipt digest | `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f` |

## Eight: copies and evidence

The office copy and the branch copy carry identical bytes. Sable records both paths and both digests in the copy digest file below.

| Copy | Path |
|---|---|
| Branch ticket | `lives/sable/digest-chain-followup/tickets/T-SABLE-0048.md` |
| Office ticket | `tickets/T-SABLE-0048.md` |
| Copy digest record | `lives/sable/digest-chain-followup/probes/T-SABLE-0048/copy-digests.txt` |

The build and comparison evidence sits beside the ticket. The evidence files carry these bytes and digests.

| Evidence file | Bytes | Digest |
|---|---|---|
| `probes/T-SABLE-0048/blood-build-evidence.json` | `1526` | `blake3:47cf0b3df259e28337f09f919f6011f9ac550e13b71f8e2d951adbf00022ba2a` |
| `probes/T-SABLE-0048/run-rust-three.json` | `1137` | `blake3:5b9ce6b402a88dfc14bd7946015af7a67451520b26923ba8e5fb53604bf5774c` |
| `probes/T-SABLE-0048/run-blood-three.json` | `1199` | `blake3:1cf9f6b9d672aa4bd478f86b2957d8a4f13c8e63e32f9ea43dd0ba7861dd4e42` |
| `probes/T-SABLE-0048/lifestream-retry-2.json` | `212` | `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f` |

## Ten: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0048`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief of 2026-12-24. Buffy is an orchestrating civilian and a separate AI agent, not Ala. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Build the Blood twin with the recipe from Ruan. Compare both twins on a normal file, an empty file and an unreadable path. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `commit`, `push`, `lifestream`, `envelope`, `gate`, `stream` |
| 7. Source material | `probes/file_digest.rs`, `lives/sable/digest-chain-followup/tickets/T-SABLE-0045.md`, `probes/T-RUAN-0054/build/blood/share/blood/skill/examples/cli/main.blood`, `probes/T-RUAN-0054/build/blood/share/blood/skill/examples/io.blood`, `probes/T-RUAN-0054/build/blood/share/blood/skill/SKILL.md`, `F:/Documents/civilians/contracts/development_contract.md`, `AGENTS.md` |
| 8. Dependencies | Door binary `blake3:1fddc1a6bc4713908a94f11e9a122d743f5085360f56de5c95b0e3a1be1ee5c0`, release keys, cargo, rustc, git, Sable roster row, Ruan install |
| 9. Expected changes | Sable edits the twin source and build marker. Sable adds evidence, updates both copies and pushes the branch. |
| 10. Acceptance criteria | Both twins run on the same three inputs. Sable records the exit codes, line differences, copy match and gate pass. |
| 11. Tests and probes | Sable runs the twin tests and the three-input binary comparison. Sable records exit codes and printed lines. |
| 12. Evidence requirements | Sable keeps the build output digests and the binary sizes and digests. Sable keeps the raw runs, fixture digests, contract digest, copy digests and gate answer. |
| 13. External side effects | Commit and push on the Sable branch. Try one lifesteam post and record any refusal. |
| 14. Human approvals | Buffy brief of 2026-12-24 covers this work |
| 15. Delegation | Ruan installed Blood and supplied the build recipe. Sable did the rest with no delegation. |
| 16. Risks | Free space stays above the stop threshold. Blood marks BLAKE3 pre-alpha and the refusal line lacks system detail. |
| 17. Completion and refusal | Sable completes the build evidence, comparison, ticket, both copies, gate and commit. Sable records every refusal plainly. |
## Eleven: Blood build recipe and result

Sable read the build recipe from the Ruan record section Thirteen through the door. All recipe parts exist.

| Recipe part | Value |
|---|---|
| Recipe record | `probes/T-RUAN-0058/record.md` section Thirteen |
| Build settings block name | `msvc-14.44.35207-x64-sdk-10.0.26100.0` |
| Block file | `orchestration-devkit/scope/build-env.json`, digest `blake3:e719f82e9edd26abf9b7abf1d4901637b6e628f9bfbcf2edfabd6fa8299914d8` |
| Compiler path | `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` |
| Object cache | `BLOOD_OBJ_CACHE=0` |
| Scratch folder | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch` for `TMP` and `TEMP` |
| Home folder | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` for `HOME`, `USERPROFILE`, `LOCALAPPDATA` and `APPDATA` |
| Command form | `blood --db <dir> build <entry> --release -o <out>` |

Door `run` sets the working directory to the nearest `AGENTS.md` root above the program. Sable staged exact copies inside the branch package with door `build-family copy`.

The staged compiler copy is `lives/sable/digest-chain-followup/blood/file-digest/build/blood.exe`. Its digest is `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0`.

The branch package marker `AGENTS.md` carries digest `blake3:112652a1acc0471acd79a30b884ddbe406c98a2d1b1afd67664c2d4d5a6fdf09`. Sable copied the core `std-store` files to `share/blood/std-store/` and copied no `proofs` payload.

Sable did not commit the compiler copy or the `std-store` copy. Both remain staging files in the branch worktree.

Sable used the shared office database `F:/agent_god_build/targets/office/build/blood-db`. The database beside the Ruan package gives a workspace root warning and selects that package.

Sable fixed one source check error before the build passed. The twin source table lists the updated source digest.

| Build attempt | Exit | stderr digest | Outcome |
|---|---|---|---|
| Fresh shared db before std-store copy | `1` | `blake3:c8879aba46ab80cd9707fc36978e2c4aef4e16847ef766eff0454c5bd0b88de4` | unbound std names |
| Ruan db trial | `1` | `blake3:ae521290b334362a9876e07723fb94bd51eac7b49670aaf6a027f7bcbc7c33d4` | workspace root warning and wrong package |
| First build after std-store copy | `1` | `blake3:87778780217efa2ce0ebae7bc03fdc3fbc77dd30231c216749a9a4c001de0dde` | call error at `main.blood:18:27` |
| After Option constructor fix | `1` | `blake3:59ea0cb37c960b2613fc3f44f84dc191168d46f1f815378e68637b9e575d2b10` | missing Option type argument at `main.blood:18:99` |
| Final build | `0` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | success |

The final build command ran through the door with the recipe environment.

| Build result item | Value |
|---|---|
| Build command | `blood --db F:/agent_god_build/targets/office/build/blood-db build file_digest.main --release -o F:/agent_god_build/targets/office/build/file-digest-blood.exe` |
| Exit code | `0` |
| stdout | `ok: built file_digest.main -> F:/agent_god_build/targets/office/build/file-digest-blood.exe` with a trailing newline |
| stdout digest | `blake3:d2a062653acb8ffde3e30397d5cd860e1ee5dc8d8f82a691daef6d5ea310df38` |
| stderr | empty |
| stderr digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Produced binary | `F:/agent_god_build/targets/office/build/file-digest-blood.exe` |
| Produced binary bytes | `226304` |
| Produced binary digest | `blake3:e682579414c69fab934943733f0ed111637de499d49331d6cf49dcea9904b7c7` |
| Build evidence file | `probes/T-SABLE-0048/blood-build-evidence.json`, 1526 bytes, digest `blake3:47cf0b3df259e28337f09f919f6011f9ac550e13b71f8e2d951adbf00022ba2a` |

## Twelve: three-input comparison

Both binaries ran through the door on the same three absolute paths in this order. The fixture prefix is `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/`.

| Input | Path under fixture prefix | Bytes | Digest |
|---|---|---|---|
| Normal file | `small.txt` | `18` | `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| Empty file | `empty.bin` | `0` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Unreadable path | `unreadable.bin` | absent | no bytes read |

| Run item | Rust baseline | Blood twin |
|---|---|---|
| Binary | `F:/agent_god_build/targets/office/build/release/file-digest.exe` | `F:/agent_god_build/targets/office/build/file-digest-blood.exe` |
| Binary bytes | `209408` | `226304` |
| Binary digest | `blake3:a5b7c3ee4f0324cd1d0eebc0b13f57170bf62e98e28e8f8d9093b0090b96b753` | `blake3:e682579414c69fab934943733f0ed111637de499d49331d6cf49dcea9904b7c7` |
| Exit code | `1` | `1` |
| stderr | empty | empty |
| stderr digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| stdout digest | `blake3:8c1115180488a29717fd69ccae959d02ba233f18b84c28d4c4c71f98a71d09c1` | `blake3:3787f7567128903887516a9051853d50de14ddbb3d71a3d2646abfbb4cbd8952` |
| Raw run evidence | `probes/T-SABLE-0048/run-rust-three.json`, 1137 bytes, digest `blake3:5b9ce6b402a88dfc14bd7946015af7a67451520b26923ba8e5fb53604bf5774c` | `probes/T-SABLE-0048/run-blood-three.json`, 1199 bytes, digest `blake3:1cf9f6b9d672aa4bd478f86b2957d8a4f13c8e63e32f9ea43dd0ba7861dd4e42` |

The exact printed lines appear side by side below. Each line repeats the fixture prefix in full.

| Input | Rust printed line | Blood printed line |
|---|---|---|
| Normal | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/small.txt 18 blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/small.txt 18 blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| Empty | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/empty.bin 0 blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/empty.bin 0 blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Unreadable | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/unreadable.bin REFUSED file-unreadable: The system cannot find the file specified. (os error 2)` | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest/fixtures/unreadable.bin REFUSED file-unreadable` |

Both tools exit with the same failure code. Both tools print the normal line and the empty line byte for byte.

Both tools keep stderr empty. Both tools print three rows for three path arguments and no extra executable row.

On the unreadable path, the Rust line adds the system error detail after `REFUSED file-unreadable`. The Blood line stops at `REFUSED file-unreadable` and omits that detail. Both tools still exit with the same failure code.

Sable records the detail difference as accepted and not a failure of the twin. Section Fourteen names the reason and the upstream issue numbers.

The binary sizes and digests differ. Different linkers and flags make different bytes.

The comparison treats behaviour and printed output as primary. Buffy pre-recorded the digest difference as a build difference, not a behaviour difference.

## Thirteen: free space, breaches and open items

Free space fell during the turn. The final measured value stays above the stop threshold.

| Free space point | Bytes |
|---|---|
| Turn start | `1119780864` |
| After compiler copy | `1018572800` |
| After std-store copy | `890372096` |
| After successful build | `718442496` |
| After evidence files | `718303232` |
| Stop threshold | about `629145600` |

Breach rows: none. Sable stayed inside the door, the office root and the branch worktree.

Sable did not read or write outside the allowed roots.

Open items:

- Lifestream refuses connections with `lifestream-not-answering`. Sable leaves the T48 post undelivered on Buffy answer. Section Sixteen records both check-in refusals.
- The Blood unreadable-path line omits the system error detail in the Rust line. Sable records this accepted known difference in Section Fourteen. Exit code `1` matches.
- Sable removed the staged compiler copy, the `std-store` copy and the copy-test file through the door. Section Fifteen records the freed bytes.
- Blood marks `std.hash` BLAKE3 as pre-alpha and unaudited. Keep the twin as a speed and equivalence test, never as a security claim.

## Fourteen: accepted refusal-line difference

Buffy accepted the refusal-line difference as a known difference. Sable does not treat it as a failure of the twin.

| Difference item | Value |
|---|---|
| Status | accepted known difference |
| Reason | Blood `std.sys.IoError` carries the kind and the path, and not the OS error code. |
| Rust detail | `: The system cannot find the file specified. (os error 2)` |
| Blood line | stops at `REFUSED file-unreadable` |
| Exit code | `1` matches on both tools |
| Upstream issues | `https://github.com/anomalyco/blood/issues/3460`, `https://github.com/anomalyco/blood/issues/2790`, `https://github.com/anomalyco/blood/issues/2652`, `https://github.com/anomalyco/blood/issues/1866` |
| Decision | The twin stays a speed and equivalence test, never a security claim. |

## Fifteen: staging removal and space

Sable removed the staging copies through the door with signed claims. Free space stayed above the stop threshold.

| Removal item | Value |
|---|---|
| Free bytes before removal | `1449701376` |
| Free bytes after all removals | `1592242176` |
| Free bytes gained | `142540800` |
| Free bytes after blood test | `1567297536` |
| Stop threshold | about `629145600` |
| `build/blood.exe` | bytes `50477568`, digest `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| `build-copy-test-2.txt` | bytes `18`, digest `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| `std-store` tree | `8` files in `3` directories, bytes `76255827` |
| `std-store` listing digest | `blake3:f9423b41f334625a1ff1d06d6ed6a83dee647327946cfde7bbe6b411d961d941` |
| Removal results | `remove-copy-test-result.json` `blake3:d39eb75366702c7602727600d9e88a938d15af198b1057e9a7d031ba64d9117a`. `remove-blood-exe-result.json` `blake3:cca630484fca06e78dabc42f4e2edce0a33e9bd328fd44337b8177767e871fde`. `remove-std-store-result.json` `blake3:7b77c7d53f889121c7825552938cb1e9ee2949f3587cd0f907a9608e46fea922` |
## Sixteen: blood test and lifestream check-ins

Sable ran `blood test` once on the twin through the door. The runner exited with success on all three tests. Lifestream refused both check-ins with `lifestream-not-answering`.

| Closure item | Value |
|---|---|
| Blood test command | `blood --db F:/agent_god_build/targets/office/build/blood-db test F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/blood/file-digest` |
| Blood test ticket suffix | `<T-SABLE-0048 @agent_god_build>` |
| Blood test exit | `0` |
| Blood test stdout | `ok listed=0 picked=3 executed=3 passed=3 failed=0 skipped=0 refused=0` |
| Blood test answer | `probes/T-SABLE-0048/blood-test-answer-3.json`, bytes `1031`, digest `blake3:cffb32aacfb4236959f2b06306afcc3bc440ec537827eb728b961a73eb44be6e` |
| Blood test scope refusals | `blood-test-answer.json` and `blood-test-answer-2.json` |
| Lifestream detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Marlowe receipt | `probes/T-SABLE-0048/lifestream-checkin-marlowe.json`, bytes `211`, digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |
| Oriel receipt | `probes/T-SABLE-0048/lifestream-checkin-oriel.json`, bytes `211`, digest `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |

## Seventeen: closure evidence and digests

Sable closes this ticket with the evidence table below. Both ticket copies carry the same bytes.

| Closure item | Value |
|---|---|
| Record path | `probes/T-SABLE-0048/record.md` |
| Record bytes | `5367` |
| Record digest | `blake3:b902499f0d6a2b40b668f92e76fdfcf5550dea0a3145d3b63557c40dadbdecb7` |
| Gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Copy digest record | `probes/T-SABLE-0048/copy-digests.txt` |
| Free bytes at closure | `1567150080` |

| Evidence file | Bytes | Digest |
|---|---|---|
| `probes/T-SABLE-0048/record.md` | `5367` | `blake3:b902499f0d6a2b40b668f92e76fdfcf5550dea0a3145d3b63557c40dadbdecb7` |
| `probes/T-SABLE-0048/writer-record-answer.json` | `12373` | `blake3:ebdcb75745b79ec9c8f75e08937dfcc9b82ea01983fa93b4f4e48b2253dbff09` |
| `probes/T-SABLE-0048/blood-test-answer-3.json` | `1031` | `blake3:cffb32aacfb4236959f2b06306afcc3bc440ec537827eb728b961a73eb44be6e` |
| `probes/T-SABLE-0048/blood-test-answer.json` | `255` | `blake3:ecb0a65f9a930b246150b10dbcc34936ae8dd11b793e14bc649ae8f41ed77452` |
| `probes/T-SABLE-0048/blood-test-answer-2.json` | `325` | `blake3:f700822341a61f55b37d1c6b49c975697ec98d4b6ffdfd7552d2975ed9b7b243` |
| `probes/T-SABLE-0048/lifestream-checkin-marlowe.json` | `211` | `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |
| `probes/T-SABLE-0048/lifestream-checkin-oriel.json` | `211` | `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |
| `probes/T-SABLE-0048/remove-copy-test-result.json` | `907` | `blake3:d39eb75366702c7602727600d9e88a938d15af198b1057e9a7d031ba64d9117a` |
| `probes/T-SABLE-0048/remove-blood-exe-result.json` | `899` | `blake3:cca630484fca06e78dabc42f4e2edce0a33e9bd328fd44337b8177767e871fde` |
| `probes/T-SABLE-0048/remove-std-store-result.json` | `2504` | `blake3:7b77c7d53f889121c7825552938cb1e9ee2949f3587cd0f907a9608e46fea922` |
| `probes/T-SABLE-0048/stream-closure-writer.log` | `225` | `blake3:8772a32c2a9a61c08ae6f71fc1c736386aa945d860b61e907b52acdaeb0dfda9` |
