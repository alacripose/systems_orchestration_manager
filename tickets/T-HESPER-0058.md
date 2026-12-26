# T-HESPER-0058 - defect ticket D-56-01: preserved frame.mjs early-return argument shift

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper. Defect ticket for D-56-01 from T-HESPER-0056. Facts and evidence only. No code change. Nothing is fixed.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0058, systems_orchestration_manager (defect against ala_civ_bots_prototype). |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0056: open the separate defect ticket for D-56-01 now, in this piece, as its own ticket. Facts and evidence only. No code change. Point it at T55's ticket and row f17, state the fault in plain words, say plainly that nothing is fixed, record it in the tracker. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | record defect D-56-01 in a separate ticket with facts/evidence from T55 and T56, plain words, no code change and no fix. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`; tickets/T-HESPER-0058.md root and tree; lane probes/T-HESPER-0057/ for T58 receipts; T55/T56 tickets read through door; target ala_civ_bots_prototype read only, never written. |
| 6. Permitted tools | door read, prove-write, write, ticket, record, commit, push, prose writer/gate. |
| 7. Source material | T-HESPER-0055 ticket digest blake3:fde3c07e8e174a48a771cbfd22109213465be67bc2cf6211da1daa608133284e, row f17; T-HESPER-0056 ticket D-56-01 and E-D-56-01; frame.mjs digest blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7 6250 bytes; Buffy decision 3. |
| 8. Dependencies | door; prose writer/gate. |
| 9. Expected changes | tickets/T-HESPER-0058.md root and tree; T57 tracker section records T58; commit/push life/hesper. No code or config change. |
| 10. Acceptance criteria | separate ticket opened through door with own number; points at T55 ticket and f17; plain language fault; says nothing fixed; no code change; recorded in tracker. |
| 11. Tests and probes | door reads of T55/T56 ticket and receipts; writer rewrite/gate; commit/push. |
| 12. Evidence requirements | T55 ticket digest; row f17 exact output; D-56-01/E-D-56-01 row references; T56 ticket digest 9a2a3b5c...; no code change statement. |
| 13. External side effects | none; no target repo write; no kiroku change. |
| 14. Required human approvals | Buffy brief carries Ala approval to open this defect ticket; fix needs separate later Ala decision. |
| 15. Delegation permissions | none. |
| 16. Known risks | defect is in original module and port parity preserves it; fixing in port is forbidden; separate ticket records facts only. |
| 17. Completion and refusal conditions | complete when ticket is written and shown in tracker at pushed head; refuses any code change or claimed fix. |

## Facts and evidence (no code change, nothing is fixed)

- **Plain fault:** in the unmodified `frame.mjs` empty-token early-return branch, the function calls `frame()` with 12 arguments for 13 parameters. Because of the shift, the returned frame has `claimShape: []`, `residue` as plain text, and no `utterance` field.
- **T55 ticket and row f17:** T-HESPER-0055 ticket digest `blake3:fde3c07e8e174a48a771cbfd22109213465be67bc2cf6211da1daa608133284e` (15,021 B), row f17 output (oracle and port identical):
  `f17\tF\tparse\t{"frameId":"frame:2:0","tick":2,"source":"chat","actor":"hesper","verb":"","verbState":"unknown","objectKind":"","objectCount":null,"recipient":"","modality":"","claimShape":[],"residue":""}`
- **Module facts:** `frame.mjs` digest `blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7`, 6,250 B, in `ala_civ_bots_prototype/tools/residents/src/frame.mjs`. T55 port preserved this shape for parity; T56 row D-56-01 / E-D-56-01 recorded it as a defect; Buffy decision 3 said leave it in every port and open a separate ticket later.
- **Status:** **Nothing is fixed. No code change was made in this ticket or in T-HESPER-0057.** This ticket records facts and evidence only, for a separate later decision.
- **Read at one moment that could move:** target `frame.mjs` digest, T55 ticket digest, tracker contents.
- Gate refusal counts recorded as result: findings @@G58_F @@, prose strings @@G58_P @@, receipt @@G58_R @@. Authority row receipt blake3:d384df1bda621d6485c3e1ef8a7999a0f34832f3699bb8274d79db011691d0c5.
