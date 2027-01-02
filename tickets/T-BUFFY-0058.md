# T-BUFFY-0058: remove F:/ala-cities-target after proving it is build output

Status: done. Author Wick. Buffy approved this removal on 2026-12-30 with one condition: measure that the folder is build output and not a source tree, and record the Cargo manifest and source paths and digests for the rebuild path before deletion.

| Field | Value |
|---|---|
| Branch | `wick/ala-cities-0058` |
| Worktree | `lives/wick/ala-cities-0058` |
| Opened | `2026-12-30` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick |

## 1. Approval and limits

- Buffy: "Yes, remove `F:/ala-cities-target`, with a new ticket, on one condition: before you delete it, measure that it is a build output and not a source tree. Check that a Cargo manifest and source for that project exist elsewhere, and write their paths and digests into the ticket."
- Do not remove `F:/agent_god_build/civ_world` (Ala did not approve it). It stays; confirmed present after this work.
- If the folder held more than target output, leave the rest and take only the target folder. The check found only target output, so the whole folder was target output.

## 2. What F:/ala-cities-target was (measured before deletion)

Top level held five folders, each a Cargo target directory for the `ala-cities` package (each holds `CACHEDIR.TAG`, `debug/`, `tmp/` (empty), and four also hold `.rustc_info.json`):

| Path | Logical size | Files |
|---|---|---|
| `F:/ala-cities-target/task-11` | 7533.9 MB | 4478 |
| `F:/ala-cities-target/task-11-review` | 7541 MB | 4594 |
| `F:/ala-cities-target/task-11-round2` | 7624 MB | 4668 |
| `F:/ala-cities-target/task-11-round3` | 7462.1 MB | 4500 |
| `F:/ala-cities-target/task-11-round3-review` | 3937.9 MB | 1679 |
| **Total** | **34098.9 MB (33.30 GiB)** | **19919** |

