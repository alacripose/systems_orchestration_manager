const fs = require('fs');
const cp = require('child_process');
const H = require('./door65.js');
const lane = H.lane;
const ticket = H.T65('systems_orchestration_manager');
const rw = H.root + '/lives/sable/build/stream-gate-runner.exe';
const body = `# T-HESPER-0065 - prove the Antigravity host load and live kiroku tool call, and close L-63-01

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0065, systems_orchestration_manager, with the live settings path in the ala-gemini project scope under the same ticket. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0064 at cddbe58f9c4866b6d49772026d52047c2e7ec6f0. Close the one thing T-HESPER-0064 left unproven and older row L-63-01. Open T-HESPER-0065 first through door, pointing at T-HESPER-0064. Start one Antigravity session against the wired kiroku server and prove the server appears in it, with exact command or click path, session output and the moment it saw the server; if a started session is refused, quote the refusal whole and record it as a row. In that same session make one real kiroku tool call, a search is enough, and record its answer. Close the session, then read live settings file C:/Users/ala/.gemini/config/mcp_config.json and prove the other entries remain: 378 B digest blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29; close L-63-01 or say plainly why it stays open. Stop the daemon with .daemon.stop sentinel and show no process and no listener on 47717 afterwards. Name limits in the same place as what the piece proves. Keep port 47717, binary kiroku 1.4.12 18,515,968 B, issue #24 rule, ONNX test dropped, and write nothing into live settings beyond what is there. Commit and push life/hesper as Hesper, never merge. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | open ticket pointing at T-HESPER-0064; read registers and live settings through door; start one Antigravity session against wired kiroku; prove server appears and one live kiroku tool call; close session and prove live settings unchanged with 378 B digest; stop daemon and prove no process or listener on 47717; update tracker, L-63-01, authority, mirror; commit and push. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager/\`; lane \`probes/T-HESPER-0065/\`; data dir \`lives/hesper/tools/kiroku/data-live/\`; tree \`lives/hesper/tree\` through door for tickets, tracker, mirror; live settings read through door under ala-gemini ticket only; Antigravity session surfaces only as the owner brief requires; earlier lanes read through door. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate; installed kiroku binary and data-live; Antigravity session start surface found by reading, not guessed. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; accepted T-HESPER-0064 ticket, T-HESPER-0063 ticket and T-HESPER-0062 wiring receipts; live settings file; installed kiroku 1.4.12 binary 18,515,968 bytes. |
| 8. Dependencies | door; accepted life/hesper head cddbe58f9c4866b6d49772026d52047c2e7ec6f0; Antigravity start surface; live settings; installed kiroku binary; prose writer/gate; free space reading; lifestream route. |
| 9. Expected changes | root and tree tickets/T-HESPER-0065.md; lane probes/T-HESPER-0065/; tracker T-HESPER-0008.md section closing L-63-01; authority row logs/authority/2026-12-26-hesper-kiroku-antigravity-host-load.jsonl; lean mirror probes/T-HESPER-0065/; commit/push life/hesper. |
| 10. Acceptance criteria | ticket opened first pointing at T-HESPER-0064; exact Antigravity command or click path recorded; session output and moment server appeared recorded, or refusal quoted whole and row recorded; one live kiroku tool call answer recorded from same session; session closed; live settings 378 B digest ed93 unchanged and other entries proved; L-63-01 closed or reason it stays open; sentinel stop and post-stop 0,0 process/listener; limits named; gate counts; authority row; commit/push head. |
| 11. Tests and probes | door read/hash/list/write; Antigravity session launch and output capture; live kiroku tool call; live settings readback; sentinel stop; OS process and listener probe; writer/gate; commit/push. |
| 12. Evidence requirements | T64 ticket read; Antigravity start probe and command/click path; raw session output with time; server-listed proof; tool-call answer; live settings readback digest/bytes; stop receipt and timing; OS probes; gate receipts; authority row; mirror list; commit/push head. |
| 13. External side effects | one Antigravity session started and closed; kiroku daemon auto-spawned and stopped cleanly; live settings read only and unchanged; data-live retained small; no C: temp; no target repo writes; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for this host-load proof. |
| 15. Delegation permissions | none. |
| 16. Known risks | Antigravity start may be refused or unavailable; session may not list server; live settings may change if host writes it; daemon must stop with no leftovers; no guarantee about host behavior beyond one session. |
| 17. Completion and refusal conditions | complete at pushed head with one Antigravity session proved or refusal recorded, live tool call answer, live settings unchanged, daemon stopped, limits named, evidence gated, authority row recorded; refuses guessed paths/flags, writes outside door, heredoc, live settings writes, gate workarounds. |
`;
fs.writeFileSync(lane + '/open-ticket-65.md', body);
let g = {}, rc = '', status = 0;
for (let i = 0; i < 10; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/open-ticket-65.md'], { cwd: H.root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/open-ticket-65.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/open-ticket-65.md'], { cwd: H.root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/open-ticket-65.md.gate.json', r.stdout || '');
  try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
  rc = H.hash(lane + '/open-ticket-65.md.gate.json');
  status = r.status;
  break;
}
console.log('opening gate', status, g.findings, g.prose_strings != null ? g.prose_strings : g.prose, rc);
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0065.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: fs.readFileSync(lane + '/open-ticket-65.md', 'utf8'), encoding: 'utf8', cwd: H.root, maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/open-ticket-65.json', pw.stdout || '');
fs.writeFileSync(lane + '/open-ticket-65.err', pw.stderr || '');
const first = JSON.parse((pw.stdout || '{}').split('\n{')[0]);
console.log('opened65', pw.status, first.held, first.bytes, first.digest, first.refusal || '');
if (!first.held) process.exit(1);
