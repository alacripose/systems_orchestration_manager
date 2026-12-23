# T-SABLE-0043: live door reads a build-tree program table

The live office door binary has digest `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`. Its name lookup reads the build tree table at `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`. It ignores the office table at `orchestration-devkit/scope/programs.json`.

Office table digests: before `8465` bytes `blake3:3d6cbf7ecc8594b4649a296141f00d66baff9551ef6d4ea5789830eb34be05a7`, after `8898` bytes `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7`.

Build tree table digests: before `1642` bytes `blake3:aa02f9e34bae584e8a0d1a12b17ced4c16af0ebedd9df70d12b60b0e0e062e71`, after `2075` bytes `blake3:48be2f14ff86fa4a89d251220d5c12d37158901458a17a7869e8bea121f3c1ae`.

Door `program-refresh` answered code `program-row-absent`, detail `no row for stream-gate-runner.exe under systems_orchestration_manager`.

Both tables now carry the runner row. The desired fix is for the door to read the office register by default and use a worktree table only with an explicit flag.

Ticket: `tickets/T-SABLE-0043.md`. Related task issue: `https://github.com/alacripose/systems_orchestration_manager/issues/142`.
