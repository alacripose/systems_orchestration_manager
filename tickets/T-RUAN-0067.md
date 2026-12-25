# T-RUAN-0067 Live-door table edit on the 0049 lane

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Lane

| Field | Value |
| --- | --- |
| Lane owner | Ruan |
| Branch | `ruan/t-ruan-0053-shared-write-cas` |
| Worktree | `lives/ruan/t-ruan-0049-install-route` |

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0067`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Commit the 0049 live-door table edit on its lane under this ticket. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Commit the live-door program table edit on its lane worktree and name the lane owner in the record. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write` and `replace` routes. Door `envelope`, `script`, `gate`, `commit` and `push` routes. |
| 7. Branch and worktree | `ruan/t-ruan-0053-shared-write-cas`, `lives/ruan/t-ruan-0049-install-route` |
| 8. Source material | `orchestration-devkit/scope/programs.json`, prior record `probes/T-RUAN-0065/record.md` and the live door. |
| 9. Dependencies | Live door program table, lane worktree, prose writers and pinned gate. |
| 10. Expected changes | Only the live-door program table edit lands with the ticket, record and gate receipt. |
| 11. Acceptance criteria | The table digest stays `blake3:fe227346123587b1dd5b9102aeb909e7a92db9c5d66521b423f1e7843b3d3cc5`. The commit stages only allowed paths. The lane owner is Ruan. |
| 12. Tests and probes | Digest check before and after commit, staged path check and prose gate. |
| 13. Evidence requirements | Table digest, ticket digest, record, gate receipt, commit result and push result. |
| 14. External side effects | One branch commit and push. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | Other dirty files in the worktree stay unstaged. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| 18. Completion and refusal conditions | The table edit commits and pushes on the lane. Stop on any foreign staged path or prose refusal. |

## One: docket

This ticket owns the live-door program table edit in the lane worktree. Ruan is the lane owner. The edit updates the declared program table rows named in the prior ticket.

## Two: scope

| Path | Change |
| --- | --- |
| `lives/ruan/t-ruan-0049-install-route/orchestration-devkit/scope/programs.json` | Carries the live-door table edit. |
| `lives/ruan/t-ruan-0049-install-route/tickets/T-RUAN-0067.md` | This ticket. |
| `lives/ruan/t-ruan-0049-install-route/probes/T-RUAN-0067/record.md` | The record naming the lane owner. |
| `lives/ruan/t-ruan-0049-install-route/probes/T-RUAN-0067/gate-prose.json` | The pinned prose gate receipt. |