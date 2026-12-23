# T-RUAN-0038 to T-RUAN-0041 breach rows

| Row | Path | Raw act | Rule broken | Why |
|---|---|---|---|---|
| B1 | `lives/ruan/build/t40-prep/*.js` | `write_file` creation | `work-outside-devkit` | Helper scripts landed in scratch without the door. |
| B2 | `lives/ruan/build/t40-prep/final-T-RUAN-*.md` and `record-T-RUAN-*.md` | `write_file` draft creation | `work-outside-devkit` | Draft files landed in scratch without the door. |
| B3 | `lives/ruan/build/t40-prep/*.js` runs through `node` | `fs.readFileSync` and `fs.writeFileSync` on drafts, claims, proofs and receipts | `work-outside-devkit` | Node read and wrote scratch paths straight from disk. |
| B4 | `lives/ruan/build/t40-prep/*.log` and `t40-*.json` | shell `grep`, `tail`, `head`, `sed`, `cat` and `node` reads | `read-outside-devkit` | Shell reads bypassed the door. |
| B5 | `lives/ruan/build/t40-prep/t40-selftest.log` and saved answers | shell redirect and `node` writes | `work-outside-devkit` | Scratch receipts landed outside the door. |
| B6 | `lives/ruan/build/t40-prep/*` and worktree source | plain `read_files` and `code_search` reads | `read-outside-devkit` | Plain reads bypassed the door. |
| B7 | `lives/ruan/remove-declared-tree/projects` | `node` junction creation and removal | `work-outside-devkit` | The temporary build junction bypassed the door. |
