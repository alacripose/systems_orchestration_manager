# T-MIRA-0003-wasm-drift - a check that catches a swapped wasm

Status: open. Mira delivers the reader-open record `probes/T-MIRA-0003/wasm-drift-record.md`, the zero-dependency check crate under `tools/wasm-drift-check/`, and the correction to T-MIRA-0001's record, on branch `mira/blockout-renderer-record` built on commit `970f9d4`. This ticket uses its own path `tickets/T-MIRA-0003-wasm-drift.md` because `tickets/T-MIRA-0003.md` in the office root already belongs to another piece (prose gate at its pin);

no tracked or untracked file is swapped to satisfy a push gate.

Attribution: no turn read ties the four blockout commits `6a7502c`, `3dd18c0`, `9f438e1`, `243d822` in `F:/Documents/civilians` to thread `8b49385a-72f7-48ed-85df-4c7ffc1d5e8b`. That attribution stays **unverified**.

**One line for the next reader:** recorded blob id `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`, recorded size `87036` bytes; run `cargo run --release --locked --manifest-path tools/wasm-drift-check/Cargo.toml -- F:/Documents/civilians/public/civilians_core.wasm probes/T-MIRA-0003/wasm-drift-record.md` from a checkout of `mira/blockout-renderer-record`; a pass means the wasm on disk hashes to the recorded blob id and size, so the disk holds the committed blob.

**Gap row (first in the record):** committed `public/civilians_core.wasm` is **87036 bytes**, git blob id `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`; the disk file today is **176423 bytes**, git blob id `b3f9dd9475485b9aac569402185859263bda90fc`, BLAKE3 `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4`; they do not match.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-MIRA-0003-wasm-drift`, `F:/Documents/systems_orchestration_manager`, subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy, orchestrating civilian, message of 2026-12-22 (owner_verbatim in the handback): write the gap row with both sizes and two ids; add a zero-dependency check crate under `tools/` that computes the git blob id of `public/civilians_core.wasm` and compares it with the recorded id and size; prove it fails on today's tree and quote the failure line with both sizes; attempt restore through the door and quote the answer or record a new gap row; write the shared-shape line; name branch `mira/blockout-renderer-record` in the ticket; deliver ticket, record, check and T-MIRA-0001 correction, committed as `Mira <mira@family>` and pushed |
| 3. Governing clause | development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, clauses 17, 19, 20, 44, 45; office `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`; worktree `AGENTS.md` digest `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4`; `F:/Documents/civilians/AGENTS.md` digest `blake3:0bf6684ec7c20e27af0d04249f50e1f85b81b01aa2bbd9c94d50930527ccc361` |
| 4. Exact objective | Close the gap between the committed 87036-byte blob `d9c0611f...` and the 176423-byte disk file `b3f9dd94...`; build a zero-dependency Rust check that computes `sha1("blob " + len + "\0" + bytes)` and compares id and size with the values recorded in the probe record; show it fails on today's tree; attempt restore through the door; record whether restore happened or a new gap row stands; add the shared-shape line; append the T-MIRA-0001 corridor correction |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/systems_orchestration_manager/probes/T-MIRA-0003`, `F:/Documents/systems_orchestration_manager/tools`, `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record`, `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record/tools`, `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record/probes/T-MIRA-0003`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `run`, `prove-write`, `write`, `commit`, `push`, `worktree`, `remove`, `remove-tree`, `envelope`, `lifestream`, `drift` |
| 7. Source material | `F:/Documents/civilians/public/civilians_core.wasm`, `F:/Documents/civilians/src/main.ts`, `probes/T-MIRA-0001/renderer-and-asset-record.md`, `probes/T-MIRA-0002/rebuild-recipe-record.md` |
| 8. Dependencies | door binary `orchestration-devkit/target/release/devkit-example.exe`; `keys/release-a.key`, `keys/release-b.key`; `lives/ruan/build/diskfree/target/release/diskfree.exe`; `cargo` on PATH; git |
| 9. Expected changes | `tickets/T-MIRA-0003-wasm-drift.md`, `probes/T-MIRA-0003/wasm-drift-record.md`, `tools/wasm-drift-check/Cargo.toml`, `tools/wasm-drift-check/Cargo.lock`, `tools/wasm-drift-check/src/main.rs`, and the appended corridor correction in `probes/T-MIRA-0001/renderer-and-asset-record.md`, committed on branch `mira/blockout-renderer-record` only; sparse delivery worktree recreated and removed after push; no change to `F:/Documents/civilians` |
| 10. Acceptance criteria | A reader runs one command and learns whether the wasm on disk is the committed blob, with both sizes in the answer; the check fails today with failure line carrying 176423 and 87036; restore attempt refusal quoted and new gap row recorded, check kept off the pinned gate list; shared-shape line present in the next-reader note; T-MIRA-0001 correction appended with commit `cd0cf8d` and lines 148 and 151; commit and push answers quoted |
| 11. Tests and probes | door `run` of `cargo build --release --locked` with `CARGO_HOME`, `CARGO_TARGET_DIR`, `TMP`, `TEMP` inside the delivery worktree on `F:`; door `run` of the built `check-wasm.exe` on `F:/Documents/civilians/public/civilians_core.wasm` with the record path; door restore attempts (`git checkout`, `git restore`) quoted; door diskfree space reads |
| 12. Evidence requirements | gap row with both sizes and both ids; failure line with both sizes; check output showing file size 176423, file blob id `b3f9dd9475485b9aac569402185859263bda90fc`, recorded blob id `d9c0611f...`, recorded size 87036; restore refusals; file unchanged proof; commit hash, push answer, worktree removal answer, space before and after |
| 13. External side effects | new files `tickets/T-MIRA-0003-wasm-drift.md` (office root and branch), `probes/T-MIRA-0003/wasm-drift-record.md`, `tools/wasm-drift-check/**`, correction appended to `probes/T-MIRA-0001/renderer-and-asset-record.md` on the branch; sparse delivery worktree recreated and removed; one commit and push to `origin` branch `mira/blockout-renderer-record`; no change to `F:/Documents/civilians` |
| 14. Required human approvals | Buffy's message of 2026-12-22 carries the owner instruction; no other human approval is requested or assumed |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | restore through the door was refused (`git checkout` and `git restore` are write subcommands the door refuses; the only binary capture of the blob through the door is lossy), so the disk still holds the 176423-byte file and the check stays off the pinned gate list; the check's pass state is unobserved until the committed blob is restored; attribution stays unverified; a branch checkout was required for door commit and write routes, so the sparse delivery worktree was recreated and then removed, with no second worktree for the crate |
| 17. Completion and refusal conditions | complete when the check, record, ticket and T-MIRA-0001 correction are committed as `Mira <mira@family>` on `mira/blockout-renderer-record`, pushed, and the delivery worktree is removed and quoted; refuse any `main` commit or push, any swap of an existing ticket file, any wasm rebuild, any route past a door refusal |

