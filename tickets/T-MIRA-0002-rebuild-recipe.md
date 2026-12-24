# T-MIRA-0002-rebuild-recipe - committed wasm digest and the recipe a verifier needs

Status: open. Mira delivers the reader-open record `probes/T-MIRA-0002/rebuild-recipe-record.md` on branch `mira/blockout-renderer-record`, built on commit `8201987`. This ticket uses its own path `tickets/T-MIRA-0002-rebuild-recipe.md` because `tickets/T-MIRA-0002.md` in the office root already belongs to another piece (bridge application); no tracked or untracked file is swapped to satisfy a gate.

Attribution: no turn read ties the four blockout commits `6a7502c`, `3dd18c0`, `9f438e1`, `243d822` in `F:/Documents/civilians` to thread `8b49385a-72f7-48ed-85df-4c7ffc1d5e8b`. That attribution stays **unverified**.

**One line for the next reader:** commit `9f438e1` (same blob at `243d822`), `public/civilians_core.wasm` git blob `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`, 87036 bytes, BLAKE3 **unknown** after both permitted routes refused; the one command that would prove or disprove a rebuild is `git hash-object core/target/wasm32-unknown-unknown/release/civilians_core.wasm` in a checkout at `243d822` after `cargo build --release --locked --target wasm32-unknown-unknown --manifest-path core/Cargo.toml`, which must print `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-MIRA-0002-rebuild-recipe`, `F:/Documents/systems_orchestration_manager`, subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy, orchestrating civilian, message of 2026-12-22 (owner_verbatim in the handback): settle the committed `public/civilians_core.wasm` digest by the raw blob or a small sparse checkout at `9f438e1`; write the rebuild recipe in one place; record the host toolchain and a pin proposal; remove the sparse worktree through the door and quote space before and after; deliver `probes/T-MIRA-0002/rebuild-recipe-record.md` on branch `mira/blockout-renderer-record`, committed as `Mira <mira@family>` and pushed |
| 3. Governing clause | development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, clauses 17, 19, 20, 44, 45; office `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`; worktree `AGENTS.md` digest `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4`; `F:/Documents/civilians/AGENTS.md` digest `blake3:0bf6684ec7c20e27af0d04249f50e1f85b81b01aa2bbd9c94d50930527ccc361` |
| 4. Exact objective | Settle the BLAKE3 digest of committed `public/civilians_core.wasm` at `9f438e1` (and confirm whether `243d822` differs); write the exact rebuild recipe a stranger can follow; record host `rustc -vV` and `cargo -V` and the pin proposal; quote the one line (commit, digest, proof command); free the delivery worktree and quote space before and after |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/systems_orchestration_manager/probes/T-MIRA-0002`, `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record`, `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record/probes/T-MIRA-0002`, `F:/Documents/civilians`, `F:/Documents/civilians/tickets`, `F:/Documents/civilians/lives/mira/probe-9f438e1`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `run`, `prove-write`, `write`, `commit`, `push`, `worktree`, `remove`, `remove-tree`, `envelope`, `lifestream`, `drift` |
| 7. Source material | `F:/Documents/civilians/public/civilians_core.wasm`, `F:/Documents/civilians/core/Cargo.toml`, `F:/Documents/civilians/core/Cargo.lock`, `F:/Documents/civilians/tools/build-wasm.mjs`, `F:/Documents/civilians/README.md`, `F:/Documents/civilians/package.json`, `F:/Documents/civilians/src/main.ts`, `F:/Documents/civilians/tools/capture.mjs` |
| 8. Dependencies | door binary `orchestration-devkit/target/release/devkit-example.exe`; `keys/release-a.key`, `keys/release-b.key`; `lives/ruan/build/diskfree/target/release/diskfree.exe`; `build/rustc.exe` and `build/cargo.exe` (declared for `@systems_orchestration_manager`); git; `F:/Documents/civilians` git object store |
| 9. Expected changes | `tickets/T-MIRA-0002-rebuild-recipe.md` and `probes/T-MIRA-0002/rebuild-recipe-record.md` committed on branch `mira/blockout-renderer-record` only; temporary ticket in `F:/Documents/civilians/tickets/` created then removed through the door; no sparse checkout created because the door refused; delivery worktree `lives/mira/blockout-renderer-record` removed through the door after push; no change to `F:/Documents/civilians` tracked files; no change on `main` |
| 10. Acceptance criteria | A reader sees one commit, one blob, one digest or an honest `unknown` with the refused routes quoted, one recipe, and the exact command that would prove or disprove a rebuild; toolchain record quotes host `rustc -vV` and `cargo -V`; the pin is a proposal only; worktree removal answer and space before and after are quoted; commit and push answers quoted |
| 11. Tests and probes | door `run git cat-file blob` capture test; door sparse-checkout routes (`worktree --use 9f438e1`, `git worktree`, `git sparse-checkout`, `git archive`) all refused and quoted; door `run` of `build/rustc.exe -vV`, `cargo -V`, `build/cargo.exe -V`; door `lifestream` attempt; door diskfree space reads; no wasm build |
| 12. Evidence requirements | blob id and size at both commits; digest from the 87036-byte file or `unknown`; the failed binary capture size and digest; host toolchain strings; worktree route refusals; temp ticket removal answer; space before and after; commit hash and push answer |
| 13. External side effects | new files `tickets/T-MIRA-0002-rebuild-recipe.md` (office root and branch) and `probes/T-MIRA-0002/rebuild-recipe-record.md`; temporary untracked ticket `F:/Documents/civilians/tickets/T-MIRA-0002-rebuild-recipe.md` (removed through the door, gone from `git status`); one commit and push to `origin` branch `mira/blockout-renderer-record`; removal of delivery worktree `lives/mira/blockout-renderer-record`; no force push, no main, no rebuild |
| 14. Required human approvals | Buffy's message of 2026-12-22 carries the owner instruction; no other human approval is requested or assumed |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | committed BLAKE3 is `unknown` because the door's binary read is UTF-8 lossy and the sparse checkout route refused; exact rebuild has not been run (space and no pinned toolchain); the digest proves the committed bytes only; attribution stays unverified; the delivery worktree removal happens after the push and is quoted in the handback |
| 17. Completion and refusal conditions | complete when the digest result, recipe, toolchain and corridor row are recorded, files are committed as `Mira <mira@family>` on `mira/blockout-renderer-record`, pushed, and the delivery worktree is removed and quoted; refuse any wasm build, any main-branch commit or push, any swap of an existing ticket file, any route past a door refusal |

## Settled digest and the two routes

- Committed path `public/civilians_core.wasm` at `9f438e1` and at `243d822`: git blob `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`, **87036 bytes**. Door `git rev-parse 9f438e1:public/civilians_core.wasm 243d822:public/civilians_core.wasm` printed the same blob twice; door `git cat-file -s d9c0611f...` printed `87036`. The two commits share the blob, so there is one digest to settle.
- The file on disk at `F:/Documents/civilians/public/civilians_core.wasm` is a later 176423-byte file, BLAKE3 `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4` (door `read`, `hash`); `core/target/wasm32-unknown-unknown/release/civilians_core.wasm` and `dist/civilians_core.wasm` hold the same later digest. None is the committed bytes.
- **Committed BLAKE3: `unknown`.**
- **Route A, raw blob through the door, refused as binary transport.** Door `run --program git --ticket T-MIRA-0002@civilians --capture-to lives/mira/blockout-renderer-record/probes/T-MIRA-0002/_scratch/raw-blob.bin -- -C F:/Documents/civilians cat-file blob d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` returned `held: true`, `exit: 0`, `hint: "stdout returned whole: returned 87036 of 87036 bytes"`, yet the capture was **105022 bytes** with digest `blake3:5c346272e2d44a0f4cd8dcd4ddb27596c762eae4f517e52af3fcc018e9490b0e`; door `hash` of the capture printed the same `5c346272...`. The extra bytes are UTF-8 replacement bytes from the door's text decode of binary stdout. So this is not the committed blob. No binary-safe door read route was found.
- **Route B, sparse checkout at `9f438e1`, refused.** Door `run --program git ... worktree list`, `sparse-checkout list` and `archive` each returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git worktree can write; the door runs read-only git subcommands"` (same wording for `sparse-checkout` and `archive`). Door `worktree --add ... --base 9f438e1 --ticket T-MIRA-0002-rebuild-recipe@civilians` from the office root returned `held: false`, `refusal: "worktree-add-failed"`, detail `"fatal: invalid reference: 9f438e1"` because the door's `worktree` route uses the office repository, which does not hold the Civilians commit. With `DEVKIT_ROOT=F:/Documents/civilians` and a temporary door-written ticket `F:/Documents/civilians/tickets/T-MIRA-0002-rebuild-recipe.md`, door `worktree --add F:/Documents/civilians/lives/mira/probe-9f438e1 --use 9f438e1 ...` returned `held: false`, `refusal: "drift-marker-absent"`, detail `"F:/Documents/civilians\\devkit-marker.json: The system cannot find the file specified. (os error 2)"`. No worktree directory was created (`lives/mira` is absent). The temporary ticket was removed through door `remove` with a two-key proof (`held: true`, `bytes: 8107`, `digest: blake3:4376a02da9f5963510ef39ef1ba59a0524bf39c3f6cd2a2daa124f82ec97cce1`, signers 2), and `git status --short -- tickets/T-MIRA-0002-rebuild-recipe.md lives/mira` is empty.
- **Missing route named:** a door route that can materialize a git blob or a sparse checkout of `F:/Documents/civilians` at `9f438e1` byte-exact (a binary-safe `run` capture, or a `worktree` route with a drift marker in the subject repository), then door `hash` of those 87036 bytes.

