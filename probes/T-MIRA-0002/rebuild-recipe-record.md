# T-MIRA-0002 - committed wasm digest and rebuild recipe record

Reader-open record for piece `T-MIRA-0002`, written by Mira (she/her), on branch `mira/blockout-renderer-record` built on commit `8201987`. It answers one question: what digest belongs to the committed `public/civilians_core.wasm` in `F:/Documents/civilians`, and what recipe would let a verifier rebuild it?

**Attribution is unverified.** No turn read ties the four blockout commits `6a7502c`, `3dd18c0`, `9f438e1`, `243d822` in `F:/Documents/civilians` to thread `8b49385a-72f7-48ed-85df-4c7ffc1d5e8b`. Nothing here asserts otherwise.

## One line for the next reader

Commit `243d822` (blob introduced at `9f438e1`), `public/civilians_core.wasm` git blob `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`, **87036 bytes**, BLAKE3 **unknown**; one command that would prove or disprove a rebuild in a checkout at `243d822` after `cargo build --release --locked --target wasm32-unknown-unknown --manifest-path core/Cargo.toml` is `git hash-object core/target/wasm32-unknown-unknown/release/civilians_core.wasm`, which must print `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`.

## Subject and space

- Door `git rev-parse 9f438e1:public/civilians_core.wasm 243d822:public/civilians_core.wasm` through `run --program git --ticket T-MIRA-0002@civilians` printed `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` twice. Door `git cat-file -s d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` printed `87036`. Both commits share the blob.
- The on-disk `F:/Documents/civilians/public/civilians_core.wasm` is a later 176423-byte file, BLAKE3 `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4` (door `read` and `hash`); `core/target/wasm32-unknown-unknown/release/civilians_core.wasm` and `dist/civilians_core.wasm` carry the same later digest. None of them is the committed blob.
- **Space first, through the door:** `run --program lives/ruan/build/diskfree/target/release/diskfree.exe --ticket T-MIRA-0002` printed `path=F:/ available_to_caller_bytes=248102912 total_bytes=249304182784 total_free_bytes=248102912` at the start of the turn. After the failed binary capture and the temporary ticket writes/removal it read `path=F:/ available_to_caller_bytes=240967680 total_bytes=249304182784 total_free_bytes=240967680`.

## The committed digest: `unknown`, and the two refused routes

**Route A - raw blob through the door, refused as binary transport.**

Command: `run --program git --ticket T-MIRA-0002@civilians --capture-to lives/mira/blockout-renderer-record/probes/T-MIRA-0002/_scratch/raw-blob.bin -- -C F:/Documents/civilians cat-file blob d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`.

Answer: `held: true`, `exit: 0`, `hint: "stdout returned whole: returned 87036 of 87036 bytes"`, but the capture was **105022 bytes** with `digest: blake3:5c346272e2d44a0f4cd8dcd4ddb27596c762eae4f517e52af3fcc018e9490b0e`. Door `hash` of that capture printed `blake3:5c346272e2d44a0f4cd8dcd4ddb27596c762eae4f517e52af3fcc018e9490b0e`. The extra bytes are UTF-8 replacement bytes from the door's text decode of binary stdout. It is not the committed blob, so it is not the committed digest. No binary-safe door read route was found.

**Route B - sparse checkout at `9f438e1`, refused.**

- Door `run --program git ... -C F:/Documents/civilians worktree list` returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git worktree can write; the door runs read-only git subcommands"`. `sparse-checkout list` returned the same refusal with `"git sparse-checkout can write; the door runs read-only git subcommands"`; `archive` returned `"git archive can write; the door runs read-only git subcommands"`.
- Door `worktree --add F:/Documents/systems_orchestration_manager/lives/mira/civ-9f438e1 --branch probe-9f438e1 --base 9f438e1 --ticket T-MIRA-0002-rebuild-recipe@civilians` from the office root returned `held: false`, `refusal: "worktree-add-failed"`, detail `"fatal: invalid reference: 9f438e1"`: the door's `worktree` route uses the office repository, which does not hold the Civilians commit.
- With `DEVKIT_ROOT=F:/Documents/civilians` and a temporary door-written ticket `F:/Documents/civilians/tickets/T-MIRA-0002-rebuild-recipe.md`, door `worktree --add F:/Documents/civilians/lives/mira/probe-9f438e1 --use 9f438e1 ... --exclude ...` returned `held: false`, `refusal: "drift-marker-absent"`, detail `"F:/Documents/civilians\\devkit-marker.json: The system cannot find the file specified. (os error 2)"`. No worktree directory was created (`lives/mira` is absent).
- The temporary ticket was written through door `prove-write` (`held: true`, 8107 bytes, digest `blake3:4376a02da9f5963510ef39ef1ba59a0524bf39c3f6cd2a2daa124f82ec97cce1`, two signers) and removed through door `remove` with a two-key envelope (`held: true`, `bytes: 8107`, `digest: blake3:4376a02da9f5963510ef39ef1ba59a0524bf39c3f6cd2a2daa124f82ec97cce1`, `signers: 2`, `refusal: null`). `git status --short -- tickets/T-MIRA-0002-rebuild-recipe.md lives/mira` is empty after the removal.

**Missing route named:** a door route that materializes a git blob or a sparse checkout of `F:/Documents/civilians` at `9f438e1` byte-exact (a binary-safe `run` capture, or a `worktree` route with a drift marker in the subject repository), followed by door `hash` of the 87036 bytes. Until such a route exists or space allows a build, the committed BLAKE3 stays `unknown`; the blob id `d9c0611f...` and size 87036 bytes identify the bytes exactly.

## The rebuild recipe, in one place

