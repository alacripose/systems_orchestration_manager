# T-RUAN-0054 Blood toolchain check

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0054` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0054-blood-toolchain` |
| Worktree | `lives/ruan/t-ruan-0054-blood-toolchain` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Language register digest | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Record | `probes/T-RUAN-0054/record.md` |

## One: governing words and contract

Buffy directed this piece for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: answer at a glance

| Question | Measured answer |
| --- | --- |
| Blood version | `blood 0.0.22 (#bf91a928, store vintage #97d9c993)` |
| Fetch URL | `https://github.com/anomalyco/blood/releases/download/v0.0.22/blood-0.0.22-windows-x86_64.zip` |
| Fetch path | `probes/T-RUAN-0054/build/blood/blood-0.0.22-windows-x86_64.zip` |
| Archive bytes | `119121645` |
| Archive SHA-256 | `52292dd17861f8f33edab7b8f395e52487d184c5da01c6e2392d2cb2132cfbff` |
| Archive BLAKE3 | `blake3:c5367364996ce27770d94aad423380ebeffb76ecb1d8d41f99b8f985a06f0d73` |
| Binary path | `probes/T-RUAN-0054/build/blood/bin/blood.exe` |
| Binary bytes | `50477568` |
| Binary BLAKE3 | `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| Version result | Held through the door. stdout `blood 0.0.22 (#bf91a928, store vintage #97d9c993)` |
| Package probe | `probes/T-RUAN-0054/build/blood/package.blood` and `probes/T-RUAN-0054/build/blood/src/main.blood` |
| Build command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Build exit | Exit `1`. Refusal `run-failed`. No executable written. |
| Build stdout | Empty, digest `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Output flag | `-o` names the output path. |
| Output file | No `hello.exe` exists after the failed run. |
| Output hash check | Door `hash` returned `REFUSED hash-unreadable`. |
| Default output docs | Blood docs name `outer.exe` in the package directory. |
| Default output observed | No, because the build stopped before emit. |
| Shared target directory | `F:/agent_god_build/targets/office` |
| Shared build directory | `F:/agent_god_build/targets/office/build` |
| Target profile source | `F:/Documents/systems_orchestration_manager/.cargo/config.toml`, digest `blake3:5533e813e853097ac6f4fc915e63b719fd385cc1b27dfec209c7e4a7d03a0036` |
| Small build profile | `debug = false`, `incremental = false`, `strip = "symbols"`, package wildcard `debug = false` |
| Probe target directory | `probes/T-RUAN-0054/build/target` with `blood-db`, `home` and `linker-scratch` |
| Windows binary | The Blood binary runs. |
| Windows build | Native build stops at missing `clang.exe`. |
| Host PATH check | `where.exe` found no `clang`, `lld-link`, `blood` or `pwsh` on `PATH`. |
| Host PowerShell | Windows PowerShell 5.1 exists. |
| VS Community check | `vsdevcmd.bat` and `vcvars64.bat` exist under VS 2022 Community. |
| Debian measurement | Not measured on the host. |
| Debian door refusal | Door `debian-read --path /etc/os-release` returned `debian-transport-failed` twice. |
| Debian refusal detail | `ssh: connect to host 192.168.0.15 port 22: Connection timed out` |
| Debian docs requirements | Blood docs require Linux x86-64, glibc 2.27+, Clang 16+ and Haswell or Zen AVX2. |
| Linux archive | `blood-0.0.22-linux-x86_64.tar.gz`, SHA-256 `f2189452575967f00d754e8a9c67dc6a915f9d8e8110b65514dcf52547e20b7b` |

## Three: exact build command and real output

| Item | Value |
| --- | --- |
| Probe package | `probes/T-RUAN-0054/build/blood` |
| Local marker | `probes/T-RUAN-0054/build/blood/AGENTS.md` |
| Marker digest | `blake3:2bd5a79be7069a9be44019c7b2dc9b943b9ec3c21ed12d1622c4afed3bf6200e` |
| Working directory | The door uses the nearest `AGENTS.md` root. |
| Build directory | The build ran from that package directory. |
| Door program | `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/blood/bin/blood.exe` |
| Door ticket | `T-RUAN-0054 agents=blake3:2bd5a79be7069a9be44019c7b2dc9b943b9ec3c21ed12d1622c4afed3bf6200e@systems_orchestration_manager` |
| Temp env | `TMP` and `TEMP` set to `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/linker-scratch` |
| Home env | `USERPROFILE`, `HOME`, `LOCALAPPDATA` and `APPDATA` set under `F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/home` |
| Door separator | `--` then the Blood invocation |

The Blood invocation inside the door call was:

```
blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe
```

The real stderr was:

```
error: [lower] rejected emit: could not start clang.exe. hint: check that the compiler exists and is executable. Blood requires Clang 16+ and Windows SDK / MSVC libraries: install LLVM (`winget install LLVM.LLVM` or `scoop install llvm`) and Visual Studio Build Tools (`winget install Microsoft.VisualStudio.2022.BuildTools`, selecting the C++ desktop workload and Windows SDK), put `clang.exe` on PATH, or set `BLOOD_CC=C:\Program Files\LLVM\bin\clang.exe`. To run tests without Clang, try `blood test --engine vm`. (compiler identity)
```

| Stream or check | Result |
| --- | --- |
| stderr digest | `blake3:6360e40e6339b8cb1e48b91b7996fc3d3e6c9443ddfd3e2ace8fc6176a72cc09` |
| stdout digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Target entries | `blood-db`, `home` and `linker-scratch` |
| Target listing digest | `blake3:770416e370f32b42cfaf96eac25cc3ccce66a89203e881e7b1a600c5159cc2ea` |
| Output check | No `hello.exe` exists in the target directory. |

## Four: target directory and small build profile

The family shared target directory is `F:/agent_god_build/targets/office`. The shared build directory is `F:/agent_god_build/targets/office/build`.

| Profile item | Value |
| --- | --- |
| Profile source | `.cargo/config.toml`, digest `blake3:5533e813e853097ac6f4fc915e63b719fd385cc1b27dfec209c7e4a7d03a0036` |
| Debug info | `debug = false` |
| Incremental data | `incremental = false` |
| Symbols | `strip = "symbols"` |
| Package dependencies | `debug = false` |
| Blood release default | Blood `build` defaults to release. |
| Blood symbols | Omit `--symbols` to keep symbols stripped. |
| Blood incremental | Blood has no incremental build flag. |
| Blood store | `--db DIR` or `BLOOD_DB` selects the store. |
| Store placement | The store path sits under the target directory. |
| Object cache | `BLOOD_OBJ_CACHE=0` disables the object cache. |
| Probe target | This probe used `probes/T-RUAN-0054/build/target`. |
| Probe target reason | No artifact existed because the build stopped before output. |
| Migration target | Use `F:/agent_god_build/targets/office` for Blood output. |
| Migration flags | Put `--db` under that directory and omit `--symbols`. |

## Five: dual machine use and lifestream collaboration

One door on both machines stays blocked today. The Blood binary runs on DESKTOP-1PSLSA3. No native build can finish without Clang and the linker.

The door cannot reach the Debian host. No Debian build ran. No Debian prerequisite has a measurement yet.

Both hosts can share Blood v0.0.22 once Clang 16+ arrives. Blood publishes a Windows archive and a Linux archive. Both hosts then share one language and command shape.

One door call can dispatch a native build on each host. A shared output layout sits under the family target directory.

Windows support stays experimental in this release. Debian needs Clang 16+, glibc 2.27+ and an AVX2 CPU. Cross-compilation from one host remains untested.

The door must not promise one-host builds for both targets. The release is pre-alpha. The archive pin and version string must stay fixed.

| Lifestream check | Result |
| --- | --- |
| Attempts | Two `lifestream` calls returned `lifestream-not-answering`. |
| Transport | `192.168.0.2:8842` |
| Detail | `No connection could be made because the target machine actively refused it. (os error 10061)` |
| Messages landed | None. |

Lifestream collaboration stays blocked at the transport today. The Blood archive supplies the compiler CLI and standard libraries. It supplies no measured MCP or lifestream server.

Lifestream collaboration remains a door and devkit duty. The same door streams can request Blood builds on either host. The migration cannot assume Blood supplies collaboration or dual-host builds.

## Six: install steps first

Blood fetch succeeded and the binary runs. Builds still need the compiler install on this host. Do not convert family code or the live Rust door yet.

1. Install LLVM with Clang 16+ and `lld-link.exe` on DESKTOP-1PSLSA3. Use `winget install LLVM.LLVM` or a portable LLVM archive under a family path. Add LLVM `bin` to `PATH` or set `BLOOD_CC` to `clang.exe`.

2. Check the Visual Studio Community install for the C++ desktop workload. Check the Windows SDK too. PowerShell 7 stays optional because Windows PowerShell 5.1 exists.

3. From the package directory, run `blood --version`. Run the exact build command with the shared target directory. A successful run writes `hello.exe`.

4. Restore the door `ssh` path to Debian. Check `uname -m`, glibc version and AVX2 support. Install Clang 16+ and `lld`.

5. Fetch `blood-0.0.22-linux-x86_64.tar.gz` and verify the SHA hash above. Unpack it under a family path. Run `blood --version` and the same build command with a Linux path.

6. Write the dual-machine door and lifestream design ticket only after both builds pass.

## Seven: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0054`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Measure whether Blood builds on DESKTOP-1PSLSA3 and record the toolchain truth. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `fetch`, `script`, `gate`, `worktree`, `commit`, `push`, `envelope`, `lifestream`, `debian-read` |
| 7. Source material | Contract, office AGENTS.md, language register, Blood release notes and archive. |
| 8. Dependencies | Door, release keys, prose writer and gate, network fetch, host compiler tools. |
| 9. Expected changes | Ticket, record, Blood archive and extraction under the ticket probe, branch commit and push. |
| 10. Acceptance criteria | The ticket names the Blood version, URL, digest, build command, real output and target directory. |
| 11. Tests and probes | Real version call, real compile attempt, digest check, target directory check and Debian read attempt. |
| 12. Evidence requirements | Fetch answer, archive digest, compiler output, directory listing, Debian refusal and commit digest. |
| 13. External side effects | One archive download under the office probe, one branch commit and push, lifestream post attempts. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Missing Clang or linker, host changes, network refusal and Debian host unreachable. |
| 17. Completion and refusal | Measure and record the version, fetch, digest, build attempt and target directory, then close. The compiler build refusal stays a recorded block, not a pass. |

## Eight: evidence and refusal rows

| Check | Result |
| --- | --- |
| Contract read | Held, rev 1.2, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS read | Held, digest `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Language register read | Held, digest `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Fetch route | Added `blood-0.0.22-windows` to untracked `orchestration-devkit/routes.json`, digest `blake3:5c4f59ed40a25050d47d3fed151148dcf4b16a592c1e6fc4d7922fb5eeeb1fde` |
| Fetch claim file | `probes/T-RUAN-0054/fetch-claim.txt`, digest `blake3:c3cc3d2e957c26121ad4ac7fe68c00e18e80c0415c2beba5414cf7f7c095cc0e` |
| Fetch call | Held, archive saved and unpacked |
| Version call | Held, output `blood 0.0.22 (#bf91a928, store vintage #97d9c993)` |
| Build call | Refused `run-failed`, exit `1`, missing `clang.exe` |
| Debian read attempt one | Refused `debian-transport-failed`, `ssh: connect to host 192.168.0.15 port 22: Connection timed out` |
| Debian read attempt two | Refused `debian-transport-failed`, same timeout |
| Lifestream attempt one | Refused `lifestream-not-answering`, `192.168.0.2:8842` connection refused |
| Lifestream attempt two | Refused `lifestream-not-answering`, same refusal |
| Host tool check | `where.exe` found no `blood`, `clang`, `lld-link` or `pwsh`. Found `powershell`, `git`, `curl` and `tar`. |
| VS Community check | `vsdevcmd.bat` and `vcvars64.bat` exist. `clang.exe` absent under VS, LLVM, Scoop and Git paths. |
| Rust door and office marker | Read only, left untouched. |
| Conversion of family code | None. |

## Nine: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.

## Ten: sparse worktree exclusions

The office checkout exceeds free space on `F:`. The worktree uses door `--use` and `--exclude` flags.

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
