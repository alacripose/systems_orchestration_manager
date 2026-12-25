# T-RUAN-0061 worktree --exclude archive refusal

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0061`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-24 to land the archive exclude repair and delete the stale branch. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17, 18 and 42 |
| 4. Exact objective | Make every worktree add leave `tickets/archive` out. Honor each exclude and clean the fresh branch after a failed checkout. Delete the stale branch `ruan/t-ruan-0059-door-patch` through the door. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write` and `write` routes. Door `replace`, `envelope`, `run`, `script`, `record`, `gate` and `ticket` routes. Door `worktree`, `branch-delete`, `commit`, `push` and `retire` routes. |
| 7. Source material | `tickets/T-RUAN-0059.md`, `probes/T-RUAN-0060/record.md` and the two Hesper tickets. Door worktree route source. |
| 8. Dependencies | Live office door, candidate door binary, git sparse-checkout, release keys and free space on F: |
| 9. Expected changes | The route adds `tickets/archive` to every worktree add exclude list. The plain `--add --branch --base` path honors `--exclude`, stays sparse and cleans a failed branch. The door deletes the stale branch `ruan/t-ruan-0059-door-patch` through `branch-delete`. |
| 10. Acceptance criteria | A test add with `tickets/archive` excluded leaves the archive absent. A written archive path refuses `worktree-exclude-not-applied`, and a failed add removes its fresh branch. No unrelated route changes. |
| 11. Tests and probes | Door read and search of the worktree route. One real add on scratch branch `ruan/t-ruan-0061-scratch-proof` at `lives/ruan/t-ruan-0061-scratch-proof`. Candidate selftest rows for the default exclude, then remove the scratch worktree and branch. |
| 12. Evidence requirements | Ticket digest, refusal row with exact text, directory listing, branch status and free bytes before and after. |
| 13. External side effects | One test worktree and branch under `lives/ruan/` during the proof. Branch `ruan/t-ruan-0057-llvm-install` carries the commit and push, and the candidate rebuild sits in the shared target. The live door stays unchanged. |
| 14. Required human approvals | Buffy instruction of 2026-12-24 names the stale branch delete and the scratch proof. |
| 15. Delegation permissions | None |
| 16. Known risks and unresolved matters | The archive folder holds many files. Sparse patterns must match the folder, not one file. F: free space stays under two gigabytes. |
| 17. Completion and refusal conditions | Complete when the test add leaves archive paths out and a failed add cleans its branch. Refuse work on `main` or `master`. |

## Exact refusal text

The failed worktree add ran from the office root. The command excluded most heavy folders. It did not exclude the archive folder.

The command excluded projects, lives, logs, runlogs, evidence, artifacts, docs, legacy-devkit and registers. It also excluded build, a probe build folder and one upload scratch path, but not the archive folder.

The door refused with `worktree-add-failed`. The output began with `Preparing worktree` and an update line. It wrote many lines of this shape under the archive folder.

| Exact line |
| --- |
| `error: unable to write file tickets/archive/OPENLOCK-OWNER-0941.md` |
| `error: unable to write file tickets/archive/OPENLOCK-OWNER-0987.md` |
| `error: unable to write file tickets/archive/SHPLOINGUS-OWNER-0681.md` |
| `error: unable to write file tickets/archive/SHPLOINGUS-OWNER-0773.md` |
| `error: unable to write file tickets/archive/TESTPORT1-OWNER-1397.md` |
| `error: unable to write file tools/prose_check.py` |
| `Updating files: 100% (4721/4721), done.` |
| `fatal: Could not reset index file to revision HEAD.` |

The door left a stale branch in the office repo. The worktree folder does not exist.

| Stale branch item | Value |
| --- | --- |
| Branch | `ruan/t-ruan-0059-door-patch` |
| Commit | `69c76670c32020be27f2054de11e191f5e9bcd5e` |

The add path had no archive exclude pattern. Git tried to write the archive and failed on space.

The route should leave the archive out by name. It should keep the fresh branch clean when checkout fails.

## Lanes blocked by this refusal

| Lane | Ticket | Effect |
| --- | --- | --- |
| Ruan | `T-RUAN-0059` | The add failed on archive paths and left only a stale branch. I could not use that fresh worktree. |
| Hesper | `T-HESPER-0002`, `T-HESPER-0004` | Her worktree add tries the full office checkout. It fails near the middle on a project input file with an unable to write error. The route lacks a repo selector and a reliable exclude path. |

## Request

Make the worktree add route honor every exclude even when the pattern names a folder with many files. Add the archive folder to the sparse defaults for ordinary agent worktrees.

Name the refusal when an excluded path still reaches disk. Remove the fresh branch when checkout fails. Let Ruan and Hesper retry their worktree adds.

## Landing scope

The repair covers both add routes with one sparse flow. Every add excludes `tickets/archive` by default. An explicit exclude still needs its pattern named in the ticket.

A failed add removes the partial worktree, its registration and the fresh branch. The route keeps a branch that existed before it ran. The route never deletes `main` or `master`.

The door deletes the stale branch named in the clause table through the door. Its commit `69c76670c32020be27f2054de11e191f5e9bcd5e` stays in branch history.