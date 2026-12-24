# What the door patch changes for other lanes

The patch loads the named build environment from `orchestration-devkit/scope/build-env.json`. It matches the program name in `orchestration-devkit/scope/programs.json`. For a matching program, the door applies the block before the child starts.

Programs named in the block get these settings. The door prepends the declared paths to `PATH`. The door sets `INCLUDE`, `LIB` and other declared variables.

The block covers `cargo` and `blood` today. A program outside the block sees the same environment as before.

A lane can run `cargo` or `blood` through the door. The child process then gets the MSVC headers, libraries and compiler. The lane does not need to source `vcvars64.bat` by hand.

No read, write, search, list or git route changes behavior. The patch touches only the run environment for named programs. The `build-family.cmd` copy-mode fix moves an existing target to `.hold4` before it copies the new file.

That fix avoids a sharing refusal on a held binary. The rebuilt candidate also carries the existing `install`, `branch-delete` and other live routes. It comes from the live lineage tree named below.

| Lineage item | Value |
| --- | --- |
| Live lineage tree | `lives/ruan/t-ruan-0049-install-route/orchestration-devkit` |
| Older worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Older worktree gap | Old `main.rs` lacks `install` and `branch-delete` |

A build from the older worktree lacks those routes because its main file is older. Do not swap that old binary over the live door. The live door stays at the digest below until Buffy approves the swap.

| Live door item | Value |
| --- | --- |
| Current digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
