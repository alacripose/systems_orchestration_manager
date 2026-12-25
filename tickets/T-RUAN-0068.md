# T-RUAN-0068 Remove the leftover probe file

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0068`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Remove the leftover probe file through a ticket. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Remove the leftover probe file through the door remove route and show the removal. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write` and `replace` routes. Door `envelope`, `script`, `gate`, `remove`, `commit` and `push` routes. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | Leftover file `probes/T-RUAN-0064/probe-write-test.txt`, prior record `probes/T-RUAN-0064/record.md` and ticket `T-RUAN-0065`. |
| 9. Dependencies | Door remove route, release keys, prose writers and pinned gate. |
| 10. Expected changes | The door removes the leftover probe file. The ticket, record, gate receipt and removal evidence land on the branch. |
| 11. Acceptance criteria | The file is absent and the remove result holds. The stored digest matches `blake3:5d8a583fc5861f86043796eefee5ce9e3c537b5f30f29431c0dd26c12a91a118`. No other file changes. |
| 12. Tests and probes | Digest read before removal, signed remove claim, remove result and absence check. |
| 13. Evidence requirements | File digest, remove result, ticket digest, record, gate receipt, commit result and push result. |
| 14. External side effects | One file deletion. One branch commit and push. No live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The leftover file lives in the office root. Other dirty files stay unstaged. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| 18. Completion and refusal conditions | The leftover file leaves the tree and the remove result holds. Stop on any refusal or prose failure. |

## One: docket

This ticket removes the leftover probe file from the office probe directory. The file carries six bytes. The field table records its digest.

## Two: scope

| Path | Action |
| --- | --- |
| `probes/T-RUAN-0064/probe-write-test.txt` | Remove through the door remove route. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0068.md` | This ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0068/record.md` | The removal record. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0068/gate-prose.json` | The pinned prose gate receipt. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0068/remove-result.json` | The door remove result. |

## Three: removal proof

The remove route receives a signed claim over the exact path and digest. The result must hold and the path must be absent afterward. The record keeps the result digest and the absence check.