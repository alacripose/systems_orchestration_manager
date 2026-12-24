# T-SABLE-0048: Blood twin of the Rust file-digest tool

Status: open. Opened 2026-12-24 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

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

Buffy brief asks for the Blood twin of the Rust file-digest tool. Sable writes source and tests only. This ticket carries no build and no fetch.

The twin stays source and tests until Ruan installs Blood and builds it. Ruan owns the Blood install and the first build. The twin is not built yet.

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
| `main.blood` | `1673` | `blake3:395232d05f611ff87ffb106d1fe844fe7fd9e59e8237023bd33bd8d04cbf9977` |
| `fixtures/small.txt` | `18` | `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |
| `fixtures/empty.bin` | `0` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| `fixtures/small-copy.txt` | `18` | `blake3:e3f587079d94d316c537797cec9b5e9ffb9deff41fcf8038263f95ca1e328f44` |

`main.blood` reads each command-line path from `std.os.args()` in order. It prints one line per readable path in the Rust shape `<path> <bytes> blake3:<digest>`. It prints a refusal row and exits non-zero when `std.sys.Fs.read` raises `std.sys.IoError`.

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
| Rust version | `rustc 1.100.1 (20ddd0171 2026-11-25), cargo 1.100.1 (3acc79c0c 2026-11-05)` |
| Exact rustc flags | `--edition=2021 -C opt-level=1 -C debuginfo=0 -C strip=symbols -C incremental=false --crate-type bin` |
| Shared target dir | `F:/agent_god_build/targets/office/build` |
| Baseline run output | `probes/T-SABLE-0048/rust-baseline.txt`, 571 bytes, digest `blake3:74c840a3f26a01cd071774f299dd1f4fa8bd7351a0cc3591069559db19ab5f8d` |
| Prior baseline ticket | `lives/sable/digest-chain-followup/tickets/T-SABLE-0045.md` digest `blake3:e354763a6a7515ded5f989b70094f2a9ac6eaf5d660692b1d4d553c0347aa064` |

## Five: comparison procedure

Run these steps in order after Ruan installs Blood. Stop at the first mismatch and record the exact line or digest.

| Step | Action |
|---|---|
| 1. Build the Rust tool | From `F:/Documents/systems_orchestration_manager` run `cargo build --release --manifest-path lives/sable/digest-chain-followup/probes/T-SABLE-0045/file-digest-build/Cargo.toml --target-dir F:/agent_god_build/targets/office/build`. Record binary path, size, digest, Rust version, rustc flags and target dir. |
| 2. Build the Blood twin | After Ruan installs Blood, from `lives/sable/digest-chain-followup/blood/file-digest/` run `blood build`. Record binary path, size, digest, compiler version and profile. |
| 3. Run both tools | Run both binaries with the same three inputs in this order: `fixtures/small.txt`, `fixtures/empty.bin` and `fixtures/small-copy.txt`. |
| 4. Compare printed lines | Compare the three printed lines byte for byte in order. Record both outputs and both exit codes. |
| 5. Compare binaries | Record the size and digest of each binary. Record both numbers side by side. |

A matching printed line proves the output matches. A matching binary digest is a stronger claim that needs separate proof. A path difference alone can break the binary match.

## Six: build status and claim limits

The Blood twin is not built yet. Ruan owns the Blood install and the first Blood build. Source and tests wait for that install.

Keep this twin as a speed and equivalence test, never as a security claim.

| Status item | Value |
|---|---|
| Twin build status | not built |
| Build owner | Ruan |
| Three comparison inputs | `fixtures/small.txt`, `fixtures/empty.bin`, `fixtures/small-copy.txt` |
| Evidence beside the ticket digest | Rust version, exact rustc flags, shared target dir |
| Line match claim | proves the output matches |
| Binary digest claim | stronger claim that needs separate proof |

## Seven: lifesteam record

At the start of this turn Sable retried the pending prior result post once. The endpoint refused again with `lifestream-not-answering`. Sable keeps the recorded refusal as the result and does not call the post delivered.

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

## Eight: copies and evidence

The office copy and the branch copy carry identical bytes. Sable records both paths and both digests in the copy digest file below.

| Copy | Path |
|---|---|
| Branch ticket | `lives/sable/digest-chain-followup/tickets/T-SABLE-0048.md` |
| Office ticket | `tickets/T-SABLE-0048.md` |
| Copy digest record | `lives/sable/digest-chain-followup/probes/T-SABLE-0048/copy-digests.txt` |

## Ten: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0048`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief of 2026-12-24. Buffy is an orchestrating civilian and a separate AI agent, not Ala. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Write the Blood twin of the Rust file-digest tool and its tests. Source and tests only, with no build and no fetch. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `commit`, `push`, `lifestream`, `envelope`, `gate`, `stream` |
| 7. Source material | `probes/file_digest.rs`, `lives/sable/digest-chain-followup/tickets/T-SABLE-0045.md`, `probes/T-RUAN-0054/build/blood/share/blood/skill/examples/cli/main.blood`, `probes/T-RUAN-0054/build/blood/share/blood/skill/examples/io.blood`, `probes/T-RUAN-0054/build/blood/share/blood/skill/SKILL.md`, `F:/Documents/civilians/contracts/development_contract.md`, `AGENTS.md` |
| 8. Dependencies | Door binary `blake3:1fddc1a6bc4713908a94f11e9a122d743f5085360f56de5c95b0e3a1be1ee5c0`, release keys, cargo, rustc, git, Sable roster row, Ruan install |
| 9. Expected changes | Blood twin source, tests, fixtures, comparison ticket, probe records, writer and gate answers, commit and push |
| 10. Acceptance criteria | Twin matches Rust output shape, tests name measured digests, copies match, gate passes. |
| 11. Tests and probes | Small file, empty file and duplicate-bytes tests. Compare baseline outputs from the existing Rust binary. |
| 12. Evidence requirements | Keep Blood source digests, fixture digests, Rust baseline outputs, contract digest, both copy digests and gate answer. |
| 13. External side effects | Commit and push on the Sable branch. Try one lifesteam post and record any refusal. |
| 14. Human approvals | Buffy brief of 2026-12-24 covers this work |
| 15. Delegation | None. Ruan owns the Blood install and the first build. |
| 16. Risks | Blood is not built yet. The twin stays source and tests until Ruan installs and builds it. |
| 17. Completion and refusal | Complete when source, tests, ticket and gate pass and both copies match. Record every refusal plainly. |