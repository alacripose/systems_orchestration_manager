# T-RUAN-0042 breach rows

| Row | Path | Raw act | Rule broken | Why |
|---|---|---|---|---|
| B1 | `lives/ruan/build/t41-prep/*.js` | `write_file` creation | `work-outside-devkit` | Helper scripts landed in scratch without the door. |
| B2 | `lives/ruan/build/t41-prep/*.md` and `*.claim.txt` and `*.proof.json` | `write_file` and node writes | `work-outside-devkit` | Drafts, claims and receipts landed outside the door. |
| B3 | `lives/ruan/build/t41-prep/*.js` runs through `node` | `fs.readFileSync` and `fs.writeFileSync` on scratch drafts and saved answers | `work-outside-devkit` | Node read and wrote scratch paths straight from disk. |
| B4 | `lives/ruan/build/t41-prep/t41-selftest.log` and saved answers | shell redirect and shell reads | `read-outside-devkit` | Shell reads and writes bypassed the door. |
| B5 | worktree source and office files | plain `read_files` and `code_search` reads | `read-outside-devkit` | Plain reads bypassed the door. |
| B6 | `lives/ruan/remove-declared-tree/projects` | node junction creation and removal | `work-outside-devkit` | The build junction bypassed the door. |
| B7 | `lives/ruan/build/t41-prep/fixtures/locked` | old door `worktree --remove` on a test fixture | `gate-worktree-force` | The test fixture cleanup used the old force route, not the new safe route. |
| B8 | tree counts and sizes | shell `du`, `ls`, `wc`, `git status` reads | `read-outside-devkit` | Diagnostics read the disk and git directly. |

No handed worktree removal used a shell fallback.

No act removed a shared office target.

The three handed removals used `worktree-remove` through the door.
