# Swap runbook: live door reads the office register

| Field | Value |
|---|---|
| Ticket | `T-RUAN-0043` |
| Branch | `ruan/door-office-register` |
| Status | Stopped at runbook because a process holds the live binary |
| Live binary | `orchestration-devkit/target/release/devkit-example.exe` |
| Built candidate | `lives/ruan/build/t43-build/target/release/devkit-example.exe` |
| Office register | `orchestration-devkit/scope/programs.json` |
| Holder check script | `lives/ruan/build/t43-prep/check-holders.ps1` |
| Holder check before swap | `lives/ruan/build/t43-prep/t43-holders-before-swap.json` |
| Holder check before install | `lives/ruan/build/t43-prep/t43-swap-holders-pre-install.json` |
| Swap script | `lives/ruan/build/t43-prep/t43-swap.js` |
| Record | `probes/T-RUAN-0043/door-program-table.md` |

## One: what this swap changes

I built the live door binary from `lives/ruan/remove-declared-tree`.

The program table path came from `CARGO_MANIFEST_DIR` at compile time.

The dead table sits at `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`.

That table holds an empty program list.

I built the candidate binary from this branch.

The candidate default table is the office register.

The caller passes `--program-table <path>` to read a build-tree table.

| Item | Live before | Candidate |
|---|---|---|
| Binary path | `orchestration-devkit/target/release/devkit-example.exe` | `lives/ruan/build/t43-build/target/release/devkit-example.exe` |
| Binary bytes | `7838720` | `7873536` |
| Binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` | `blake3:b13c7a084d514d3eb975f12e774ac842188fb1e8c1a705c1bfdf789f0ac68c4a` |
| Register read by default | Dead worktree table | `orchestration-devkit/scope/programs.json` |
| Register digest | `blake3:06ccc08f0291bf158c8b8cdab1fca8df55b8866d16c8ba5b0a7237777b8a1d9d` | `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |
| Register rows | `0` | `26` |

Two digests prove a swap: the binary digest and the register digest it reads.

Record both before and after.

The live binary still reads the dead table.

No swap ran because a process holds the live binary.

## Two: what stops a swap

A swap stops when a process still holds the old binary.

On Windows a running `devkit-example.exe` process locks the file.

An open handle to `orchestration-devkit/target/release/devkit-example.exe` also locks it.

The write to the live path then fails with a sharing violation.

The stop names the process and its handle on that path.

When that happens, stop at this runbook.

Do not kill the process or swap behind Ala's back.

Record the process ID, process name, executable path and the open handle.

Ask Ala to close that process.

Then run the holder check again.

## Three: holder checks before the swap

The holder check reads Windows process records through CIM.

It matches a process whose executable path or name holds `devkit-example`.

The command line is:

`powershell.exe -NoProfile -ExecutionPolicy Bypass -File lives/ruan/build/t43-prep/check-holders.ps1`

The first check matched zero processes.

The reading sits in `t43-holders-before-swap.json`.

A repeat check ran inside `t43-swap.js` immediately before the install.

The repeat check matched one process.

| Field | Value |
|---|---|
| First check time | `2026-12-23T14:33:20Z` |
| First check matched | `0` |
| Repeat check time | `2026-12-23T14:37:35Z` |
| Repeat check matched | `1` |
| Process ID | `21456` |
| Process name | `devkit-example.exe` |
| Executable path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Command line | `... devkit-example.exe stream 8742 30000` |
| Process start | `2026-12-23T14:34:08Z` |
| Parent process | `18468` `cmd.exe` running `lives/ruan/marlowe-watch/probes/marlowe-watch/desk-stream-task.cmd` |
| Listeners | `127.0.0.1:8742` and `192.168.0.2:8842` |
| Handle | Open executable image handle on the live binary path |

The swap script stopped with exit code `2` before the `prove-write` call.

No byte of the live binary changed.

| Digest after the stop | Value |
|---|---|
| Live binary | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |
| Office register | `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |

## Four: swap steps through the door

1. Build the candidate with the small Rust profile.
2. Emit a scratch marker for the candidate binary at `lives/ruan/build/t43-prep/t43-rebuilt-marker.json`.
3. Run the holder check and confirm `matched` is zero.
4. Install the candidate bytes to the live path with a signed `prove-write` call.
5. Emit the official marker at `orchestration-devkit/devkit-marker.json` with the installed door.
6. Check the official marker with the installed door.
7. Read the live binary digest and the office register digest.
8. Run the live door selftest and the two program row checks.

The install carries the candidate bytes as base64 input to `prove-write`.

The door checks the two release key signatures before any byte lands.

## Five: readings after the swap

The swap remains pending.

The desk stream process blocks the live path until Ala closes it.

After Ala closes that process, repeat the holder check and run `t43-swap.js`.

| Item | Expected after swap |
|---|---|
| Live binary digest | `blake3:b13c7a084d514d3eb975f12e774ac842188fb1e8c1a705c1bfdf789f0ac68c4a` |
| Office register digest | `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |
| Selftest | `458/458 held` |
| Office row `curl.exe` | Resolves by default |
| Worktree-only row `gh` | Refused by default |

## Six: if the swap fails

A marker or digest refusal leaves the old binary in place when the write fails whole.

Do not patch the marker by hand to force a match.

Read the refusal and name the step.

Then stop.

Rollback needs the previous door bytes.

| Rollback item | Value |
|---|---|
| Previous binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |
| Old door source tree | `lives/ruan/remove-declared-tree` |
| Base commit | `b831f642a05c49c7045295021a63196e051f40cd` |

A rollback repeats the holder check and the same signed write path.
