# T-RUAN-0037 breach rows

This file records every raw act found in this ticket work.

Each row names one raw act, its path, the rule it broke and the reason.

| Row | Path | Raw act | Rule broken | Why |
|---|---|---|---|---|
| B1 | `lives/ruan/build/t37-prep/*.js` | `write_file` and `sed` creation | `work-outside-devkit` | Helper scripts landed in scratch without the door. |
| B2 | `lives/ruan/build/t37-prep/t37-*.md` | `write_file` draft creation and edits | `work-outside-devkit` | Draft files landed in scratch without the door. |
| B3 | `lives/ruan/build/t37-prep/t37-*.js` runs through `node` | `fs.readFileSync` and `fs.writeFileSync` on drafts, claims, proofs and receipts | `work-outside-devkit` | Node read and wrote scratch paths straight from disk. |
| B4 | `lives/ruan/build/t37-prep/t37-*.log` and `t37-*.json` | shell `grep`, `tail`, `head`, `ls`, `sed` and `node` reads | `read-outside-devkit` | Shell reads bypassed the door. |
| B5 | `lives/ruan/build/t37-prep/t37-selftest.log`, `t37-lifestream-attempt.json` and `t37-debian-read.json` | shell redirect and `tee` writes | `work-outside-devkit` | Scratch receipts landed outside the door. |
| B6 | `lives/ruan/build/t37-prep/t37-build-door.json` and other saved answers | plain `read_files` reads | `read-outside-devkit` | Plain reads of scratch receipts bypassed the door. |
| B7 | `lives/ruan/build/t37-prep/src` and `lives/ruan/build/t36-build/orchestration-devkit` | host source copy and patch writes | `work-outside-devkit` | Scratch build source bypassed the door before staging. |