## The rebuild recipe, in one place

Exact steps a stranger can follow in a checkout of `F:/Documents/civilians`:

1. Check out commit `243d822` (or `9f438e1`; both carry the same `public/civilians_core.wasm` blob `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`) into a folder with free space.
2. Use an exact Rust toolchain: proposed `rust-toolchain.toml` with `channel = "1.100.1"` and `targets = ["wasm32-unknown-unknown"]` (see toolchain record below). The file is a proposal only and is not written in this piece.
3. Build: `cargo build --release --locked --target wasm32-unknown-unknown --manifest-path core/Cargo.toml`. `core/Cargo.lock` is committed (version 4) and lists only `civilians-core 0.1.0` (zero external crates); `--locked` refuses any lock change.
4. Copy: `cp core/target/wasm32-unknown-unknown/release/civilians_core.wasm public/civilians_core.wasm` (this is what `tools/build-wasm.mjs:34` does after its own cargo call at `:23-27`).
5. Compare: `git hash-object core/target/wasm32-unknown-unknown/release/civilians_core.wasm` must print `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`; byte equality can also be checked with `cmp` against `git cat-file blob d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`. When the BLAKE3 is settled, `blake3 public/civilians_core.wasm` must equal that digest.

**The comparison has not been run.** No wasm build was run. Space on `F:` was `available_to_caller_bytes=248102912` at the start of this turn (door `run --program lives/ruan/build/diskfree/target/release/diskfree.exe`), and no pinned Rust toolchain is committed in the piece (only this proposal), and the committed BLAKE3 is unknown. The recipe is therefore written, not executed.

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
- `run --program cargo --ticket T-MIRA-0002 -- -V` (`held: true`, exit 0): `cargo 1.100.1 (3acc79c0c 2026-11-05)`. The declared `build/cargo.exe` printed the same line.
- `run --program rustc --ticket T-MIRA-0002 -- -vV` was refused: `held: false`, `refusal: "run-script-program-refused"`, detail: `rustc is none of: an inspector (["git", "git.exe", "sha256sum", "sha256sum.exe", "where", "where.exe", "cargo", "cargo.exe"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office`. The declared `build/rustc.exe` route above was used instead.
- `run --program rustup ... target list --installed` was refused with the same `run-script-program-refused` code, so the installed target list is not claimed.

