# T-BUFFY-0057 space cleanup record

Kept probe record for the space cleanup ticket. The measurements come from the tower on the cleanup date. Raw outputs sit beside this file.

## Free space

| Measure | Command | Result |
| --- | --- | --- |
| Before | `df -B1 /f` | `1342967808` bytes free |
| Before | `df -h /f` | `1.3G` free, `233G` size, `231G` used, `100%` |
| After | `df -B1 /f` | `2081619968` bytes free |
| After | `df -h /f` | `2.0G` free |
| Difference | `df -B1 /f` | gain `738408160` bytes, `0.69 GiB` |

The goal of about `10 GB` free is not reached. The left-in-place table in the ticket lists what remains.

## Size measurement method

`lives/wick/space-measure.ps1` walks each named folder with `.NET` `Directory.EnumerateFiles` and sums file lengths in MB. It prints a row per folder as it finishes. Raw outputs are beside this file:

- `space-measure-build.log` for root build outputs, worktree targets and `.gradle-home`
- `space-measure-top.log` for project top-level folders and the shared target
- `space-measure-office-targets.log` for shared target subfolders

## Removed directories

All removed items are build output. Each source remains.

| Path | Size | Files | Rebuild |
| --- | --- | --- | --- |
| `lives/wick/buffy-main-merge/orchestration-devkit/target` | `351.2 MB` | `1660` | `cargo build --release` or shared target |
| `lives/sable/door-history-rewrite/orchestration-devkit/target` | `11.1 MB` | `10` | `cargo build --release` or shared target |
| `projects/cua_clientside_control/framework/target` | `97.9 MB` | `666` | `cargo build` |
| `lives/ruan/door-worktree-path-gate/projects/cua_clientside_control/framework/target` | `97.9 MB` | `666` | `cargo build` |
| `projects/project-works/.gradle-home` | `561.8 MB` | `2047` | next Gradle build |
| `lives/ruan/door-worktree-path-gate/projects/project-works/.gradle-home` | `561.8 MB` | `2047` | next Gradle build |
| `projects/project-works/build` | `0.3 MB` | `55` | Gradle build |
| `lives/ruan/door-worktree-path-gate/projects/project-works/build` | `0.3 MB` | `55` | Gradle build |
| `projects/basement-chat/build-scratch` | `1.4 MB` | `3` | `build.sh` |
| `lives/ruan/door-worktree-path-gate/projects/basement-chat/build-scratch` | `1.4 MB` | `3` | `build.sh` |
| `lives/ruan/{answer-shape,capture-audit,close-loose-ends,door-worktree-path-gate,legacy-naming-round-1,office-door-a231,run-cut-visible,status-register,stream-across-machines}/orchestration-devkit/target` | `0 MB` | `4` each | `cargo build --release` |
| `orchestration-devkit/build-scratch` | `0 MB` | `0` | not needed |
| `runlogs/publish/devkit-example/target` | `0 MB` | `0` | publish build |

## Checked after removal

- Worktrees still present: `lives/wick/buffy-main-merge`, `lives/ruan/door-worktree-path-gate`, `lives/sable/door-history-rewrite`.
- Sources still present: `projects/cua_clientside_control/framework/Cargo.toml`, `projects/project-works/build.gradle`, `projects/basement-chat/build.sh`.
- Kept: `orchestration-devkit/target` with the live deployed binary and backups, and `F:/agent_god_build/targets/office` as the active shared target.
- I did not touch any September folder.
- I did not delete a worktree, branch, ticket, probe record or log.
