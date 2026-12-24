# T-MIRA-0003 - wasm drift check record

Reader-open record for piece `T-MIRA-0003`, written by Mira (she/her), on branch `mira/blockout-renderer-record` built on commit `970f9d4`. It closes the gap between the committed wasm blob and the wasm file on disk, adds a check that catches that swap. And states what the check cannot yet prove.

**Attribution is unverified.** No turn read ties the four blockout commits `6a7502c`, `3dd18c0`, `9f438e1`, `243d822` in `F:/Documents/civilians` to thread `8b49385a-72f7-48ed-85df-4c7ffc1d5e8b`.

## The gap row (first)

| Field | Committed (`243d822`; blob entered at `9f438e1`) | On disk today | Match |
|---|---|---|---|
| `public/civilians_core.wasm` size | `87036` bytes | `176423` bytes | no |
| git blob id: sha1 of `blob ` + len + `\0` + bytes | `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` | `b3f9dd9475485b9aac569402185859263bda90fc` | no |
| BLAKE3 (door `read` / `hash`) | `unknown` (see T-MIRA-0002) | `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4` | `unknown` |

A reader who opens `public/civilians_core.wasm` on disk sees a 176423-byte file the commit never held. The committed blob is 87036 bytes with blob id `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` (door `git rev-parse 9f438e1:public/civilians_core.wasm 243d822:public/civilians_core.wasm` and `git cat-file -s`, quoted in T-MIRA-0002).

recorded blob id: `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`
recorded size: `87036` bytes

## Next-reader note

One line: recorded blob id `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`, recorded size `87036` bytes; the command that runs the check from a checkout of `mira/blockout-renderer-record` is `cargo run --release --locked --manifest-path tools/wasm-drift-check/Cargo.toml -- F:/Documents/civilians/public/civilians_core.wasm probes/T-MIRA-0003/wasm-drift-record.md`; a pass means the wasm on disk hashes to the recorded blob id and size, so the disk holds the committed blob.

Shared shape line: `tools/check-lock` and `tools/check-width` from Maren's branch plus `tools/wasm-drift-check` here are three checks of one shape; a fourth check must reuse that shape (one small zero-dependency crate under `tools/`, prints its measured and recorded values, exits non-zero on drift).

## The check

- Location: `tools/wasm-drift-check/` in this repository, branch `mira/blockout-renderer-record`.
- Files: `Cargo.toml`, `Cargo.lock`, `src/main.rs`.
- Zero dependencies (`[dependencies]` absent; `Cargo.lock` lists only `wasm-drift-check 0.1.0`).
- It reads `public/civilians_core.wasm` (path argument, default `public/civilians_core.wasm`) and the record path (second argument, default `probes/T-MIRA-0003/wasm-drift-record.md`).
- It computes the git blob id in Rust with no git subprocess: `sha1("blob " + len + "\0" + bytes)`, parsing the `recorded blob id` and `recorded size` lines from this record.
- It prints the file size, the file blob id, the recorded blob id and the recorded size. And exits 0 only when both id and size match; otherwise it exits 1 and prints the failure line with both sizes.
- Built through the door, 2.79 s, exit 0: `run --program cargo --ticket T-MIRA-0003-wasm-drift --env CARGO_HOME=<worktree>/build/cargo-home --env CARGO_TARGET_DIR=<worktree>/build/wasm-drift-check --env TMP=<worktree>/probes/T-MIRA-0003/_scratch --env TEMP=<worktree>/probes/T-MIRA-0003/_scratch -- build --release --locked --manifest-path <worktree>/tools/wasm-drift-check/Cargo.toml`; stderr `Compiling wasm-drift-check v0.1.0` / `Finished release profile [optimized] target(s) in 2.79s`.

**Failure on today's tree, quoted.** Door `run --program <worktree>/build/wasm-drift-check/release/check-wasm.exe --ticket T-MIRA-0003-wasm-drift@civilians -- F:/Documents/civilians/public/civilians_core.wasm <worktree>/probes/T-MIRA-0003/wasm-drift-record.md` returned `held: false`, `exit: 1`, `refusal: "run-failed"` (the nonzero exit is the check failing on purpose), stdout:

```
wasm-drift-check
file: F:/Documents/civilians/public/civilians_core.wasm
file size: 176423 bytes
file blob id: b3f9dd9475485b9aac569402185859263bda90fc
recorded blob id: d9c0611f94f68dd6d2f706a67cd1d9b015c2f664
recorded size: 87036 bytes
wasm-drift: FAIL (file blob id b3f9dd9475485b9aac569402185859263bda90fc and size 176423 bytes do not match recorded blob id d9c0611f94f68dd6d2f706a67cd1d9b015c2f664 and recorded size 87036 bytes)
```