A pinned channel would have to match: exact release `1.100.1`, commit `20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`, commit date `2026-11-25`, host `x86_64-pc-windows-msvc`, LLVM `23.1.5`, and the `wasm32-unknown-unknown` target. Proposed file (not written in this piece):

```toml
[toolchain]
channel = "1.100.1"
targets = ["wasm32-unknown-unknown"]
```

## Branch and worktrees

Branch: `mira/blockout-renderer-record`, built on commit `8201987` (never `main` for commits).
Delivery worktree: `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record`; removal through door `worktree --remove` happens after the push and is quoted in the handback.

Temporary sparse checkout route attempted for `9f438e1`: none was created; the door refused as quoted above. The temporary ticket in `F:/Documents/civilians/tickets/T-MIRA-0002-rebuild-recipe.md` was created through door `prove-write` and removed through door `remove`.

## `?shot=corridor` row

One line: commit `cd0cf8d848bcfdfe020a75b8f2b4f4c7170ce89a` ("Give each space its own air and its own light, and the thing a limb") moved `?shot=corridor` from `[0.0, 0.0, 2.6]` yaw 0 pitch 0 to `[0.0, 0.0, -3.4]` yaw 0 pitch 0.02; the two shots are now `corridor` (new pose, `src/main.ts:148`) and `corridor-door` (the old pose at z 2.6, `src/main.ts:151`).

## What this ticket does not authorise

No wasm rebuild, no `npm install`, no server, no screenshot rerun, no edit to tracked files under `F:/Documents/civilians`, no commit or push to `main`, no Codex or Claude Code, no guessed digest or path.