Run in a checkout of `F:/Documents/civilians` at commit `243d822` (or `9f438e1`; same wasm blob) with enough free space:

1. Put the toolchain pin in place (proposal below): `rust-toolchain.toml` with `channel = "1.100.1"` and `targets = ["wasm32-unknown-unknown"]`.
2. Build: `cargo build --release --locked --target wasm32-unknown-unknown --manifest-path core/Cargo.toml`. Committed `core/Cargo.lock` (version 4) lists only `civilians-core 0.1.0`; zero external crates. `--locked` refuses a lockfile change.
3. Copy: `cp core/target/wasm32-unknown-unknown/release/civilians_core.wasm public/civilians_core.wasm` (the committed `tools/build-wasm.mjs:34` copy step; its build call is at `:23-27`, target `wasm32-unknown-unknown` at `:14`; committed release profile `opt-level="z"`, `lto=true`, `codegen-units=1`, `panic="abort"` in `core/Cargo.toml`).
4. Compare: `git hash-object core/target/wasm32-unknown-unknown/release/civilians_core.wasm` must print `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`; `cmp` against `git cat-file blob d9c0611f...` checks byte equality; when settled, `blake3 public/civilians_core.wasm` must equal the committed digest.

**Not run, and why:** no wasm build was run (owner forbids rebuild here); `F:` reported `available_to_caller_bytes=248102912` at the start (236 MB); no exact Rust toolchain is committed in the piece, only a proposal; and the committed BLAKE3 is unknown. The recipe is complete enough to follow and the comparison command is exact; the comparison itself has not been executed.

## Toolchain record and pin proposal

Quoted through the door:

- `run --program build/rustc.exe --ticket T-MIRA-0002-rebuild-recipe@systems_orchestration_manager -- -vV` (`held: true`, exit 0):
  ```
  rustc 1.100.1 (20ddd0171 2026-11-25)
  binary: rustc
  commit-hash: 20ddd01716a87c0fcf06ae4752d85a4abc15bcdf
  commit-date: 2026-11-25
  host: x86_64-pc-windows-msvc
  release: 1.100.1
  LLVM version: 23.1.5
  ```
- `run --program cargo --ticket T-MIRA-0002 -- -V` (`held: true`, exit 0): `cargo 1.100.1 (3acc79c0c 2026-11-05)`. The declared `build/cargo.exe` printed the same.
- `run --program rustc --ticket T-MIRA-0002 -- -vV` was refused: `held: false`, `refusal: "run-script-program-refused"`, detail `rustc is none of: an inspector (["git", "git.exe", "sha256sum", "sha256sum.exe", "where", "where.exe", "cargo", "cargo.exe"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office`. The declared `build/rustc.exe` answer above was used.
- `run --program rustup ... target list --installed` was refused with `run-script-program-refused`, so the installed target list is not claimed.

What a pinned channel would have to match: exact release `1.100.1`, commit `20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`, date `2026-11-25`, host `x86_64-pc-windows-msvc`, LLVM `23.1.5`, plus the `wasm32-unknown-unknown` target. Proposal only, no `rust-toolchain.toml` is written in this piece:

```toml
[toolchain]
channel = "1.100.1"
targets = ["wasm32-unknown-unknown"]
```

## `?shot=corridor` row

One line: commit `cd0cf8d848bcfdfe020a75b8f2b4f4c7170ce89a` ("Give each space its own air and its own light, and the thing a limb") moved `?shot=corridor` from `[0.0, 0.0, 2.6]` yaw 0 pitch 0 to `[0.0, 0.0, -3.4]` yaw 0 pitch 0.02; the two shots are now `corridor` (new pose, `src/main.ts:148`) and `corridor-door` (old pose at z 2.6, `src/main.ts:151`). Read in the current file through the door (`src/main.ts:145-151` carries the comment and both pose rows).

## Checks that ran, checks refused, and cleanup

- Ran through the door: `hash`; `read`; `list`; `run` git (`rev-parse`, `cat-file -s`, `cat-file blob`, `show`, `status`, `ls-files`, `log`, `ls-remote`); `run` `diskfree.exe`; `run` `build/rustc.exe`, `cargo`, `build/cargo.exe`; `prove-write`; `remove`; `envelope sign`; `worktree`; `lifestream` (see below).
- Refused and quoted: git write subcommands (`run-script-subcommand-refused`), the office-root worktree add for a Civilians commit (`worktree-add-failed`), the `DEVKIT_ROOT=F:/Documents/civilians` worktree add (`drift-marker-absent`), `rustc`/`rustup` by bare name (`run-script-program-refused`).
- `lifestream --say ... --as mira --ticket T-MIRA-0002` returned `held: false`, `refusal: "lifestream-not-answering"`, detail `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`. Work continued through the door only.
- Prose writers from `F:/Documents/prose-fundamentals/tools` were not run: they are Python tools and the door refuses Python execution by name; the pinned prose gate was not run. This record and ticket were written directly, as in T-MIRA-0001.
- No wasm build, no `npm install`, no server, no screenshot rerun, no Debian act (Debian does not bear on this question), no Codex or Claude Code. `F:/Documents/civilians` has no tracked change: the temporary ticket was removed and `git status` for it and `lives/mira` is empty.
- Delivery worktree `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record` removal through door `worktree --remove` happens after the branch push; its answer and space before and after are quoted in the handback.

## Ticket and branch

- Ticket: `tickets/T-MIRA-0002-rebuild-recipe.md` (own path; `tickets/T-MIRA-0002.md` in the office root is another piece's untracked ticket and was not touched).
- Record: `probes/T-MIRA-0002/rebuild-recipe-record.md`.
- Branch: `mira/blockout-renderer-record`, based on `8201987` (T-MIRA-0001), never `main`.
