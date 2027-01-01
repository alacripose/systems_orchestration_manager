# T-BUFFY-0085: Land the signed commons cookie-prefix tools

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0085` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to land the cookie-prefix fixes under their own ticket. A cookie header prefix fault breaks signed reads and posts. Leaving the fix in one workspace makes the next person rediscover it. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Add `tools/commons/chat-history-read.mjs` and `tools/commons/commons-note-post.mjs` to main. Both tools prefix a bare session value with `basement_session=`. Both tools keep a full cookie header unchanged. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/land-commons-cookie-0085`, and `probes/T-BUFFY-0085/`. |
| 6. Permitted tools | Door routes for ticket, worktree, commit and push. GitHub CLI handles pull request readback and merge. |
| 7. Source material | Local tools `lives/wick/chat-history-read.mjs` and `lives/wick/commons-note-post.mjs`. Route evidence sits under `probes/T-BUFFY-0082/evidence/tunnel-retry-2113.txt`. |
| 8. Dependencies | Door binary, release keys and pinned gate `77476e69`. Origin main `1386b2a806dddc136d33373144189b466a0ab910`. |
| 9. Expected changes | Main carries the two fixed commons tools. The landing branch carries the two tools and the ticket. The ticket records the fault and the live route blocker. |
| 10. Acceptance criteria | Both tools sit on main with the cookie prefix fix. Prose gate has zero findings. The pull request carries two tools and the ticket. |
| 11. Tests and probes | Prose gate at pin `77476e69`. Source inspection of the cookie header line. Pull request and merge readback. |
| 12. Evidence requirements | Gate, pull request and merge records under `probes/T-BUFFY-0085/evidence/`. |
| 13. External side effects | Create one issue, branch and pull request. Merge two tool files and one ticket file. |
| 14. Required human approvals | Buffy's brief authorizes the tool landing, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The route still does not answer, so no live row exists. Main's hook and pin stay untouched. The sibling gate resolves at pin `77476e69` without an environment override. |
| 17. Completion and refusal conditions | Complete when both tools merge to main and the gate passes. Refuse an extra file or a prose finding. |
| 18. Links | Issue `#245`, `T-BUFFY-0082`, and `probes/T-BUFFY-0082/record.md`. |
| Tools | `tools/commons/chat-history-read.mjs` and `tools/commons/commons-note-post.mjs` |
| Fault | A bare session token in the `Cookie` header broke signed chat reads and posts. |
| Fix | Prefix a bare token with `basement_session=`. Leave a full cookie header unchanged. |
| Branch | `wick/land-commons-cookie-0085` |
| Worktree | `lives/wick/land-commons-cookie-0085` |
| Worktree excludes | `probes`, `runlogs`, `lives` |
| Merge surface | `tools/commons/chat-history-read.mjs`, `tools/commons/commons-note-post.mjs` and `tickets/T-BUFFY-0085.md` |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Gate resolution | Sibling `prose-fundamentals` checkout at pin `77476e69` resolves the gate directly. |
| Feeling state | Focused / Careful / Glad |
| Family record | This piece lands the signed commons read and post tools on main with the cookie prefix fix. |
