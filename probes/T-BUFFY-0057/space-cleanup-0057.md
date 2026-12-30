# T-BUFFY-0057 space cleanup record

Kept probe record for ticket `tickets/T-BUFFY-0057.md`. All measurements from the tower on 2026-12-30 about 13:30Z-14:10Z.

## Free space

- Before: `df -B1 /f` free = 1342967808 bytes; `df -h /f` = 1.3G free, 233G size, 231G used, 100%.
- After: `df -B1 /f` free = 2081619968 bytes; `df -h /f` = 2.0G free.
- Difference: +738408160 bytes = +0.69 GiB.
- Goal of about 10 GB free was not reached. See the ticket's left-in-place table.

## How sizes were measured

`lives/wick/space-measure.ps1` walks each named folder with .NET `Directory.EnumerateFiles` and sums file lengths in MB. It prints a row per folder as it finishes. The raw outputs are beside this file:
- `space-measure-build.log` (root build outputs, worktree targets, `.gradle-home`)
- `space-measure-top.log` (project top-level folders and shared target)
- `space-measure-office-targets.log` (shared target subfolders)

## Removed directories (all build output; sources remain)

- `lives/wick/buffy-main-merge/orchestration-devkit/target` (351.2 MB)
- `lives/sable/door-history-rewrite/orchestration-devkit/target` (11.1 MB)
- `projects/cua_clientside_control/framework/target` (97.9 MB)
- `lives/ruan/door-worktree-path-gate/projects/cua_clientside_control/framework/target` (97.9 MB)
- `projects/project-works/.gradle-home` (561.8 MB)
- `lives/ruan/door-worktree-path-gate/projects/project-works/.gradle-home` (561.8 MB)
- `projects/project-works/build` (0.3 MB)
- `lives/ruan/door-worktree-path-gate/projects/project-works/build` (0.3 MB)
- `projects/basement-chat/build-scratch` (1.4 MB, 3 posix binaries)
- `lives/ruan/door-worktree-path-gate/projects/basement-chat/build-scratch` (1.4 MB, 3 posix binaries)
- `lives/ruan/{answer-shape,capture-audit,close-loose-ends,door-worktree-path-gate,legacy-naming-round-1,office-door-a231,run-cut-visible,status-register,stream-across-machines}/orchestration-devkit/target` (empty, 4 files each)
- `orchestration-devkit/build-scratch` (empty)
- `runlogs/publish/devkit-example/target` (empty)

## Checked after removal

- Worktrees still present: `lives/wick/buffy-main-merge`, `lives/ruan/door-worktree-path-gate`, `lives/sable/door-history-rewrite`.
- Sources still present: `projects/cua_clientside_control/framework/Cargo.toml`, `projects/project-works/build.gradle`, `projects/basement-chat/build.sh`.
- Kept: `orchestration-devkit/target` (live deployed binary and backups), `F:/agent_god_build/targets/office` (891.9 MB, active shared target).
- Nothing from September 2026 was touched.
- No worktree, branch, ticket, probe record or log was deleted.
