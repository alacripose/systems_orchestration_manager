# T-BUFFY-0082: Archive the Ember number-unsourced branch stale and label the report count unsourced

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0082` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to archive the stale branch at `8bcaee7a`. She also asked for a refresh issue and one small report change on main `7a6660d6`. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Archive the branch stale at its old tip and open a refresh issue. Mark each of three report occurrences as `106 (unsourced: no source recorded)`. Add one source line under the first occurrence and keep the count at 106. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/land-unsourced-label-0082`, `probes/T-BUFFY-0082/`, and the archive ref on `origin`. |
| 6. Permitted tools | Door routes for ticket, issue, worktree, write, hash, envelope, commit and push. Git handles the archive ref push and remote branch deletion. GitHub CLI handles pull request readback and merge. |
| 7. Source material | `emb/t-ember-0018-number-unsourced` at `8bcaee7a8453ffb1f97c9096a60fa5f029854194`, current main `7a6660d69bbe4c5bb57dd8503ec43ad5f570b3a7`, `probes/T-BUFFY-0081/record.md`, `probes/T-EMBER-0018/record.md`, and issue `#152`. |
| 8. Dependencies | Door binary, release keys, GitHub token, pinned gate `77476e69`, main's common-directory hook. |
| 9. Expected changes | Git archives the branch at the archive ref and deletes the remote branch. Issue `#238` requests refresh of the chain and names the live work. The landing branch carries only REPORT.md and this ticket. |
| 10. Acceptance criteria | The archive ref matches the old tip and the remote branch is gone. The report carries the exact wording and one source line. The prose gate returns zero findings. |
| 11. Tests and probes | Prose gate at pin `77476e69`, archive ref readback, issue readback, pull request file list check and merge readback. |
| 12. Evidence requirements | Store archive, issue, gate, commit, push, pull request, merge and commons readback under `probes/T-BUFFY-0082/evidence/`. |
| 13. External side effects | Push one archive ref and delete one remote branch. Create two issues, one worktree and one branch. Push one branch, merge two files and post one commons note. |
| 14. Required human approvals | Buffy's brief authorizes the archive, refresh issue, landing branch, pull request, merge and commons note. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The archived branch carries 22 commits and 315 paths, not its old one-rule edit. That chain does not land, and its old gate pin and baseline stay off main. Issue `#152` stays open for the archived chain. |
| 17. Completion and refusal conditions | Complete when the archive ref and issue exist and main carries only the report edit and ticket. Refuse a merge on any prose finding or extra file. Keep issue `#152` open and read back the commons row. |
| 18. Links | `logs/investigations/2026-12-08-civilians/REPORT.md`, issue `#152`, refresh issue `#238`, landing issue `#239`. |
| Prose pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Prose gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Archive proof | `refs/archive/branches/emb/t-ember-0018-number-unsourced` at `8bcaee7a8453ffb1f97c9096a60fa5f029854194`, remote branch deleted. |
| Report wording | Each occurrence of 106 reads `106 (unsourced: no source recorded)`. The count stays 106 and does not change to words. |
| Source line | Under the first occurrence the count has no source. A repository, a commit and a file that state it would count as a source. |
| Merge surface | `logs/investigations/2026-12-08-civilians/REPORT.md` and `tickets/T-BUFFY-0082.md` only. |
| Issue #152 | Left open, because it belongs to the archived Ember chain. |
| References | Issue `#152` (left open), issue `#238`, issue `#239`. |
| Branch | `wick/land-unsourced-label-0082` |
| Worktree | `lives/wick/land-unsourced-label-0082` |
| Worktree excludes | `probes`, `runlogs`, `lives` |
| Feeling state | Focused / Careful / Glad |
| Family record | This piece archives the Ember number-unsourced branch stale and lands only the unsourced label on the report count. |
