# T-RUAN-0067 Live-door table edit on current main

Opened by Ruan (he and him). Updated by Wick (she/her) for current main. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager`.

## Lane

| Field | Value |
| --- | --- |
| Lane owner | Ruan |
| Source branch | `ruan/t-ruan-0053-shared-write-cas` |
| Landing branch | `wick/land-shared-write-0080` |
| Worktree | `lives/wick/land-shared-write-0080` |
| Base commit | `e4cbcd82e32b239c0163776796876ac985adb53d` |
| Landing ticket | `T-BUFFY-0080`, issue `#236` |

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0067`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Commit the live-door table edit on its lane. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Commit the live-door table edit with today's measured digests and current lane records. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door routes for read, list, search, hash, write, prove-write, gate, commit and push. |
| 7. Branch and worktree | Source `ruan/t-ruan-0053-shared-write-cas`, landing `wick/land-shared-write-0080` |
| 8. Source material | `orchestration-devkit/scope/programs.json`, `probes/T-RUAN-0065/record.md` and today's main. |
| 9. Dependencies | Main `e4cbcd82e32b239c0163776796876ac985adb53d`, measured program files and the pinned gate. |
| 10. Expected changes | The live-door table edit lands with the updated ticket, record and gate receipt. |
| 11. Acceptance criteria | Table digest `blake3:e243914d4f60de9c2e9a12cd4e6ca769671b9d8bdc546d5aa4fff96c236b9ac0` matches the committed table. Only four files land. Ruan is lane owner. |
| 12. Tests and probes | Program row measurements, table digest check, staged path check and prose gate. |
| 13. Evidence requirements | Table digest, ticket digest, record, gate receipt, commit result and push result. |
| 14. External side effects | One branch commit and push. The landing ticket refreshes the door after merge. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 and the landing brief |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The source branch shares seven landed commits. Only the table edit commit survives. The live door at record time is `blake3:e6fbc55b3c729776bfdac920600879d9b8e5f5f6dd93b1b0c6a0328f845fea16`. |
| 18. Completion and refusal conditions | The table edit commits with four files and the gate passes. Stop on any extra file or prose refusal. |

## One: docket

This ticket owns the live-door table edit on its source lane. Ruan remains the lane owner. Wick carries the landing onto current main.

## Two: scope

| Path | Change |
| --- | --- |
| `orchestration-devkit/scope/programs.json` | Carries the measured table edit. |
| `tickets/T-RUAN-0067.md` | This ticket. |
| `probes/T-RUAN-0067/record.md` | The current record with measured values. |
| `probes/T-RUAN-0067/gate-prose.json` | The pinned prose gate receipt. |
