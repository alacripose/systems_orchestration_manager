# T-RUAN-0054 Blood toolchain record

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0054` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0054-blood-toolchain` |
| Worktree | `lives/ruan/t-ruan-0054-blood-toolchain` |
| Date | `2026-12-24` |
| Ticket digest | `blake3:4d0204223e069f32a550db8dd2393311cf76bd85b5795dcf281af8e371b0db6a` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |

## One: outcome

Blood 0.0.22 runs on DESKTOP-1PSLSA3. The native build stops before emit. The host lacks `clang.exe` and `lld-link.exe`.

The door cannot reach the Debian host. The lifestream transport refuses connection. No family code or Rust door changed.

## Two: measured values

| Item | Value |
| --- | --- |
| Blood version | `blood 0.0.22 (#bf91a928, store vintage #97d9c993)` |
| Fetch URL | `https://github.com/anomalyco/blood/releases/download/v0.0.22/blood-0.0.22-windows-x86_64.zip` |
| Archive path | `probes/T-RUAN-0054/build/blood/blood-0.0.22-windows-x86_64.zip` |
| Archive bytes | `119121645` |
| Archive SHA-256 | `52292dd17861f8f33edab7b8f395e52487d184c5da01c6e2392d2cb2132cfbff` |
| Archive BLAKE3 | `blake3:c5367364996ce27770d94aad423380ebeffb76ecb1d8d41f99b8f985a06f0d73` |
| Binary path | `probes/T-RUAN-0054/build/blood/bin/blood.exe` |
| Binary bytes | `50477568` |
| Binary BLAKE3 | `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| Version call | Held through the door. stdout `blood 0.0.22 (#bf91a928, store vintage #97d9c993)` |
| Package probe | `probes/T-RUAN-0054/build/blood/package.blood` and `probes/T-RUAN-0054/build/blood/src/main.blood` |
| Compiler command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Compiler exit | Exit `1`, refusal `run-failed` |
| Compiler stderr digest | `blake3:6360e40e6339b8cb1e48b91b7996fc3d3e6c9443ddfd3e2ace8fc6176a72cc09` |
| Compiler stdout digest | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| Compiler stderr | `error: [lower] rejected emit: could not start clang.exe. hint: check that the compiler exists and is executable. Blood requires Clang 16+ and Windows SDK / MSVC libraries: install LLVM or Visual Studio Build Tools, put clang.exe on PATH, or set BLOOD_CC. (compiler identity)` |
| Output file | Absent. Door `hash` returned `REFUSED hash-unreadable`. |
| Probe target directory | `probes/T-RUAN-0054/build/target` |
| Probe target entries | `blood-db`, `home` and `linker-scratch` |
| Target listing digest | `blake3:770416e370f32b42cfaf96eac25cc3ccce66a89203e881e7b1a600c5159cc2ea` |
| Shared target directory | `F:/agent_god_build/targets/office` |
| Shared build directory | `F:/agent_god_build/targets/office/build` |
| Profile source | `.cargo/config.toml`, digest `blake3:5533e813e853097ac6f4fc915e63b719fd385cc1b27dfec209c7e4a7d03a0036` |
| Small build profile | `debug = false`, `incremental = false`, `strip = "symbols"`, package `debug = false` |
| Blood release | `build` defaults to release. |
| Blood symbols | Omit `--symbols` to keep symbols stripped. |
| Blood incremental | Blood has no incremental build flag. |
| Blood store | Store path under `--db` or `BLOOD_DB`. |
| Windows host | Blood binary runs. Native build stops at missing `clang.exe`. |
| PATH lookup | `where.exe` found no `blood`, `clang`, `lld-link` or `pwsh`. |
| PowerShell | Windows PowerShell 5.1 exists. |
| VS Community | `vsdevcmd.bat` and `vcvars64.bat` exist. |
| Debian read | Door `debian-read` returned `debian-transport-failed` twice. |
| Debian refusal detail | `ssh: connect to host 192.168.0.15 port 22: Connection timed out` |
| Debian requirements | Blood docs require Linux x86-64, glibc 2.27+, Clang 16+ and Haswell or Zen AVX2. |
| Linux archive | `blood-0.0.22-linux-x86_64.tar.gz`, SHA-256 `f2189452575967f00d754e8a9c67dc6a915f9d8e8110b65514dcf52547e20b7b` |
| Lifestream call | Two `lifestream` calls returned `lifestream-not-answering`. |
| Lifestream detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Writer | The family writer ran through the door with `--rewrite`. |
| Ticket gate | Pass. Zero findings. 274 prose strings. |
| Record gate | Pinned gate passes on this file with zero findings. |

## Three: meaning for dual machine use and lifestream collaboration

One door on both machines stays blocked today. The Blood binary runs on DESKTOP-1PSLSA3. Native build stops at missing `clang.exe`.

The door cannot reach the Debian host. No Debian build ran. The Debian host has no measurement yet.

Both hosts can share Blood v0.0.22 later. Blood publishes matching Windows and Linux archives. One door call can dispatch a build on each host.

Windows support stays experimental. Debian needs Clang 16+, glibc 2.27+ and an AVX2 CPU. Cross-compilation remains untested.

Lifestream collaboration stays blocked at the transport today. The Blood archive supplies no measured MCP or lifestream server. The door and devkit must carry collaboration.

The migration cannot assume dual-host builds yet. The migration cannot assume Blood supplies collaboration yet.

## Four: install steps first

Blood fetch succeeded and the binary runs. Builds still need the compiler install on this host. Do not convert family code or the live Rust door yet.

1. Install LLVM with Clang 16+ and `lld-link.exe` on DESKTOP-1PSLSA3. Use `winget install LLVM.LLVM` or a portable LLVM archive. Add LLVM `bin` to `PATH` or set `BLOOD_CC`.

2. Check the Visual Studio Community install for the C++ desktop workload. Check the Windows SDK too. PowerShell 7 stays optional because Windows PowerShell 5.1 exists.

3. Run `blood --version` from the package directory. Run the exact build command with the shared target directory. A successful run writes `hello.exe`.

4. Restore the door `ssh` path to Debian. Check `uname -m`, glibc version and AVX2 support. Install Clang 16+ and `lld`.

5. Fetch `blood-0.0.22-linux-x86_64.tar.gz` and verify the SHA hash above. Unpack it under a family path. Run the same build command with a Linux output path.

6. Write the dual-machine door and lifestream design ticket only after both builds pass.
