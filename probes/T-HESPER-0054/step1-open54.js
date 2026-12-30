const fs = require('fs');
const cp = require('child_process');
const H = require('./door54.js');
const root = H.root, lane = H.lane;
const ticket = H.T54('systems_orchestration_manager');
const body = `# T-HESPER-0053 follow-up: T-HESPER-0054 - shared daemon test of kiroku 1.4.12 with loopback HTTP, two clients, real stop check

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0054, systems_orchestration_manager. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0053 at e2328455: run shared daemon test with the same kiroku 1.4.12 light binary, same lane, full-text only; start one shared daemon with loopback HTTP bound 127.0.0.1 in a picked port range; watcher/sleep/backup/update off; two simultaneous clients (hesper, marlowe) record and read back small episodes; confirm private memo isolation; stop with own stop route; prove stop by process, listening socket and lock files; if process remains, record and kill only that pid; record firewall prompt and change no rule; two records at once touch issue 24 shape only, do not claim reproduction; no autostart/service/task/firewall rule; keep binary/archive for this piece, do not commit them, remove after piece and keep receipts; trim mirror. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | contained shared-daemon trial on Windows loopback proving one daemon, two concurrent MCP clients, privacy isolation, own stop route, clean stop and no leftover process/socket/lock, with real outputs and limits. |
| 5. Authorized roots | \`F:/Documents/systems_orchestration_manager\`; same lane \`probes/T-HESPER-0053/\` (binary at build/kiroku.exe, archive in dist/), all daemon data/config/temp/logs in lane; \`lives/hesper/tree\` through door for mirror/ticket. |
| 6. Permitted tools | door read, list, hash, write, prove-write, record, envelope, ticket, commit, push, scope, script, run, lifestream; own lane node scripts; kiroku.exe inside lane; PowerShell process/port/lock checks; prose writer and gate; WSL carrier and physical Debian check. |
| 7. Source material | T-HESPER-0053 evidence in same lane; kiroku 1.4.12 README/help/daemon config; contract and language/AGENTS digests; prior T53 receipts. |
| 8. Dependencies | door; prose writers and gate; WSL Debian carrier; physical Debian host refused; lifestream refused; kiroku 1.4.12 binary already in lane. |
| 9. Expected changes | new ticket T-HESPER-0054.md; new daemon test evidence under same lane; lean tree mirror probes/T-HESPER-0054? (new mirror subfolder) and tree ticket; tracker section; authority row; remove lane binary and archive after test; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root in row 5; daemon starts on 127.0.0.1 picked port with HTTP; watcher/sleep/backup/updates off; two clients simultaneous; records/readback/privacy shown; stop via .daemon.stop own route; process/port/locks checked; firewall event recorded; no rule changed; no autostart/service/task; binary/archive not committed and removed after; report real outputs, sizes, worked/not shown, pushed head. |
| 11. Tests and probes | own lane daemon-start script; HTTP health check; concurrent MCP client script over loopback HTTP with bearer/HMAC; CLI search/boot/verify readback; stop file route; Get-Process, Get-NetTCPConnection/netstat, data lock files, firewall prompt observation; writer rewrite/gate; commit/push. |
| 12. Evidence requirements | digests of contract/language/AGENTS; daemon process id, bind address from socket list, health response; two-client log; privacy readback; stop receipt with process/socket/lock evidence; firewall outcome; gate receipt; commit head; mirror list. |
| 13. External side effects | public GitHub none this piece; life/hesper commit/push; no firewall/service/task/autostart change; no C: config edits; no real family records. |
| 14. Required human approvals | Buffy brief 2026-12-26 carries Ala approval for this trial. |
| 15. Delegation permissions | none. |
| 16. Known risks | firewall prompt possible on listen (do not change rules); daemon may spawn detached and need own stop route; loopback only must be verified in socket list; issue 24 old load path not reproduced by two records. |
| 17. Completion and refusal conditions | complete at pushed head with all receipts and binary/archive removed; refuses firewall/service/task/autostart changes, C: writes, full model, install-mcp --apply, real family records, claims not seen. |
`;
const pw = cp.spawnSync(H.D, ['prove-write', '--path', 'tickets/T-HESPER-0054.md', '--ticket', ticket, '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key'], { input: body, encoding: 'utf8', cwd: root, maxBuffer: 64 * 1024 * 1024 });
console.log('prove-write status', pw.status);
let j = {}; try { j = JSON.parse(pw.stdout || '{}'); } catch (e) {}
fs.writeFileSync(lane + '/open-ticket-54.json', pw.stdout || ''); fs.writeFileSync(lane + '/open-ticket-54.err', pw.stderr || '');
console.log('opened', j.held, j.bytes, j.digest, j.refusal || '');
if (!j.held) process.exit(1);
H.doorRead('tickets/T-HESPER-0054.md', 'read-ticket-54-open', 'systems_orchestration_manager');
H.doorRead('F:/Documents/civilians/contracts/development_contract.md', 'contract-read-54', 'civilians');
H.doorRead('C:/Users/ala/Documents/shploingus-clean/AGENT-language.md', 'agent-language-read-54', 'shploingus-clean');
H.doorRead(H.root + '/AGENTS.md', 'own-agents-read-54', 'systems_orchestration_manager');
H.doorRead(H.root + '/lives/hesper/tree/AGENTS.md', 'own-hesper-agents-read-54', 'systems_orchestration_manager');
H.doorRead('.', 'scope-list-54', 'systems_orchestration_manager');
H.doorRead('probes/T-HESPER-0053/free-space-after.json', 'free-space-before-54', 'systems_orchestration_manager');
