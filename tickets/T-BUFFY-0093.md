# T-BUFFY-0093: Decide the large F: items and the 10 GB free-space goal

Status: open (waits for Ala's decision). Author Wick. Buffy asked for this ticket.

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0093` on `systems_orchestration_manager`, date `2027-01-02`. |
| 2. Owner instruction | Buffy asked Wick to mark `T-BUFFY-0057` complete. She also asked for one decision ticket for the large left-in-place items and the 10 GB question. Ala judges the protected September items and the unapproved items. |
| 3. Governing clause | Contract revision `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Record each large left-in-place item, its size, its current state and what Ala must decide. Mark `T-BUFFY-0057` complete. Do not delete any listed item. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/decision-f-space-0093`, `probes/T-BUFFY-0093/`, `probes/T-BUFFY-0057/`, `tickets/T-BUFFY-0057.md` and `tickets/T-BUFFY-0093.md`. |
| 6. Permitted tools | Door routes for `issue`, `ticket`, `worktree`, `commit`, `push`, `ff` and `gate`. GitHub CLI handles pull request readback, merge and issue readback. |
| 7. Source material | `tickets/T-BUFFY-0057.md`, `tickets/T-BUFFY-0058.md`, `probes/T-BUFFY-0057/`, `probes/T-BUFFY-0093/measure-current.log`, `probes/T-BUFFY-0093/measure-remaining.log` and local drive readings. |
| 8. Dependencies | Door binary, release keys, Node and pinned gate `77476e69`. |
| 9. Expected changes | Main carries the new decision ticket and marks `T-BUFFY-0057` complete. The new issue stays open for Ala. |
| 10. Acceptance criteria | The ticket names each large left-in-place item, its size, its state and Ala's decision, and `T-BUFFY-0057` shows complete. Wick deletes no listed item. Gate at pin `77476e69` has `0` findings. |
| 11. Tests and probes | Prose gate at pin `77476e69`, pull request merge readback, ticket status readback, issue readback and path presence readback. |
| 12. Evidence requirements | Gate, pull request, merge and issue records under `probes/T-BUFFY-0093/evidence/`. |
| 13. External side effects | Create one issue, one branch and one pull request. Merge two ticket files. The issue stays open for Ala. |
| 14. Required human approvals | Buffy's brief authorizes the completion change and the decision ticket. Ala's item choices wait in this ticket. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | `F:/ala-cities-target` is absent now and `T-BUFFY-0058` records its approved removal on `2026-12-30`. `F:/agent_god_build/civ_world` measured `0 MB` with `2` files now, while `T-BUFFY-0057` recorded `9.71 GB`. Sizes change over time. |
| 17. Completion and refusal conditions | This ticket lands when the decision ticket and the `T-BUFFY-0057` completion merge. The decision issue stays open until Ala answers. Refuse deletion of any listed item without Ala's word. |
| 18. Links | `T-BUFFY-0057`, `T-BUFFY-0058`, `probes/T-BUFFY-0057/space-cleanup-0057.md` and `probes/T-BUFFY-0093/`. |
| Branch | `wick/decision-f-space-0093` |
| Worktree | `lives/wick/decision-f-space-0093` |
| Merge surface | `tickets/T-BUFFY-0057.md` and `tickets/T-BUFFY-0093.md` |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Alert / Waiting |
| Family record | This piece records the F: space choices for Ala and marks the cleanup ticket complete. |

## What Ala must decide

Ala reads the table below and tells Wick which items she approves for removal or cleanup. Wick deletes no item in this table without her word. This ticket waits.

| Item | Current reading | Earlier record and state | What Ala must decide |
| --- | --- | --- | --- |
| `F:/ala-cities-target` | absent | `T-BUFFY-0057` listed about `33.30 GB` as a protected September target. `T-BUFFY-0058` records its approved removal on `2026-12-30` and a return of `13,348,364,288` bytes (`12.43 GiB`). | Confirm the removal or ask for a rebuild from the source path in `T-BUFFY-0058`. |
| `F:/agent_god_build/civ_world` | `0 MB`, `2` files | `T-BUFFY-0057` recorded `9.71 GB`. `T-PERRIN-0003` says its generator is not confirmed and Ala did not approve removal. | Keep it or approve removal. |
| `F:/planet-shploingus-target` | `13,617.2 MB`, `35,986` files | Active target folder set by `/f/planet-shploingus/.cargo/config.toml`. Belongs to another project outside this folder. | Keep it or approve cleanup. |
| `F:/shploingus-target` | `5,470.6 MB`, `10,252` files | Target folder of another project, dated `2026-12-17`. Outside this folder. | Keep it or approve cleanup. |
| `F:/Documents/popit-build` | `13,409.1 MB`, `11,096` files | Build folder of another project outside this folder. No agreement recorded in `T-BUFFY-0057`. | Keep it or approve cleanup. |
| `F:/Documents/popit-install` | `858.6 MB`, `5,800` files | Install folder of another project outside this folder. No agreement recorded in `T-BUFFY-0057`. | Keep it or approve cleanup. |
| `F:/Documents/build_windows_x64_vc17_Release` | `0.7 MB`, `23` files | Build folder of another project outside this folder. No agreement recorded in `T-BUFFY-0057`. | Keep it or approve cleanup. |
| `F:/Temp` | top-level files `914,281,381` bytes and `1,268` subfolders, total not measured | Holds live tool process folders and random temp files. Outside this folder. | Name which temp content is safe to clear. |
| `F:/Documents/astro` | `59.8 MB`, `353` files | September folder dated `2026-09-23`. Left in place. | Keep it or approve cleanup. |
| `F:/Documents/cache` | `12.6 MB`, `84` files | September folder dated `2026-09-23`. Left in place. | Keep it or approve cleanup. |
| `F:/Documents/exports` | `0 MB`, `0` files | September folder dated `2026-09-23`. Left in place. | Keep it or approve cleanup. |
| `F:/Documents/browser_profiles` | `0 MB`, `1` file | September folder dated `2026-09-23`. Left in place. | Keep it or approve cleanup. |
| `F:/shploingus-msvc-probe` | `757.1 MB`, `917` files | September folder dated `2026-09-24`. Left in place. | Keep it or approve cleanup. |
| `F:/ala-cities-temp` | `0 MB`, `1` file | September test saves dated `2026-09-29`. Left in place. | Keep it or approve cleanup. |
| `F:/Documents/systems_orchestration_manager/lives` | not fully measured | Holds registered worktrees, probe pictures and other files. `T-BUFFY-0057` counted `51` registered worktrees at that time. Buffy's limit says do not delete a worktree. | Decide whether any non-owner worktrees may go. |

## Kept in use

| Item | Size | Why it stays |
| --- | --- | --- |
| `orchestration-devkit/target` | `458.6 MB` | Holds the live deployed door binary and its backups. |
| `F:/agent_god_build/targets/office` | `891.9 MB` | Active family shared target used by builds. |
| `projects/project-works` sources and wrapper | not measured | Sources stay after the cache removal. |

## The 10 GB question

| Reading | Free bytes | df -h | Source |
| --- | --- | --- | --- |
| Before `T-BUFFY-0057` cleanup | `1,342,967,808` | `1.3G` | `T-BUFFY-0057` |
| After `T-BUFFY-0057` cleanup | `2,081,619,968` | `2.0G` | `T-BUFFY-0057` |
| After `T-BUFFY-0058` removal | `15,311,478,784` | `15G` | `T-BUFFY-0058` |
| Current reading on `2027-01-02` | `5,099,200,512` | `4.8G` | `df -B1 .` |

The first cleanup returned about `0.69 GiB` and did not reach the 10 GB goal.

The later approved removal returned about `12.43 GiB`. The current free space is below the goal again.

Should the 10 GB goal stay as a target? Which listed items may Wick remove to reach it?

## Waiting state

This issue stays open until Ala answers. Wick does not delete any listed item in the meantime. Wick records the answer in this ticket and then closes the issue.
