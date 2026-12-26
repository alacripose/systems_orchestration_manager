const fs = require('fs');
const cp = require('child_process');
const H = require('./door65.js');
const lane = H.lane;
const root = H.root;
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const T65sys = H.T65('systems_orchestration_manager');
const reportPath = lane + '/report.md';
const reportDigest = H.hash(reportPath);
const reportBytes = fs.statSync(reportPath).size;
console.log('report final', reportDigest, reportBytes);
function writeTicket(file, rel, tstr, outName) {
  const dg = H.hash(lane + '/' + file);
  const dest = root + '/' + rel;
  const claim = 'write|' + H.win(dest) + '|' + dg + '|' + tstr;
  fs.writeFileSync(lane + '/claim-' + outName + '.txt', claim);
  const proof = H.sign(lane + '/claim-' + outName + '.txt');
  const res = H.runDoor(['ticket', '--write', rel, '--ticket', tstr, '--proof', proof], Buffer.from(fs.readFileSync(lane + '/' + file, 'utf8'), 'utf8'));
  fs.writeFileSync(lane + '/' + outName + '.json', res.stdout || '');
  fs.writeFileSync(lane + '/' + outName + '.err', res.stderr || '');
  let j = {}; try { j = JSON.parse((res.stdout || '').split('\n{')[0]); } catch (e) {}
  console.log('ticket write', outName, 'exit', res.status, 'held', j.held, 'digest', j.digest, 'bytes', j.bytes, 'refusal', j.refusal || '');
  return j;
}
const rootTicket = writeTicket('report.md', 'tickets/T-HESPER-0065.md', T65sys, 't65-root-ticket');
if (!rootTicket.held) process.exit(1);
const tree65 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0065.md', 't65-tree-ticket', 'systems_orchestration_manager');
if (!tree65.held) { console.log('tree write failed', tree65.refusal); process.exit(1); }
console.log('tree ticket', tree65.digest, tree65.bytes);
let sec = `
## T-HESPER-0065 - close the Antigravity line, Freebuff runbook, and Basement Chat PWA kiroku route ticket

- **Ticket:** final digest ${tree65.digest}, ${tree65.bytes} B; opening digest \`blake3:95a3ab21562505f9f5edf44d46c0f63221edfec5796c163625188410218624e0\`, 5,547 B. Branch \`life/hesper\`; commit and push follow. Points at accepted T-HESPER-0064 \`cddbe58f9c4866b6d49772026d52047c2e7ec6f0\`. Corrected after Ala's words, verbatim: "I don't use antigravity??? I use freebuff with you and the basement pwa".
- **Antigravity line closed by decision, not by failure:** row A-65-01 records that Ala does not use Antigravity, no Antigravity proof is made, the earlier Antigravity host load item is closed by decision and not by failure, and the live settings file stays untouched. Row D-65-01 closes earlier row L-63-01 by the same decision because no live other-entry edit is planned. Live settings \`C:/Users/ala/.gemini/config/mcp_config.json\` through door before and after: 378 B digest \`blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29\`, unchanged. Before the correction one Antigravity app launch happened under the earlier brief; Ala stopped it, no Antigravity process remained at 21:48:10Z, no Antigravity start was made after the correction, and the daemon left from that launch was stopped cleanly.
- **Refusals recorded:** \`ANTIGRAVITY_LS_ADDRESS is not set\` from the earlier Antigravity agentapi start exit 1 in 89 ms; door read of the tree ticket before final write refused \`read-failed\`; computer window read refused \`No window with window_id 198454 exists.\`. No retry after any refusal.
- **Freebuff runbook:** one short runbook in the ticket section for a Freebuff family agent. It reaches kiroku by MCP stdio launching \`F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe\` with args \`["mcp"]\` and env \`KIROKU_DATA_DIR\`, \`KIROKU_AGENT_ID\`, \`KIROKU_BRIEF_BUDGET=8192\`; measured tools/list 11 tools \`kiroku_boot\`, \`kiroku_timeline\`, \`kiroku_search\`, \`kiroku_read\`, \`kiroku_record\`, \`kiroku_fact_set\`, \`kiroku_consolidate\`, \`kiroku_core_update\`, \`kiroku_amend\`, \`kiroku_agents\`, \`kiroku_pending\`; brief budget 8192 bytes; one record call at a time and never retry after a socket timeout; stop sentinel empty \`.daemon.stop\` through door into data-live, wait about one second, confirm no kiroku process and no listener \`127.0.0.1:47717\`. Facts from T-HESPER-0064 only.
- **Basement Chat PWA kiroku route ticket (written, not started):** PWA server on Debian would call kiroku MCP Streamable HTTP at \`http://127.0.0.1:47717\` with a server-side Bearer token from \`data-live/.http_token\` 65 B; identity \`marlowe\` via \`agent_id\` or \`author_agent\`; answer needed is HTTP 200 MCP \`kiroku_boot\` brief under 8192 bytes and \`kiroku_search\` hits for Marlowe without the Hesper private fixture; the Windows loopback listener is not reachable from Debian, so a Debian kiroku daemon or explicit tunnel is required and not started. What cannot be proved until Debian is back on the network: Debian reachability (\`debian-transport-failed\`, \`No route to host\` earlier), a Debian kiroku daemon and token, PWA access to 47717, Bearer and origin acceptance, Marlowe identity isolation, and the answer size. One check when Debian is back: one authenticated MCP \`kiroku_search\` as \`marlowe\` with query \`live-marlowe-cobalt-063\`, mode \`fts\`, limit 5, expecting HTTP 200 and the Marlowe fixture without \`live-hesper-amber-063\`; if it needs a new program or service, stop at the ticket.
- **No new program:** the corrected piece starts no app Ala did not ask for, installs no service, and makes no Debian claim. Daemon stop from the earlier launch: sentinel write held true at 21:48:10.490Z, stopped at 21:48:11.396Z, 1,027 ms, state \`0,0\`, sentinel removed; post-stop OS probe at 21:48:12.9789341Z no kiroku process, no listener 47717, no Antigravity process; data-live 11 files 584,584 B; config unchanged 8,089 B digest \`blake3:d11032b4486184d0b5f3e94ca8c09694dfe941f8365aaf727ec39c11df0e5322\`.
- **Check-ins, authority, gate, mirror:** Marlowe and Oriel check-ins delivered over TLS, 0 refusals; message digests \`blake3:fc647b2338f71f5cb0bfb5b3c2c8d6a165cbd1ad41abc49ecb0a0ea37eae5271\` and \`blake3:a15a75e260383f6d82a435fc1e895f1314704ce2612e664bcccc585884f8760e\`. Free space through door before writes 1,834,274,816 B at 21:43:31Z; before corrected writes 1,822,990,336 B at 21:54:16Z. Authority row \`logs/authority/2026-12-26-hesper-kiroku-clients-closure.jsonl\`. Tracker section gate: findings @@TG_F@@, prose @@TG_P@@, receipt @@TG_R@@. Mirror lean under \`probes/T-HESPER-0065/\`; commit as Hesper <hesper@family> on \`life/hesper\`, push \`life/hesper:life/hesper\`, never merge.
`;
fs.writeFileSync(lane + '/t0008-section65.md', sec);
let gt = {}, gtrc = '';
for (let i = 0; i < 10; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section65.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section65.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/t0008-section65.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate65.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate65.json');
  const before = fs.readFileSync(lane + '/t0008-section65.md', 'utf8');
  let after = before.replace(/@@TG_F@@/g, gt.findings).replace(/@@TG_P@@/g, (gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@TG_R@@/g, gtrc);
  fs.writeFileSync(lane + '/t0008-section65.md', after);
  if (after === before) break;
}
sec = fs.readFileSync(lane + '/t0008-section65.md', 'utf8');
if (/undefined/.test(sec) || /@@TG/.test(sec)) { console.log('TRACKER PATCH FAILED', sec.slice(-1500)); process.exit(1); }
console.log('tracker gate', gt.findings, gt.prose_strings != null ? gt.prose_strings : gt.prose, gtrc);
const orig = JSON.parse(fs.readFileSync(lane + '/read-tracker65-before.json', 'utf8'));
const tbody = orig.content + sec;
fs.writeFileSync(lane + '/t0008-body65.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body65.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt65', 'systems_orchestration_manager', 'blake3:c61cfb5e33a0aa3003b7f04b730820f4312e627b95c9e9fc8a011650da45ef82');
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker', wt.digest, wt.bytes);
fs.writeFileSync(lane + '/tickets65-receipt.json', JSON.stringify({
  root_ticket: { digest: rootTicket.digest, bytes: rootTicket.bytes },
  tree_ticket: { digest: tree65.digest, bytes: tree65.bytes },
  tracker: { digest: wt.digest, bytes: wt.bytes },
  report_gate: { findings: (JSON.parse(fs.readFileSync(lane + '/report.md.gate.json', 'utf8'))).findings, prose: (JSON.parse(fs.readFileSync(lane + '/report.md.gate.json', 'utf8'))).prose_strings, receipt: H.hash(lane + '/report.md.gate.json'), gate_digest: (JSON.parse(fs.readFileSync(lane + '/report.md.gate.json', 'utf8'))).gate_digest, pin: (JSON.parse(fs.readFileSync(lane + '/report.md.gate.json', 'utf8'))).pin },
  tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc, gate_digest: gt.gate_digest, pin: gt.pin }
}, null, 2));
console.log(JSON.stringify({ root: rootTicket.digest, tree: tree65.digest, tracker: wt.digest, report_receipt: H.hash(lane + '/report.md.gate.json'), tracker_receipt: gtrc }));