Walk of all five folders for source-like names (`*.rs`, `Cargo.toml`, `Cargo.lock`, `.git`, `src`, `*.rs.bk`, `*.md`):
- `Cargo.toml`: 0. `Cargo.lock`: 0. `.git`: 0. `src` folder: 0. `*.md`: 0.
- `*.rs`: 30 files, all under `debug/build/<crate>/out/`, generated bindings by build scripts (for example `glutin_wgl_sys-*/out/wgl_bindings.rs`, `khronos_api-*/out/webgl_exts.rs`, `serde-*/out/private.rs`, `thiserror-*/out/private.rs`). None are project source.
- Each `debug/` top level holds only Cargo outputs: binaries `ala-cities.exe`, `ala-cities-target.exe`, `agent-ledger.exe`, `asset-builder.exe`, `asset-generator-bench.exe`, `founding-day-probe.exe`, `verify.exe`, `pick.exe`, their `.pdb` files, and `build/`, `deps/`, `examples/`, `incremental.kache-auto`.
- `CACHEDIR.TAG` reads "This file is a cache directory tag created by cargo."
- Dep-info inside the target (`debug/deps/ala_cities-0ca675de99a72499.d`) lists the source files of package `ala-cities` and shows the original build source root was `C:\Users\ala\ala-cities\src\` (for example `src\lib.rs`, `src\agency\action.rs`, `src\agentledger.rs`, `src\world\projection.rs`). `C:/Users/ala/ala-cities` today holds only `target/`; the source is not there.

Result: **the folder was Cargo build output only, not a source tree.** No non-target content was found.

## 3. Cargo manifest and source that exist elsewhere (rebuild path)

Original package: `ala-cities`, version `0.1.0`.

### A. Local source copy: `F:/shploingus-game/references/Docs-A/ala-cities`

It holds `Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml` and `src/`, and its `src/lib.rs`, `src/agency/*`, `src/agentledger.rs`, `src/world/projection.rs`, `src/render.rs`, `src/session.rs` match the dep-info file list of the target. Its `.git` has origin `https://github.com/alacripose/ala-cities.git`, HEAD `3f5a4dfb761af3a5ce2ee86e04765a73dc97285a` (2026-09-25T22:00:03-06:00, message "docs(ledger): diffusion is the core package, Shploingus is all Rust"). `git status --porcelain` in that copy shows 2 untracked items only (`?? HANDOFF-shploingus-slice1.md`, `?? tmp/`); no tracked file is changed.

Digests (blake3 from `devkit-example hash`, plus sha256):

| File | blake3 | sha256 |
|---|---|---|
| `Cargo.toml` | `blake3:3433f91a2a1ea942cb1be566945dfd300cace888f3a43445881ca01e823bedf8` | `267d81a0db656ba7fc7e0be870f0c8827370b318ce1d4121e74203a5852391e1` |
| `Cargo.lock` | `blake3:4df4a183c99747a943f0fa63e984e1dee3dbab71bc23fc106ae78c82efc8d4e6` | `38e49d771cecca439035e10a70b2c8fb75b5eaf69615c6b54ccbef09255e80b1` |
| `rust-toolchain.toml` | `blake3:9456e7ac2299025214ff2de279a270c6b41af6a23cdaeeae8d1409e121fa236d` | not taken |
| `src/lib.rs` | `blake3:e1e63d5ff007982504bf1dedac618f72ec8f3c562b92fd246548822f480aa893` | `cc40dbf810f419ba499bd5fd9ad1cba566f27845d15c382488a7545bc9088048` |
| `src/main.rs` | `blake3:15ab8a7308837d6eb37504f12501dd5e16a966d0626f2417ec4c3dca16740d6c` | not taken |
| `src/bin/ala-cities-target.rs` | `blake3:7bc907ee341dddc8b5381481cfd62eb971e41caf6cef8c2062a101d2eff38394` | not taken |
| `src/bin/agent.rs` | `blake3:8d2caf13c3fedb60ea9dbc87acf907729bee06a14fd35dae725df0df56f26579` | not taken |

### B. Public GitHub repository: `https://github.com/alacripose/ala-cities`

- Visibility PUBLIC, default branch `main`, pushed at 2026-09-24T05:33:08Z.
- `main` commit `72a2f96ae26caae444e42b0ebac7cd5d40b6d246`; branch `design-package-cli` at `374477a52bf6ea75233ad74967bd8cecf62140cf`.
- `Cargo.toml` on `main` (git blob sha1 `8bebef78e2ed35542633b1b265ab78e91bc239ec`, 2519 bytes) differs from the local copy (which is 2828 bytes and one day newer than the build), so the local copy and the repository are two versions of the same package; both are source for `ala-cities`.

### C. Rebuild recipe

1. Use `F:/shploingus-game/references/Docs-A/ala-cities` (or clone `https://github.com/alacripose/ala-cities.git`).
2. Run `cargo build` in that folder, with `CARGO_TARGET_DIR` set to a chosen target folder (for example `F:/ala-cities-target`). This recreates the binaries listed above (`ala-cities.exe`, `ala-cities-target.exe`, `agent-ledger.exe`, `asset-builder.exe`, `asset-generator-bench.exe`, `founding-day-probe.exe`, `verify.exe`, `pick.exe`).
3. Build timestamps: the removed targets were built 2026-09-24 14:38 to 17:14; the local source copy is dated 2026-09-25. A rebuild uses the current source copy.

## 4. Removal and measured free space

Removal was a direct delete of `F:/ala-cities-target` (not the Recycle Bin). Command `rm -rf`, exit 0. Readback: `ls -ld /f/ala-cities-target` returns "No such file or directory".

| Check | Time (UTC) | Free bytes | df -h |
|---|---|---|---|
| Before | 2026-12-30T14:10:34Z | 1,963,114,496 | 1.9G free, 231G used, 100% |
| After | 2026-12-30T14:11:17Z | 15,311,478,784 | 15G free, 218G used, 94% |

- Free rise: **13,348,364,288 bytes = 12.43 GiB**.
- Logical size measured before removal: 34,098.9 MB (33.30 GiB). The free rise is lower than the logical size, the same gap Perrin recorded for target trees (shared or block-rounded files; no cause measured here).
- Goal: free space is now **15 GiB, safely above about 10 GB**.

## 5. Not touched

- `F:/agent_god_build/civ_world` (9.71 GB): left in place, confirmed present.
- `F:/ala-cities-temp` (September test saves): left in place.
- No worktree, branch, ticket, probe record or log was deleted.
- Other September folders (`astro`, `cache`, `exports`, `browser_profiles`, `shploingus-msvc-probe`): left.

## 6. Worktrees under lives/ that are merged into main and clean (report only, nothing deleted)

Measured against `main` at `701165a4d9fe0d566bded86ea2a2b96cb1ffa907` with `git merge-base --is-ancestor` and `git status --porcelain` on 2026-12-30. Clean means the tree has no changes and no untracked files.

| Worktree | Branch | Merged into main | Tree |
|---|---|---|---|
| `lives/ruan/t-ruan-0057-llvm-install` | `ruan/t-ruan-0057-llvm-install` | yes | clean |
| `lives/sable/gitleaks-triage` | `sable/gitleaks-triage` | yes | clean |
| `lives/wick/buffy-route-signed-merge` | `wick/buffy-route-signed-merge` | yes | clean |
| `lives/wick/chat-read` | `wick/chat-read` | yes | clean |

Not counted as stale: `lives/wick/ala-cities-0058` (branch `wick/ala-cities-0058`) is merged only because it was cut from `main` minutes earlier and has no commit yet; it is the working branch for this ticket.

Counts from the scan (51 registered worktrees):
- merged and clean: 4 (excluding the new working branch).
- merged but not clean: 9, including the root worktree `F:/Documents/systems_orchestration_manager` (branch `wick/buffy-som-public-cleanup`, 5223 changes) and others with untracked or changed files.
- not merged, clean: 23.
- detached or main: 3 (`lives/perrin/worktrees/T-PERRIN-0016`, `lives/sable/door-commons-row`, `lives/wick/door-main`).

None of the 51 worktrees was deleted or changed.

## 7. Outcome

- Branch `wick/ala-cities-0058`, one commit by Wick with `T-BUFFY-0058` in the message. Not pushed. Main untouched.
- `F:/ala-cities-target` removed; 15 GiB free on F:. Ticket T-BUFFY-0057's PR #194 holds the earlier 0.69 GiB cleanup.
