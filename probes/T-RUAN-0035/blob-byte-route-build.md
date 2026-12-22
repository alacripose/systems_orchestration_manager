# T-RUAN-0035: blob routes build record

| Field | Value |
|---|---|
| Status | Blocked at the scratch disk wall. Breach rows committed first. Ticket and record complete. |
| Branch | `ruan/blob-byte-route` |
| Worktree | `lives/ruan/blob-byte-route` |
| Base | `594d0f9379d12720b94ada011ceffd927ae4a3f1` |
| Author | `Ruan <ruan@family>` |
| Opened | 2026-12-22 |

## One line for the next reader

```text
Free space is near two and a half megabytes, so the scratch-target build hit the quoted wall. Breach rows are committed first as be404ce. The staged source edits in lives/ruan/blob-byte-route stay uncommitted and unbuilt. With enough space, rerun the build in a scratch target without opening the live door. Then `read --blob` must return bytes: 87036 with blob id d9c0611f94f68dd6d2f706a67cd1d9b015c2f664. The write route must quote path outside roots and size mismatch, then restore public/civilians_core.wasm from 176423 to 87036 bytes. This turn stopped at the quoted disk wall.
```

## Governing reads

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Civilians `AGENTS.md` | `14709` | `86` | `blake3:0bf6684ec7c20e27af0d04249f50e1f85b81b01aa2bbd9c94d50930527ccc361` |

I read the contract through the door with suffix `@civilians`.

I read every `AGENTS.md` through the door.

The Rule of Three reads verbatim.

The third pattern instance triggers refactoring and deduplication, never the first or second.

## Breach rows first

I wrote the breach rows through door `prove-write` to the probe path.

The first commit added only that file.

| Breach fact | Value |
|---|---|
| File | `probes/T-RUAN-0035/breach-rows.md` |
| Bytes | `3846` |
| Digest | `blake3:454a9562a0b5cce80aacbfb8f4366685b39f869fa6aff6b8487514179a47db99` |
| First commit | `be404ce9870e0155b29883683696d8dc58a4bef8` |
| Rows | `B1` to `B21` |
| Author | `Ruan <ruan@family>` |

The breach file lists every raw act found in this ticket work.

The rows cover raw reads of the prose gate tool and plain draft edits.

They cover node scripts that read office files, the scratch copy, the junction and the door renames.

## Space and scratch build

I measured free space through the door with the declared diskfree artifact.

| Step | `available_to_caller_bytes` | Note |
|---|---|---|
| Before corrected build | `14192640` | Door run output before the build |
| After scratch-target wall | `2498560` | Door run output after the wall |

The build ran through door `run --program cargo`.

`CARGO_TARGET_DIR` pointed inside scratch at `lives/ruan/build/t35-build/target`.

TMP and TEMP pointed inside scratch at `lives/ruan/build/target/compiler-work`.

The wrapper never renamed or opened the live `devkit-example.exe`.

The command shape:

```text
devkit-example run --program cargo --ticket "T-RUAN-0035 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager" --env CARGO_TARGET_DIR=F:/Documents/systems_orchestration_manager/lives/ruan/build/t35-build/target --env TMP=F:/Documents/systems_orchestration_manager/lives/ruan/build/target/compiler-work --env TEMP=F:/Documents/systems_orchestration_manager/lives/ruan/build/target/compiler-work -- build --release -p devkit-example --manifest-path F:/Documents/systems_orchestration_manager/lives/ruan/build/t35-build/orchestration-devkit/Cargo.toml --config F:/Documents/systems_orchestration_manager/orchestration-devkit/no-kache.toml
```

Cargo exited with the code in the build facts table.

The door answered `run-failed`.

The exact failure lines:

```text
rustc-LLVM ERROR: IO failure on output stream: no space on device
error: failed to write to `F:/Documents/systems_orchestration_manager/lives/ruan/build/t35-build/target\release\build\zeroize/3aafe4b3daa3a0cc\out\rmetaJTony6\full.rmeta`: There is not enough space on the disk. (os error 112)

error: could not compile `zerocopy` (build script)
```

The missing space stopped compilation before the binary.

| Build fact | Value |
|---|---|
| Target dir | `lives/ruan/build/t35-build/target` |
| Cargo exit | `101` |
| Target before | `0` bytes, directory absent |
| Free before | `14192640` bytes |
| Free after | `2498560` bytes |
| Stderr total | `214636` bytes |
| Stderr digest | `blake3:46a04e61af87ee9c22f8f59d5dc3a65ae44224558b9e969f010a0e709987d57b` |
| Live door | Untouched and still answering |

The door answered reads and lists after the wall.

I stopped per step `4`.

A measured wall is a result.

## What did not run

The read route did not run because the binary did not build.

The two write refusals did not run for the same reason.

The restore did not run.

The new selftest rows did not run.

I hashed the Civilians wasm through the door after the wall.

| Wasm fact | Value |
|---|---|
| Path | `public/civilians_core.wasm` |
| Bytes | `176423` |
| Digest after wall | `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4` |
| List receipt | `lives/ruan/build/t35-civ-public-after-wall.json` |

Door list before the corrected build showed that byte size.

Door hash after the wall showed that digest.

The file did not change.

No Debian act ran.

No Codex or Claude Code call exists.

No push to `main` exists.

## Worktree and source

The worktree stays on branch `ruan/blob-byte-route` at base `594d0f9379d12720b94ada011ceffd927ae4a3f1` plus the docs commits.

