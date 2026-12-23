# T-SABLE-0041 route record: one registered name for the gate

Ticket: `T-SABLE-0041`. Issue: https://github.com/alacripose/systems_orchestration_manager/issues/140. Branch: `sable/digest-chain-followup`. Date: 2026-12-23 (year 2026).

## One: registration in the office program table

Office table: `orchestration-devkit/scope/programs.json`.

- Before: `8465` bytes, `blake3:3d6cbf7ecc8594b4649a296141f00d66baff9551ef6d4ea5789830eb34be05a7`.
- After: `8898` bytes, `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7`.

Row added through door `prove-write`:

- `name`: `stream-gate-runner.exe`
- `path`: `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`
- `bytes`: `303616`
- `digest`: `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773`
- `project`: `systems_orchestration_manager`
- `purpose`: `runs the pinned family prose gate as an embedded package on the devkit stream for T-SABLE-0041`

### The table the live door reads

The live office door binary is `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`. Its name lookup reads `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`, the build tree table from its compile-time path. This was measured: `gh` resolved from that table to `C:/Program Files/GitHub CLI/gh.exe`, while a row in the office table alone still answered `program-row-absent`.

Live table: `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`.

- Before: `1642` bytes, `blake3:aa02f9e34bae584e8a0d1a12b17ced4c16af0ebedd9df70d12b60b0e0e062e71`.
- After: `2075` bytes, `blake3:48be2f14ff86fa4a89d251220d5c12d37158901458a17a7869e8bea121f3c1ae`.

The same row was added there through door `prove-write` so the live door resolves the registered name to its absolute path. A later door rebuild with the office-register fix will read the office row. Both copies carry the same path, bytes and digest.

### Refusals quoted

Short `rustc` from T-SABLE-0040, still standing: code `run-script-program-refused`, detail `rustc is none of: an inspector (["git", "git.exe", "sha256sum", "sha256sum.exe", "where", "where.exe", "cargo", "cargo.exe"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office`.

`program-refresh` before the live-table row: code `program-row-absent`, detail `no row for stream-gate-runner.exe under systems_orchestration_manager`.

Door `run` by bare name before the live-table row: code `run-script-program-refused`, detail `stream-gate-runner.exe is none of: an inspector (["git", "git.exe", "sha256sum", "sha256sum.exe", "where", "where.exe", "cargo", "cargo.exe"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office`.

After the live-table row, door `run --program stream-gate-runner.exe` returned held `true`, exit `0`, `declared` and `resolved_program` both `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`.

## Two: fresh stream proof on two ports and two sessions

Run from the office root.

| Port | Session id | Process | Result |
|---|---|---|---|
| `8751` | `desk-5460-1798047106305` | fresh stream process | held `true`, exit `0`, state `pass` |
| `8752` | `desk-20468-1798047106570` | fresh stream process | held `true`, exit `0`, state `pass` |

T-SABLE-0040 used port `8750`; its record saved the port but not a session id, and that process is stopped. T-SABLE-0041 proves two fresh ports and two fresh session ids so the route is not tied to one process.

On both ports the request was:

`node F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0041/stream_call_registered.mjs <port> stream-gate-runner.exe "T-SABLE-0041 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager" -- gate --floor 1 <eight gate paths>`

Both answers: `declared` and `resolved_program` equal `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe`, `held: true`, `exit: 0`, stdout digest `blake3:f2c6e6222f8b8785b25f315f106082f8570d0049d2dc906537f94ac6abfeab83`.

Gate fields on both ports: state `pass`, findings `0`, files walked `8`, prose strings `561`, floor `1`, gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, gate sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

The counts and gate digest match T-SABLE-0040. The old T-SABLE-0038 pass digest remains `blake3:99c62f0303ad64648ed1242f947576683b2bc939bf856c5a520042a0d88b9aa5`.

Evidence: `probes/T-SABLE-0041/gate-eight-files-8751.json` and `probes/T-SABLE-0041/gate-eight-files-8752.json`.

## Three: PDB removal

Removed `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.pdb`, `1724416` bytes, `blake3:dbda53a4e900873628b8533a6eab73572c846cd25d724176c7b91b71c063536a`.

Signed claim: `remove|F:\Documents\systems_orchestration_manager\lives\sable\build\stream-gate-runner.pdb|blake3:dbda53a4e900873628b8533a6eab73572c846cd25d724176c7b91b71c063536a|T-SABLE-0041 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager`.

Door `remove` returned held `true`, refusal `null`, signers `2`, same bytes and digest. Readback returned held `false`, refusal `read-failed`, detail `The system cannot find the file specified. (os error 2)`. Build folder list now holds only `README.md 50` and `stream-gate-runner.exe 303616`.

Evidence: `probes/T-SABLE-0041/remove-pdb-proof.json` and `probes/T-SABLE-0041/remove-pdb-claim.txt`.

## Four: page, closure and files

Copyable page: `probes/T-SABLE-0041/copyable-page.md`.

Issue #139 closure comment: https://github.com/alacripose/systems_orchestration_manager/issues/139#issuecomment-8002339675.

Runner source and binary are unchanged from T-SABLE-0040. The eight prose files are unchanged. New files under `probes/T-SABLE-0041/` are outside the fixed eight-file prose scope.
