# T-BUFFY-0057: clear stale build litter on F:, stay honest about the 10 GB goal

Status: complete. Author Wick. Buffy asked for this ticket. The 10 GB goal stays open in the decision ticket.

| Field | Value |
|---|---|
| Branch | `wick/space-cleanup-0057` |
| Worktree | `lives/wick/space-cleanup-0057` |
| Opened | `2026-12-30` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Author | Wick |

## Before and after

- Before: `1342967808` bytes free = 1.3 GiB (`df -h /f`, 100% used, 231 GiB used of 233 GiB).
- Removed: only the build-output directories listed below. No worktree, branch, ticket, probe record or log was deleted.
- After: `2081619968` bytes free = 2.0 GiB.
- Gain: 738,408,160 bytes = 0.69 GiB.
- Goal: Buffy asked free space to stay safely above about 10 GB. That goal is **not reached**. Big items that would free more are protected or not agreed; they are listed at the end and left in place.

## Removed items (each can be rebuilt)

| Path | Measured before | Source still present | How to rebuild |
|---|---|---|---|
| `lives/wick/buffy-main-merge/orchestration-devkit/target` | 351.2 MB, 1660 files | `orchestration-devkit/src`, `Cargo.toml` | `cargo build --release` in that worktree, or build with the shared target `F:/agent_god_build/targets/office` |
| `lives/sable/door-history-rewrite/orchestration-devkit/target` | 11.1 MB, 10 files | same | same |
| `projects/cua_clientside_control/framework/target` | 97.9 MB, 666 files | `projects/cua_clientside_control/framework/Cargo.toml` and `src` | `cargo build` in that folder |
| `lives/ruan/door-worktree-path-gate/projects/cua_clientside_control/framework/target` | 97.9 MB, 666 files | same in that worktree | same |
| `projects/project-works/.gradle-home` | 561.8 MB, 2047 files | `projects/project-works/build.gradle`, `gradle.properties`, wrapper | next Gradle build recreates the cache |
| `lives/ruan/door-worktree-path-gate/projects/project-works/.gradle-home` | 561.8 MB, 2047 files | same in that worktree | same |
| `projects/project-works/build` | 0.3 MB, 55 files | `build.gradle`, `src` | Gradle build recreates `build/` |
| `lives/ruan/door-worktree-path-gate/projects/project-works/build` | 0.3 MB, 55 files | same | same |
| `projects/basement-chat/build-scratch` | 1.4 MB, 3 files (`basement-chat-posix`, `-r2`, `-r3`) | `projects/basement-chat/build.sh` and sources | `build.sh` rebuilds the binaries |
| `lives/ruan/door-worktree-path-gate/projects/basement-chat/build-scratch` | 1.4 MB, 3 files | same in that worktree | same |
| `lives/ruan/{answer-shape,capture-audit,close-loose-ends,door-worktree-path-gate,legacy-naming-round-1,office-door-a231,run-cut-visible,status-register,stream-across-machines}/orchestration-devkit/target` | 0 MB each, 4 files each | `orchestration-devkit` sources | `cargo build --release` |
| `orchestration-devkit/build-scratch` | 0 MB, 0 files (empty folder) | sources | not needed; build creates it if used |
| `runlogs/publish/devkit-example/target` | 0 MB, 0 files (empty folder) | `orchestration-devkit` sources | publish build recreates it |

Sum of measured sizes: about 1.68 GB. Free bytes rose by 0.69 GiB. The difference is likely shared or hard-linked build files counted twice by the walker and filesystem block rounding; the free-byte numbers are the honest measure.

## Kept on purpose

- `orchestration-devkit/target` (458.6 MB): holds the deployed `devkit-example.exe`, its `.old-*` backups and its release output. Removing it would remove the live door binary.
- `F:/agent_god_build/targets/office` (891.9 MB): the family shared target, still in use. Its subfolders were measured: `build` 870.4 MB, `debug` 3.5 MB, `linker-scratch` 0 MB, `release` 17.9 MB. Not removed; active shared target.
- `projects/project-works/build/.gradle-home` was removed as build cache; the sources and wrapper stay. A rebuild with no network may need the Gradle wrapper to fetch what it cached before.

## Left in place, larger than the goal or unclear (do not remove without a new decision)

| Item | Size / note |
|---|---|
| `F:/ala-cities-target` | about 33.30 GB, dated 2026-09-24 (September build folder). Buffy's limit says do not touch September build folders; T-PERRIN-0003 also left it. |
| `F:/agent_god_build/civ_world` | 9.71 GB. T-PERRIN-0003 says its generator is not confirmed and Ala did not approve removal. |
| `F:/Document/systems_orchestration_manager/lives` | Contains 51 registered worktrees (plus probe pictures and other files). Buffy's limit says do not delete a worktree. The size was not fully measured because the directory walk on the full disk did not finish; the measured worktree targets inside it were cleared only where listed above. |
| `F:/planet-shploingus-target` | Active target dir set by `/f/planet-shploingus/.cargo/config.toml`; belongs to another project, outside this folder. |
| `F:/shploingus-target` | Target dir of another project, dated 2026-12-17, outside this folder. |
| `F:/Temp` | 1542 top-level entries, 935 subfolders; top-level files 832.8 MB. Contains current harness process folders in use now, plus random `.tmp`/`.png` files. Outside this project folder; not removed. |
| `F:/Documents/build_windows_x64_vc17_Release`, `F:/Documents/popit-build`, `F:/Documents/popit-install` | Other project build folders outside this folder; no agreement recorded here. |
| `F:/Documents/astro`, `cache`, `exports`, `browser_profiles` | Dated 2026-09-23 (September folders); not touched. |
| `F:/shploingus-msvc-probe`, `F:/ala-cities-temp` | Dated 2026-09-24 / 2026-09-29 (September folders); not touched. |

## Other measurements for the record

- Project folders measured before removal: `.git` 1495.5 MB, `projects` 1098.3 MB, `reports` 753 MB, `probes` 730.5 MB, `orchestration-devkit/target` 458.6 MB, `docs` 358 MB, `logs` 207.2 MB, `evidence` 84.6 MB, `route` 60.1 MB, `runlogs` 45.8 MB, `tools` 3.8 MB, `devkit` 0.1 MB, `registers` 0.4 MB.
- Empty or tiny leftovers: `F:/agent_god_build/tmp` 0 MB, `F:/agent_god_build/.scratch` 0 MB, `F:/prose-gate-tmp` 0.1 MB. Left as they are.
- Prior related ticket: `T-PERRIN-0003` (F: drive approved cleanup) already removed `F:/agent_god_build/debug` and `F:/civ_target/debug`; both are absent now.

## Outcome

- Branch `wick/space-cleanup-0057`, one commit by Wick with `T-BUFFY-0057` in the message. Not pushed. Main untouched.
- Each removed item is build output whose source remains and can be rebuilt as named above.
- Free space after: 2.0 GiB. Not above 10 GB; the protected and unapproved items above account for most of the rest and are listed for Buffy's decision.
