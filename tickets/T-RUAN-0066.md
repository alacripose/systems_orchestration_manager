# T-RUAN-0066 Live door swap and marker decision

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

Status: unstarted. Ala decides the swap step and the marker step. No swap has run.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0066`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25. Open the marker ticket now and leave it unstarted. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Put Ala's decision on record for the live door swap and the marker step with both digests. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write` and `replace` routes. Door `envelope`, `script`, `gate`, `commit` and `push` routes after Ala's word. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | Live door binary, candidate binary, prior record `probes/T-RUAN-0064/record.md` and ticket `T-RUAN-0065`. |
| 9. Dependencies | Ala's decision, live door digest, candidate digest and the marker procedure. |
| 10. Expected changes | No change in this ticket now. After Ala's word, swap the live door to the candidate and emit the marker step. |
| 11. Acceptance criteria | Both digests stay recorded. The live door and candidate keep their digests until Ala says go. |
| 12. Tests and probes | Digest reads through the door, prior swap rehearsal and prior rollback rehearsal. |
| 13. Evidence requirements | Ticket digest, both digests, gate receipt and Ala's approval record. |
| 14. External side effects | None now. After Ala's word, the live door binary swap and marker emission. |
| 15. Required human approvals | Ala's decision before any swap or marker step. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door must not move before Ala's word. The candidate selftest writes the office registry only. |
| 18. Completion and refusal conditions | This ticket stays unstarted until Ala says go. Refuse any swap without her word. |

## One: docket

This ticket waits unstarted for Ala. Ala decides whether to swap the live door to the candidate and emit the marker.

Ala also decides whether to keep the old live door binary as a rollback copy. The prior rehearsal restored the old bytes and showed the rollback route works.

## Two: both digests

| Item | Digest |
| --- | --- |
| Live door now | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate now | `blake3:c188e03787aaef18abb4cd017e3a55cc63b3b2e53efe963a848d96a744556b2c` |
| Live door after Ala says go | `blake3:c188e03787aaef18abb4cd017e3a55cc63b3b2e53efe963a848d96a744556b2c` |
| Rollback copy | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` until Ala says go. The candidate stays at `blake3:c188e03787aaef18abb4cd017e3a55cc63b3b2e53efe963a848d96a744556b2c`.

## Three: what Ala decides

Ala decides the swap of the live door binary. Ala decides the marker emission that follows the swap. Ala decides the rollback path if the swap drifts.

No act runs under this ticket now. Ruan waits for Ala's word.