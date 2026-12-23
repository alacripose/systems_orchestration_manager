# T-SABLE-0041 route record: one registered name for the gate

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0041` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/140` |
| Branch | `sable/digest-chain-followup` |
| Date | 2026-12-23, year 2026 |

## One: registration in the office program table

Office table: `orchestration-devkit/scope/programs.json`.

| State | Bytes | Digest |
|---|---|---|
| Before | `8465` | `blake3:3d6cbf7ecc8594b4649a296141f00d66baff9551ef6d4ea5789830eb34be05a7` |
| After | `8898` | `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |

Sable added one row through door `prove-write`.

| Field | Value |
|---|---|
| `name` | `stream-gate-runner.exe` |
| `path` | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| `bytes` | `303616` |
| `digest` | `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773` |
| `project` | `systems_orchestration_manager` |
| `purpose` | runs the pinned family prose gate as an embedded package on the devkit stream for `T-SABLE-0041` |

### The table the live door reads

The live office door binary carries `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`. Its name lookup reads `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`. That is the build tree table from its compile-time path.

Sable measured the lookup. `gh` resolved from that table to `C:/Program Files/GitHub CLI/gh.exe`. A row in the office table alone answered `program-row-absent`.

Live table: `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`.

| State | Bytes | Digest |
|---|---|---|
| Before | `1642` | `blake3:aa02f9e34bae584e8a0d1a12b17ced4c16af0ebedd9df70d12b60b0e0e062e71` |
| After | `2075` | `blake3:48be2f14ff86fa4a89d251220d5c12d37158901458a17a7869e8bea121f3c1ae` |

Sable added the same row there through door `prove-write`. The live door then resolves the registered name to its absolute path.

A later door rebuild with the office-register fix will read the office row. Both copies carry the same path, bytes and digest.

### Refusals quoted

| Source | Refusal |
|---|---|
| Short `rustc` from `T-SABLE-0040`, still standing | code `run-script-program-refused`, detail `rustc is none of: an inspector ([\"git\", \"git.exe\", \"sha256sum\", \"sha256sum.exe\", \"where\", \"where.exe\", \"cargo\", \"cargo.exe\"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office` |
| `program-refresh` before the live-table row | code `program-row-absent`, detail `no row for stream-gate-runner.exe under systems_orchestration_manager` |
| Door `run` by bare name before the live-table row | code `run-script-program-refused`, detail `stream-gate-runner.exe is none of: an inspector ([\"git\", \"git.exe\", \"sha256sum\", \"sha256sum.exe\", \"where\", \"where.exe\", \"cargo\", \"cargo.exe\"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office` |

After the live-table row, door `run --program stream-gate-runner.exe` returned held `true` and exit `0`. The `declared` and `resolved_program` fields both named `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`.

## Two: fresh stream proof on two ports and two sessions

Sable ran both proofs from the office root.

| Port | Session id | Process | Result |
|---|---|---|---|
| `8751` | `desk-5460-1798047106305` | fresh stream process | held `true`, exit `0`, state `pass` |
| `8752` | `desk-20468-1798047106570` | fresh stream process | held `true`, exit `0`, state `pass` |

| Item | Value |
|---|---|
| Earlier ticket | `T-SABLE-0040` |
| Earlier port | `8750` |
| Earlier session id | not saved |
| Earlier process | stopped |

The earlier ticket used one port and saved no session id. Sable stopped that process. This ticket proves two fresh ports and two fresh session ids.

The route does not depend on one process.

Sable sent the same request on both ports:

```
node F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0041/stream_call_registered.mjs <port> stream-gate-runner.exe "T-SABLE-0041 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager" -- gate --floor 1 <eight gate paths>
```

Both ports returned the same answer.

| Answer field | Value |
|---|---|
| declared | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| resolved_program | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| held | `true` |
| exit | `0` |
| stdout digest | `blake3:f2c6e6222f8b8785b25f315f106082f8570d0049d2dc906537f94ac6abfeab83` |

| Gate field | Value |
|---|---|
| state | `pass` |
| findings | `0` |
| files walked | `8` |
| prose strings | `561` |
| floor | `1` |
| gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |

Both gate tables hold the answer details from the two fresh sessions.

| Reference | Value |
|---|---|
| Previous route ticket | `T-SABLE-0040` |
| Old pass ticket | `T-SABLE-0038` |
| Old pass digest | `blake3:99c62f0303ad64648ed1242f947576683b2bc939bf856c5a520042a0d88b9aa5` |

The counts and gate digest match the earlier route. The old pass digest sits in the reference table.

Sable saved both gate answers as evidence.

| Evidence | Path |
|---|---|
| Port `8751` | `probes/T-SABLE-0041/gate-eight-files-8751.json` |
| Port `8752` | `probes/T-SABLE-0041/gate-eight-files-8752.json` |

## Three: PDB removal

Sable removed the build symbol file under one signed proof.

| Item | Value |
|---|---|
| Path | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.pdb` |
| Bytes | `1724416` |
| Digest | `blake3:dbda53a4e900873628b8533a6eab73572c846cd25d724176c7b91b71c063536a` |

Signed claim:

```
remove|F:\Documents\systems_orchestration_manager\lives\sable\build\stream-gate-runner.pdb|blake3:dbda53a4e900873628b8533a6eab73572c846cd25d724176c7b91b71c063536a|T-SABLE-0041 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager
```

Door `remove` returned held `true`, refusal `null` and signers `2`. The same bytes and digest held.

Readback returned held `false`, refusal `read-failed`, detail `The system cannot find the file specified. (os error 2)`. The build folder list holds only these entries.

| Entry | Bytes |
|---|---|
| `README.md` | `50` |
| `stream-gate-runner.exe` | `303616` |

Sable saved the removal proof and claim.

| Evidence | Path |
|---|---|
| Proof | `probes/T-SABLE-0041/remove-pdb-proof.json` |
| Claim | `probes/T-SABLE-0041/remove-pdb-claim.txt` |

## Four: page, closure and files

The copyable page and the issue closure comment sit in the link table.

| Item | Path or URL |
|---|---|
| Copyable page | `probes/T-SABLE-0041/copyable-page.md` |
| Closure comment | `https://github.com/alacripose/systems_orchestration_manager/issues/139#issuecomment-8002339675` |
| New prose scope | `probes/T-SABLE-0041/` |

The earlier route already fixed the runner source and binary. The eight prose files stay unchanged. New files under the probe folder stay outside the fixed eight-file prose scope.
