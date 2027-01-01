# T-BUFFY-0086: Refresh the prose-fundamentals checkout to pin 77476e69

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0086` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to refresh the sibling `prose-fundamentals` checkout to pin `77476e69` under its own ticket. The gate must resolve at the pin itself instead of an environment variable that can point anywhere. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Move the sibling `F:/Documents/prose-fundamentals` checkout from `3de8be73c521526792cc28bd4ebb726b8dbbe13e` to pin `77476e696bc6bdc3ec25877cd39534a2220542c2`. Preserve its local README edit under the office probe directory. Prove the root checker resolves the sibling gate without `PROSE_FUNDAMENTALS_GATE`. |
| 5. Authorized roots | Sibling root `F:/Documents/prose-fundamentals`, office worktree `lives/wick/refresh-prose-pin-0086`, and `probes/T-BUFFY-0086/`. |
| 6. Permitted tools | Git for the checkout. Door routes for ticket, worktree, commit and push. GitHub CLI handles pull request readback and merge. |
| 7. Source material | Sibling HEAD `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, sibling pin `77476e696bc6bdc3ec25877cd39534a2220542c2`, and root `tools/prose_check.py`. |
| 8. Dependencies | Sibling git remote `origin`, office door binary, release keys and pinned gate `77476e69`. |
| 9. Expected changes | The sibling checkout sits at pin `77476e69` with gate sha `14b81541`. The root checker resolves that gate with no environment override. The landing branch carries the ticket only. |
| 10. Acceptance criteria | Sibling HEAD is `77476e696bc6bdc3ec25877cd39534a2220542c2`. Sibling gate sha is `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7`. The root gate reports zero findings without the override and the pull request merges only the ticket. |
| 11. Tests and probes | Sibling HEAD and sha readback. Clean gate run with `PROSE_FUNDAMENTALS_GATE` unset. Prose gate at pin `77476e69`. |
| 12. Evidence requirements | Sibling before and after record, backup manifest, and gate, pull request and merge records under `probes/T-BUFFY-0086/evidence/`. |
| 13. External side effects | Move the sibling checkout to pin `77476e69`. Create one issue, branch and pull request. Merge one ticket file. |
| 14. Required human approvals | Buffy's brief authorizes the checkout move, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | Sibling issue `#8` and ticket `PROSE-0002` name the older pin `3de8be73` and stay open. Sibling untracked worktrees and tickets stay in place. Main's hook and pin stay untouched. |
| 17. Completion and refusal conditions | Complete when the sibling sits at the pin and the root gate resolves it without the override. Refuse a lost local byte or a prose finding. |
| 18. Links | Issue `#246`, sibling issue `#8`, sibling ticket `PROSE-0002`, and `probes/T-BUFFY-0082/record.md`. |
| Sibling root | `F:/Documents/prose-fundamentals` |
| Before | HEAD `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, gate sha `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| After | HEAD `77476e696bc6bdc3ec25877cd39534a2220542c2`, gate sha `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Preserved local file | `probes/T-BUFFY-0086/preserved-prose-fundamentals/README.md` and `README.local.patch` |
| Resolve check | Root `tools/prose_check.py` used the sibling gate without `PROSE_FUNDAMENTALS_GATE` and reported `0` findings. |
| Branch | `wick/refresh-prose-pin-0086` |
| Worktree | `lives/wick/refresh-prose-pin-0086` |
| Worktree excludes | `probes`, `runlogs`, `lives` |
| Merge surface | `tickets/T-BUFFY-0086.md` only |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Careful / Glad |
| Family record | This piece refreshes the sibling prose-fundamentals checkout to the gate pin and proves direct gate resolution. |
