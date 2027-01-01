# T-BUFFY-0083: Move the office root checkout to main 999a09c2

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0083` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to move the office root checkout to main `999a09c2`. This is its own small act with its own ticket. The ticket is about the checkout, not the hook. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Move the office root checkout to `main` at `999a09c2b0584103130c6cd00567badbd3583b0b` and preserve local changes. Record the `core.hooksPath` override as a one-off for #240 and why. Leave main's hook and pin unchanged. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`. Worktree `lives/wick/root-to-main-0083` and `probes/T-BUFFY-0083/`. The `main` ref on origin. |
| 6. Permitted tools | Door routes for worktree, ticket, commit and push. Git handles the root switch and ref update. GitHub CLI handles issue edit, pull request readback and merge. |
| 7. Source material | Root HEAD `aa0c972a81a3dbe4c8eb01a9f35f81e7eec6b735` and origin main `999a09c2b0584103130c6cd00567badbd3583b0b`. Evidence files are under `probes/T-BUFFY-0083/evidence/` and `probes/T-BUFFY-0082/record.md`. |
| 8. Dependencies | Door binary, release keys and pinned gate `77476e69`. Origin main and the office root working tree. |
| 9. Expected changes | The office root sits on `main` at `999a09c2` with main's hook and checker. Existing local bytes survive. The landing branch carries only `tickets/T-BUFFY-0083.md`. |
| 10. Acceptance criteria | Root `HEAD` is `999a09c2` on branch `main` with hook and checker at pin `77476e69`. No local content is lost. Prose gate has zero findings and the pull request merges only the ticket. |
| 11. Tests and probes | Root precheck, switch verification and preserved-file manifest check. Prose gate at pin `77476e69`. Pull request and merge readback. |
| 12. Evidence requirements | Precheck, collision classification and switch log. Preserved manifest and post-switch check. Gate, pull request and merge records under `probes/T-BUFFY-0083/evidence/`. |
| 13. External side effects | Update local `main` ref and switch the office root checkout. Create one issue, branch and pull request. Merge one ticket file. |
| 14. Required human approvals | Buffy's brief authorizes the root move, ticket, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The root carries many dirty paths, and the move preserves them outside the ticket commit. The #240 override was a one-off because main's hook found old root checker at pin `3de8be73`. Main's hook and pin stay untouched. |
| 17. Completion and refusal conditions | Complete when root is on main `999a09c2` and hook matches main. Preserved changes verify and the ticket merges. Refuse lost file, extra file or prose finding. |
| 18. Links | PR `#240`, issue `#241`, and `probes/T-BUFFY-0082/record.md`. |
| Root move counts | 2931 colliding paths, 102 differing untracked files preserved and 20 tracked modifications preserved. |
| Root move restore | 631 missing main files restored from main. Old local main `701165a4` kept as `main-local-pre-0083`. |
| Root move result | Root on `main` at `999a09c2`. Hook and prose checker match main at pin `77476e69`. |
| Hook run | Main hook ran with no `core.hooksPath` override. `PROSE_FUNDAMENTALS_GATE` named the pin copy. |
| Preservation path | `probes/T-BUFFY-0083/preserved-root-full/` and `probes/T-BUFFY-0083/evidence/root-preserve-full.json`. |
| Prose pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Prose gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Branch | `wick/root-to-main-0083` |
| Worktree | `lives/wick/root-to-main-0083` |
| Worktree excludes | `probes`, `runlogs`, `lives` |
| Merge surface | `tickets/T-BUFFY-0083.md` only. |
| Feeling state | Focused / Careful / Steady |
| Family record | This piece moves the office root checkout to main and records the one-off #240 hook override. |
