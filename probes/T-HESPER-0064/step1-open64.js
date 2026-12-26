const fs = require('fs');
const cp = require('child_process');
const H = require('./door64.js');
const lane = H.lane;
const ticket = H.T64('systems_orchestration_manager');
const rw = H.root + '/lives/sable/build/stream-gate-runner.exe';
const body = `# T-HESPER-0064 - kiroku handover documents and small text-only changes after T-HESPER-0063

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0064, systems_orchestration_manager, with the live settings path in the ala-gemini project scope under the same ticket. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0063 at cb87342e1b4dd2fc95da6909dd019d10796d83fb. Finish kiroku handover documents and small text-only changes. Open T-HESPER-0064 first through door, pointing at T-HESPER-0063. Change kiroku data-live config default port to 47717 through door with digest before and after; prove one start and one clean stop on 47717 with .daemon.stop sentinel and leave no listener or process. Write README beside kept 0-byte backup at lives/hesper/kiroku-wiring/mcp_config.pre with its digest, byte count, and exact turn-off steps one line each; state plainly the backup is 0 bytes. Record ONNX memory test decision dropped for now with reason and reversal condition, not as a fault. Record one line that kiroku.db-shm change on reopen is normal SQLite shared-memory behavior. Write four-step one-line civilian memory runbook with a command for each step. Record two kept test note texts and digests as evidence rows in the ticket, not mirror copies. State once that binary 1.4.12 carries kiroku issue #24 fix and record the rule: never retry a record after a socket timeout, one record call at a time. Keep same check-in route and count refusals. Commit/push life/hesper as Hesper, never merge. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | open ticket pointing at T-HESPER-0063; read config and registers through door; set data-live bind to 127.0.0.1:47717 with digest proof; prove one start and stop on 47717 with no leftovers; write README beside kept backup; record ONNX decision, shm normal line, issue #24 rule, two note evidence rows, and four-step runbook; update tracker and authority; lean mirror; commit and push. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager/\`; lane \`probes/T-HESPER-0064/\`; data dir \`lives/hesper/tools/kiroku/data-live/\`; README dir \`lives/hesper/kiroku-wiring/\`; tree \`lives/hesper/tree\` through door for tickets, tracker, mirror; live settings read through door under ala-gemini ticket only; earlier lanes read through door. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate; installed kiroku binary and data-live. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; T-HESPER-0063 accepted ticket and receipts; T-HESPER-0062 wiring receipts; live settings file; installed kiroku 1.4.12 binary 18,515,968 bytes. |
| 8. Dependencies | door; accepted life/hesper head cb87342e; data-live config; installed kiroku binary; prose writer/gate; free space reading; lifestream route. |
| 9. Expected changes | root and tree tickets/T-HESPER-0064.md; lane probes/T-HESPER-0064/; data-live config bind 127.0.0.1:47717; README at lives/hesper/kiroku-wiring/; tracker T-HESPER-0008.md section; authority row logs/authority/2026-12-26-hesper-kiroku-handover-docs.jsonl; lean mirror probes/T-HESPER-0064/; commit/push life/hesper. |
| 10. Acceptance criteria | ticket opened first pointing at T-HESPER-0063; config bind changed to 127.0.0.1:47717 with before/after digest and byte proof; one start and one stop proved on 47717 with stop latency and OS probe 0,0 0,0; README beside 0-byte backup with digest, byte count, one-line off steps; ONNX dropped decision with reason and reversal; shm normal line; issue #24 rule with 1.4.12; four-step runbook with command each; two note texts and digests as evidence rows only; Antigravity session-still-not-loaded statement; no mirror note copies; gate counts; authority row; commit/push head. |
| 11. Tests and probes | door read/hash/list/write; config patch with --if-digest; MCP launch shape on 47717; sentinel stop; OS process and listener probe; README readback; writer/gate; commit/push. |
| 12. Evidence requirements | T63 ticket read; config before/after digest/bytes; start and stop receipts with timing; OS probe before/after; README digest/bytes; note text/digest rows; gate receipts; authority row; mirror list; commit/push head. |
| 13. External side effects | data-live config bind changed from 47731 to 47717; data-live retained small; README added beside 0-byte backup; live settings read only and unchanged; no Antigravity session; no C: temp; no target repo writes; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala final decisions for T-HESPER-0064. |
| 15. Delegation permissions | none. |
| 16. Known risks | port 47717 may be busy; daemon may write lock or shm markers; notes must remain fixtures; no Antigravity session started means live host load remains unproven. |
| 17. Completion and refusal conditions | complete at pushed head with config on 47717, one start and stop proved, no daemon running, README and all text records written, evidence gated, authority row recorded; refuses guessed paths/flags, writes outside door, heredoc, Antigravity start, gate workarounds. |
`;
fs.writeFileSync(lane + '/open-ticket-64.md', body);
let g = {}, rc = '', status = 0;
for (let i = 0; i < 10; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/open-ticket-64.md'], { cwd: H.root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/open-ticket-64.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/open-ticket-64.md'], { cwd: H.root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/open-ticket-64.md.gate.json', r.stdout || '');
  try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
  rc = H.hash(lane + '/open-ticket-64.md.gate.json');
  status = r.status;
  break;
}
console.log('opening gate', status, g.findings, g.prose_strings != null ? g.prose_strings : g.prose, rc);
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0064.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: fs.readFileSync(lane + '/open-ticket-64.md', 'utf8'), encoding: 'utf8', cwd: H.root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-64.json', pw.stdout || '');
fs.writeFileSync(lane + '/open-ticket-64.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened64', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