The failure line carries both sizes: file `176423` bytes, recorded `87036` bytes.

## Restore attempt: refused, new gap row stands

- `run --program git --ticket T-MIRA-0003-wasm-drift@civilians -- -C F:/Documents/civilians checkout 9f438e1 -- public/civilians_core.wasm` returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git checkout can write; the door runs read-only git subcommands"`.
- `run --program git ... restore --source 9f438e1 -- public/civilians_core.wasm` returned the same refusal with detail `"git restore can write; the door runs read-only git subcommands"`.
- No other door route can write the committed bytes: the only binary capture of the blob through the door is the lossy 105022-byte capture quoted in T-MIRA-0002. So the 87036 exact bytes are not available to pass to a write.
- The file was left exactly as it was: door `read` after the attempts gives `bytes: 176423`, `digest: blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4`; door `hash` gives the same. Nothing was deleted or overwritten.
- **New gap row (restore):** the tree still holds the 176423-byte file `b3f9dd94...`, not the committed 87036-byte blob `d9c0611f...`; restore through the door is refused (`run-script-subcommand-refused` for `git checkout` and `git restore`), and no binary-safe door write of the committed blob exists. The check therefore stays **off the pinned gate list** until the tree holds the committed blob (a binary-safe door read/write route or a restored checkout).

## T-MIRA-0001 correction

Appended to `probes/T-MIRA-0001/renderer-and-asset-record.md`: the corridor move is committed at `cd0cf8d848bcfdfe020a75b8f2b4f4c7170ce89a`, moving `corridor` from `[0.0, 0.0, 2.6]` yaw 0 pitch 0 to `[0.0, 0.0, -3.4]` yaw 0 pitch 0.02; the two shots are `corridor` (`src/main.ts:148`) and `corridor-door` (old pose z 2.6, `src/main.ts:151`). The committed-tree answer for T-MIRA-0001 is unchanged.

## Workspace, checks and cleanup

- **Space first, through the door:** `run --program lives/ruan/build/diskfree/target/release/diskfree.exe --ticket T-MIRA-0003` printed `path=F:/ available_to_caller_bytes=388395008 total_bytes=249304182784 total_free_bytes=388395008` at the start. After recreating the sparse delivery worktree it read `available_to_caller_bytes=239497216`; after the crate build and check it read `available_to_caller_bytes=238612480`.
- The branch `mira/blockout-renderer-record` was already pushed at `970f9d4`;
- this piece recreated the sparse delivery worktree `lives/mira/blockout-renderer-record` (`worktree --add ... --use mira/blockout-renderer-record`, `held: true`, `excluded_count: 26`) because door commit and write routes need a checkout.
- And removed it through door `worktree --remove` after the push;
- the removal answer and final space are quoted in the handback.
- No second worktree was opened for the crate;
- the crate built in the delivery worktree and its target and temp stayed on `F:` inside the worktree.
- `lifestream --say ... --as mira --ticket T-MIRA-0003-wasm-drift` returned `held: false`, `refusal: "lifestream-not-answering"`, detail `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`.
- Work continued through the door only.
- Prose writers from `F:/Documents/prose-fundamentals/tools` were not run (Python; door refuses Python execution by name);
- pinned prose gate not run.
- No wasm rebuild, no server, no screenshot rerun, no Debian act, no Codex or Claude Code.
- `F:/Documents/civilians` was not changed.
- `_scratch` under `probes/T-MIRA-0003/` was never committed; only the ticket, this record, the crate files and the T-MIRA-0001 record correction were staged by path.

## Ticket and branch

- Ticket: `tickets/T-MIRA-0003-wasm-drift.md` (own path; `tickets/T-MIRA-0003.md` in the office root is another piece's untracked ticket and was not touched). Branch `mira/blockout-renderer-record` is named in the ticket.
- Record: `probes/T-MIRA-0003/wasm-drift-record.md`.
- Check: `tools/wasm-drift-check/Cargo.toml`, `tools/wasm-drift-check/Cargo.lock`, `tools/wasm-drift-check/src/main.rs`.
- Correction: appended to `probes/T-MIRA-0001/renderer-and-asset-record.md`.
- Branch: `mira/blockout-renderer-record`, built on `970f9d4`, never `main`.