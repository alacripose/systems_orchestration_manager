# T-SABLE-0043: live door reads a build-tree program table

The live door binary `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` resolves registered names from `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`.

It ignores the office table `orchestration-devkit/scope/programs.json`. Door `program-refresh` answered `program-row-absent` while the office row existed.

Both tables now carry the runner row. The desired fix is for the door to read the office register by default and use a worktree table only with an explicit flag.
