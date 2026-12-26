const fs = require('fs');
const cp = require('child_process');
const H = require('./door57.js');
const root = H.root, lane = H.lane;
const ticket = H.T58('systems_orchestration_manager');
const body = `# T-HESPER-0058 - defect ticket D-56-01: preserved frame.mjs early-return argument shift

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper. Defect ticket for D-56-01 from T-HESPER-0056. Facts and evidence only. No code change. Nothing is fixed.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0058, systems_orchestration_manager (defect against ala_civ_bots_prototype). |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0056: open the separate defect ticket for D-56-01 now, in this piece, as its own ticket. Facts and evidence only. No code change. Point it at T55's ticket and row f17, state the fault in plain words, say plainly that nothing is fixed, record it in the tracker. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | record defect D-56-01 in a separate ticket with facts/evidence from T55 and T56, plain words, no code change and no fix. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; tickets/T-HESPER-0058.md root and tree; lane probes/T-HESPER-0057/ for T58 receipts; T55/T56 tickets read through door; target ala_civ_bots_prototype read only, never written. |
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
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0058.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-58.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-58.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened58', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