## Branch and sparse worktree

Branch: `mira/blockout-renderer-record`, built on commit `970f9d4` (never `main` for commits). Delivery worktree: `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record`, recreated sparse through door `worktree --add ... --use mira/blockout-renderer-record` (held: true, `excluded_count: 26`) because door commit and write routes need a checkout, and removed through door `worktree --remove` after the push;

removal answer and final space are quoted in the handback. No second worktree was opened for the crate. Excludes, each named here verbatim: `lives`, `projects`, `logs`, `evidence`, `docs`, `artifacts`, `devkit`, `orchestration-devkit`, `.freebuff`, `.cloud-attachments`, `.publish`, `.scratch`, `.work`, `.github`, `.githooks`, `build`, `keys`, `secret`, `upload`, `runlogs`, `reports`, `registers`, `prompts`, `proofs`, `legacy-devkit.zip`, `bGVnYWN5LWRldmtpdA==`.

`tickets`, `probes` and `tools` stay in the sparse checkout.

## Shared shape line

`tools/check-lock` and `tools/check-width` from Maren's branch plus this `tools/wasm-drift-check` are three checks of one shape; a fourth check must reuse that shape (one small zero-dependency crate under `tools/`, prints its measured and recorded values, exits non-zero on drift).

## Restore result

Attempted through the door and refused: `run --program git ... checkout 9f438e1 -- public/civilians_core.wasm` returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git checkout can write; the door runs read-only git subcommands"`;

`git restore --source 9f438e1 -- public/civilians_core.wasm` returned the same with detail `"git restore can write; the door runs read-only git subcommands"`. The file stayed 176423 bytes, `blake3:ec88bf79...`.

New gap row recorded; the check stays off the pinned gate list until the tree holds the committed blob.

## What this ticket does not authorise

No wasm rebuild, no `npm install`, no server, no screenshot rerun, no edit to tracked files under `F:/Documents/civilians`, no commit or push to `main`, no Codex or Claude Code, no guessed digest or path, no second worktree for the crate.