The staged source stays uncommitted.

| File | Bytes | Digest | State |
|---|---|---|---|
| `main.rs` | `223277` | `blake3:3321fbbf226f0593a4b5f92fddd180cd0d03eee3407805288d54cf6433e0da3b` | Modified in worktree, uncommitted |
| `act.rs` | `234105` | `blake3:49650fb988e4cb3649fe67a39bdc2914c2ea2c09c4497bf69c6e205086d782ad` | Modified in worktree, uncommitted |

The edit adds one raw git blob loader with no text decode.

It adds `read --blob` and the `--blob` flag to the read route table.

It adds `write --blob` with the existing two-key proof shape and root guard.

It adds refusal names and selftest rows from the prior route table.

It does not touch the Cargo profile.

The two selftest side-effect files stay uncommitted.

The two source edits stay uncommitted because the binary did not build.

## Lifestream

The lifestream call refused again.

```text
refusal: lifestream-not-answering
detail: 192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)
```

I continued through the door only.

## Collision rows

```jsonl
{"id":"C1","kind":"door refusal","route":"run --program git ... ls-tree","refusal":"run-script-subcommand-refused","detail":"git ls-tree can write; the door runs read-only git subcommands","action":"Used door read, list and hash routes only."}
{"id":"C2","kind":"door refusal","route":"read of F:/Documents/civilians with office ticket suffix","refusal":"ticket-does-not-name-the-project","detail":"F:/Documents/civilians is under civilians, and the ticket names systems_orchestration_manager","action":"Used the @civilians ticket suffix and held."}
{"id":"C3","kind":"door refusal","route":"cargo clean --release -p devkit-example with worktree manifest","refusal":"run-failed","detail":"exit 101; error: no matching package named swf-cell-runtime found; location searched: F:/Documents/systems_orchestration_manager/lives/ruan/blob-byte-route/projects/swf-cell-runtime","action":"Built from a scratch copy with a junction to the office projects tree and retried clean."}
{"id":"C4","kind":"door refusal","route":"cargo clean --release -p devkit-example through the door path","refusal":"run-failed","detail":"exit 101; error: failed to remove file orchestration-devkit/target/release/devkit-example.exe; Access is denied. (os error 5)","action":"Preserved the door bytes with prove-write, ran clean through the identical copy, then restored the copy to the door path. Clean held."}
{"id":"C5","kind":"door refusal","route":"run --program cargo build with early rename of the running door","refusal":"drift-door-changed","detail":"the marker carries blake3:6630641034c2ec8f97dc34347b1f6c9cf9a5d517d6f4caa55fc1c765c6a13aaa and this door is drift-door-unreadable: orchestration-devkit/target/release/devkit-example.exe: The system cannot find the file specified. (os error 2)","action":"Recorded the breach row, restored the old door binary, and used the scratch target dir for the corrected build."}
{"id":"C6","kind":"disk wall","route":"old build in the shared target dir","refusal":"run-failed","detail":"exit 101; error: failed to build archive at orchestration-devkit/target/release/build/rustls/9aa1009b6dede097/out/librustls-9aa1009b6dede097.rlib: There is not enough space on the disk. (os error 112); error: could not compile rustls (lib) due to 1 previous error","action":"Quoted the failure line, recorded the wall, and stopped that attempt."}
{"id":"C7","kind":"door refusal","route":"lifestream call before the wall","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Continued through the door only."}
{"id":"C8","kind":"door refusal","route":"run --program diskfree -- F:/","refusal":"run-script-arg-outside-office","detail":"scope-out: F:\ is outside the office root and every declared project","action":"Ran the declared diskfree artifact with no path argument and quoted available_to_caller_bytes."}
{"id":"C9","kind":"door refusal","route":"hash --path orchestration-devkit/target/release/devkit-example.exe","refusal":"hash-unreadable","detail":"--path is not the hash route syntax","action":"Used the documented positional hash syntax for later hashes."}
{"id":"C10","kind":"disk wall","route":"corrected build in lives/ruan/build/t35-build/target","refusal":"run-failed","detail":"exit 101; rustc-LLVM ERROR: IO failure on output stream: no space on device; error: failed to write to F:/Documents/systems_orchestration_manager/lives/ruan/build/t35-build/target\release\build\zeroize/3aafe4b3daa3a0cc\out\rmetaJTony6\full.rmeta: There is not enough space on the disk. (os error 112); error: could not compile zerocopy (build script)","action":"Quoted the exact failure line, recorded the wall, and stopped per step 4."}
{"id":"C11","kind":"door refusal","route":"lifestream --say... --to everyone --as ruan --ticket...","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Recorded the refusal and continued through the door only."}
```

## Standing bounds

`reach` stays the only diagnostic.

The two selftest side-effect edits stay uncommitted.

The selftest writes to `orchestration-devkit/evidence/patterns.txt` and `orchestration-devkit/scope/programs.json`.

## Delivery

The branch is `ruan/blob-byte-route`, never `main`.

The commit author is `Ruan <ruan@family>`.

The office ticket copy matches the worktree ticket bytes.

The handback quotes the commit hashes and the push answer.

| Delivery item | Path |
|---|---|
| Breach rows | `probes/T-RUAN-0035/breach-rows.md` |
| Ticket | `tickets/T-RUAN-0035.md` |
| Record | `probes/T-RUAN-0035/blob-byte-route-build.md` |
| Gate copies | `probes/T-RUAN-0035/gate/` |
