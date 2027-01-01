# T-BUFFY-0084: Add the Ember archive and label merge entry to the archive record

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0084` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to add one short entry to the branch archive record on main. The entry has one line for the Ember archive and one line for the label merge. Each line carries its shas. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Add two late rows to `docs/2027-01-01-som-branch-archive.md`. One row records the Ember archive and its tip sha. One row records the label merge and its shas, and names Ember as owner in issue `#238`. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/branch-archive-entry-0084`, and `probes/T-BUFFY-0084/`. |
| 6. Permitted tools | Door routes for ticket, worktree, commit and push. GitHub CLI handles issue edit, pull request readback and merge. |
| 7. Source material | Origin main `b244c4ab062f57b6384e14ebcf3c85b8e328d975`, `docs/2027-01-01-som-branch-archive.md`, issue `#238`, and `probes/T-BUFFY-0082/record.md`. |
| 8. Dependencies | Door binary, release keys and pinned gate `77476e69`. Origin main and GitHub issue `#238`. |
| 9. Expected changes | The archive record carries two late rows on main. Issue `#238` names Ember as branch owner and stays unassigned. The landing branch carries the record file and the ticket only. |
| 10. Acceptance criteria | Both late rows carry their shas. Issue `#238` names Ember and has no assignee. Prose gate has zero findings and the pull request merges two files. |
| 11. Tests and probes | Prose gate at pin `77476e69`. Issue readback and pull request merge readback. |
| 12. Evidence requirements | Gate, issue, issue edit, pull request and merge records under `probes/T-BUFFY-0084/evidence/`. |
| 13. External side effects | Edit issue `#238` and create one issue, branch and pull request. Merge two files on main. |
| 14. Required human approvals | Buffy's brief authorizes the record edit, issue edit, ticket, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | Issue `#152` stays open. Main's hook and pin stay untouched. The archived Ember chain still does not land. |
| 17. Completion and refusal conditions | Complete when the record rows and issue owner line are in place and the pull request merges. Refuse extra files or prose findings. |
| 18. Links | Issue `#243`, issue `#238`, PR `#240`, and `probes/T-BUFFY-0082/record.md`. |
| Record file | `docs/2027-01-01-som-branch-archive.md` |
| Merge surface | `docs/2027-01-01-som-branch-archive.md` and `tickets/T-BUFFY-0084.md` |
| Branch | `wick/branch-archive-entry-0084` |
| Worktree | `lives/wick/branch-archive-entry-0084` |
| Worktree excludes | `probes`, `runlogs`, `lives` |
| Issue edit | Issue `#238` names Ember as branch owner. It stays unassigned. |
| Feeling state | Focused / Careful / Glad |
| Family record | This piece adds the Ember archive and label merge lines to the branch archive record on main. |
