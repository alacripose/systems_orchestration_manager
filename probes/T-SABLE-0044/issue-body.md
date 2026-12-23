# T-SABLE-0044: check the program table the live door reads

This ticket adds a permanent check for the live door program table. It links the door defect issue in the links table. The live door reads a build-tree program table.

## What this check proves

The check asks the live door which program table it reads.
It asks from the office root for `stream-gate-runner.exe`.
It reads the table path the door names and hashes that file.

It compares the digest against the stored office table digest.

| Case | Answer |
|---|---|
| Match | Prints `program-table-current` |
| Mismatch | Exits non-zero with code `program-table-stale` and prints both paths and both digests |
| Door names no table | Prints the exact door answer and the absence of a table path |

## Expected office table

| Item | Value |
|---|---|
| Path | `orchestration-devkit/scope/programs.json` |
| Bytes | `8898` |
| Digest | `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |
| Expected file | `probes/T-SABLE-0044/expected-table.txt` |

## Real run on 2026-12-23

The live door answered held `true` with code `program-digest-current`.
It named the runner path and runner digest in the table below.
That answer names no program table path.

| Run item | Value |
|---|---|
| Door answer path | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| Door answer digest | `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773` |
| Check output | `refusal=program-table-path-absent` |
| Door table path answer | `none` |
| Door table digest | `none` |
| Check exit code | `3` |
| Record row | `logs/authority/2026-12-23-t44-program-table-check.jsonl`, digest `blake3:8317cb445b641436c20d01a0a4f8a8088ee1d13bd6e2b12ff86d574696f25dc9` |
| Live door binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |

The check records the absence plainly and does not guess a table path.
The door swap has not landed.
The door defect issue stays open.

## Links

| Item | Value |
|---|---|
| Ticket | `tickets/T-SABLE-0044.md` |
| Door defect | `https://github.com/alacripose/systems_orchestration_manager/issues/143` |
| Task issue | `https://github.com/alacripose/systems_orchestration_manager/issues/142` |
