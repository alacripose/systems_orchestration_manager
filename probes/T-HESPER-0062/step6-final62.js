const fs = require('fs');
const cp = require('child_process');
const H = require('./door62.js');
const root = H.root, lane = H.lane;
const T62 = H.T62('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';

function gateLoop(file, patchFn) {
  let g = {}, rc = '', status = '';
  for (let i = 0; i < 10; i++) {
    let r = cp.spawnSync(rw, ['rewrite', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.rewrite.log', r.stdout || '');
    r = cp.spawnSync(rw, ['gate', lane + '/' + file], { cwd: root, encoding: 'utf8' });
    fs.writeFileSync(lane + '/' + file + '.gate.json', r.stdout || '');
    try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
    rc = H.hash(lane + '/' + file + '.gate.json');
    status = r.status;
    const before = fs.readFileSync(lane + '/' + file, 'utf8');
    const after = patchFn(before, g, rc, r.status);
    fs.writeFileSync(lane + '/' + file, after);
    if (after === before) break;
  }
  return { g, rc, status };
}
function vals(g, rc) {
  return { f: g.findings, p: (g.prose_strings != null ? g.prose_strings : g.prose), w: (g.files_walked != null ? g.files_walked : 'unknown'), fl: (g.floor != null ? g.floor : 'unknown'), d: (g.gate_digest || g.digest || 'unknown'), pin: (g.pin || 'unknown'), r: rc };
}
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

let first = true;
const ga = gateLoop('report.md', (s, g, rc) => {
  const v = vals(g, rc);
  if (/@@G62_F@@/.test(s)) {
    s = s.replace(/@@G62_F@@/g, v.f).replace(/@@G62_P@@/g, v.p).replace(/@@G62_W@@/g, v.w).replace(/@@G62_FL@@/g, v.fl).replace(/@@G62_D@@/g, v.d).replace(/@@G62_PIN@@/g, v.pin).replace(/@@G62_R@@/g, v.r);
    return s;
  }
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt blake3:[0-9a-f]{64}\./, seg);
});
console.log('gate initial', ga.g.findings, ga.g.prose_strings != null ? ga.g.prose_strings : ga.g.prose, H.hash(lane + '/report.md'));

const authDetails = [
  'T-HESPER-0062 opened first through door prove-write: opening digest blake3:5795610d886aa77a1b44cf1763397853c99acffe558663ed3f4ac24400cf9acb, 5913 B; free space through door before write 1,296,945,152 B = 1.208 GiB at 2026-12-26T13:09:06.259052+00:00; close 1,295,577,088 B = 1.207 GiB at 13:10:21.990858+00:00.',
  'Live C:/Users/ala/.gemini/config/mcp_config.json read through door under ala-gemini ticket: content-absent, bytes 0, hash blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262; config dir list showed mcp_config.json 0 B and config.json 123 B untouched; no other keys existed. Kept exact 0-byte byte copy at probes/T-HESPER-0062/backup/mcp_config.pre with same digest and sha256 e3b0c442...; backup small 0 B.',
  'Wrote valid JSON one-key mcpServers.kiroku through door: command F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe, args [mcp], env KIROKU_DATA_DIR F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live, KIROKU_AGENT_ID hesper, KIROKU_BRIEF_BUDGET 8192; no serverUrl/cwd and nothing else added. Readback 378 B digest blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29; parsed valid JSON, one top key mcpServers, kiroku keys command/args/env, exactly one transport.',
  'Rollback proved on live file: restored kept 0-byte backup via door write with --if-digest, readback content-absent bytes 0, door hash blake3:af1349... matches pre-change exactly; then wrote new content back via door with --if-digest empty, readback 378 B digest blake3:ed93c66d... valid JSON; final live file ends wired, config dir list shows mcp_config.json 378 B.',
  'Switch stated: on when mcpServers.kiroku present, off when absent; App, IDE and CLI share this one file so switch applies to all three; exact one-line off steps given in ticket. Timeout defaults about 300 s connect and 180 s per call stated. Field rules: one global file, each entry exactly one transport, local command/args/env/cwd vs remote serverUrl, kept servers stay, dropping existing entry is fault; no existing entry dropped because file was empty.',
  'Not proved: no Antigravity App/IDE/CLI session started or restarted, live load unproven; no kiroku daemon started for data-live, data-live not initialized or tested, no timeout observed; no ACL/direct DB checks; no new binary install; Freebuff not wired. Decisions recorded: auto-spawn kept; A-61-01 stays ask; data-test kept; installed binary stays; FTS-only until ONNX memory test on purpose; observation .client.jsonl comparison own later ticket row only; 81 ms/6.9 s accepted, future 100 ms health poll.',
  'Lifestream Marlowe and Oriel refused lifestream-not-answering (2 refusals); no Debian claim; only live config changed through door, no C: temp; mirror lean.'
];
const auth = H.recordRow('logs/authority/2026-12-26-hesper-kiroku-antigravity-wiring.jsonl', 'authority-record-62', 'hesper-kiroku-antigravity-wiring-t0062', 'Record one authority row for T-HESPER-0062: kiroku wired into real Antigravity mcp_config.json through door as one-key mcpServers.kiroku block with data-live, rollback to exact 0-byte backup proved on live file, wired state restored and verified, no Antigravity session started, App/IDE/CLI share the file.', authDetails, 'systems_orchestration_manager');
if (!auth.held) { console.log('authority failed', auth.refusal, fs.readFileSync(lane + '/authority-record-62.json', 'utf8').slice(0, 800)); process.exit(1); }
console.log('authority held', auth.digest, auth.bytes);
let rpt = fs.readFileSync(lane + '/report.md', 'utf8').replace(/@@AUTH62@@/g, auth.digest);
fs.writeFileSync(lane + '/report.md', rpt);

const gf = gateLoop('report.md', (s, g, rc) => {
  const v = vals(g, rc);
  s = s.replace(/@@AUTH62@@/g, auth.digest);
  if (/@@G62_F@@/.test(s)) {
    s = s.replace(/@@G62_F@@/g, v.f).replace(/@@G62_P@@/g, v.p).replace(/@@G62_W@@/g, v.w).replace(/@@G62_FL@@/g, v.fl).replace(/@@G62_D@@/g, v.d).replace(/@@G62_PIN@@/g, v.pin).replace(/@@G62_R@@/g, v.r);
    return s;
  }
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt blake3:[0-9a-f]{64}\./, seg);
});
const reportRemain = (fs.readFileSync(lane + '/report.md', 'utf8').match(/@@[A-Z0-9_]+@@/g) || []);
console.log('gate final', gf.g.findings, gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, H.hash(lane + '/report.md'), fs.statSync(lane + '/report.md').size, H.hash(lane + '/report.md.gate.json'), 'remaining', reportRemain);
if (reportRemain.length) process.exit(1);

const rootTicket = writeTicket('report.md', 'tickets/T-HESPER-0062.md', T62, 't62-final-receipt');
const tree62 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0062.md', 'mirror62-tree-ticket', 'systems_orchestration_manager');
if (!tree62.held) { console.log('tree62 write failed', tree62.refusal); process.exit(1); }
console.log('T62 tree digest', tree62.digest, tree62.bytes);

const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final62', 'systems_orchestration_manager');
if (!tr.held) { console.log('tracker read failed', tr.refusal); process.exit(1); }
let section = `\n\n## T-HESPER-0062 - kiroku wired into real Antigravity settings with reversible switch and proved rollback\n\n- **Ticket:** final digest \`${tree62.digest}\`, ${tree62.bytes} B; opening \`blake3:5795610d886aa77a1b44cf1763397853c99acffe558663ed3f4ac24400cf9acb\`, 5,913 B. Branch \`life/hesper\`; commit/push follows.\n- **Live config:** read through door before change: 0 B, digest \`blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262\`. Kept exact 0-byte backup \`probes/T-HESPER-0062/backup/mcp_config.pre\`. Wrote valid JSON one-key \`mcpServers.kiroku\` block: command installed kiroku binary, args \`["mcp"]\`, env \`KIROKU_DATA_DIR\` \`lives/hesper/tools/kiroku/data-live\`, \`KIROKU_AGENT_ID\` \`hesper\`, \`KIROKU_BRIEF_BUDGET\` \`8192\`; new digest \`blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29\`, 378 B.\n- **Rollback and final state:** restored 0-byte backup through door, readback bytes 0 and hash \`blake3:af1349...\` matched pre-change exactly; wrote new content back once more; final live file 378 B digest \`blake3:ed93c66d...\`, valid JSON. Live file ends wired. Switch on when \`mcpServers.kiroku\` present, off when absent; Antigravity App, IDE and CLI share this one file; exact one-line off steps in ticket.\n- **Not proved:** no Antigravity session was started or restarted, so live load and live tool call are unproven; no daemon started for \`data-live\`; \`data-live\` not initialized or tested; no timeout observed; no other keys existed; Freebuff not wired. Timeout defaults about 300 s connect and 180 s per call are stated.\n- **Decisions and free space:** auto-spawn kept; A-61-01 stays ask; \`data-test\` kept; installed binary stays; FTS-only until ONNX test; observation \`.client.jsonl\` comparison own later ticket row only; 81 ms/6.9 s accepted, future 100 ms health poll. Free space first 1,296,945,152 B = 1.208 GiB at 2026-12-26T13:09:06Z; close 1,295,577,088 B = 1.207 GiB at 13:10:21Z.\n- **Lifestream and gate:** Marlowe/Oriel refused \`lifestream-not-answering\` (2 refusals); no Debian claim. Authority row \`logs/authority/2026-12-26-hesper-kiroku-antigravity-wiring.jsonl\` receipt \`${auth.digest}\`. Gate T62 findings ${gf.g.findings}, prose ${gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose}, receipt \`${H.hash(lane + '/report.md.gate.json')}\`. Tracker section gate: findings @@GT62_F@@, prose @@GT62_P@@, receipt @@GT62_R@@. Mirror lean under \`probes/T-HESPER-0062/\`; commit as Hesper <hesper@family>, push \`life/hesper\`, never merge.\n`;
fs.writeFileSync(lane + '/t0008-section62.md', section);
let gt = {}, gtrc = '';
for (let i = 0; i < 8; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section62.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section62.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/t0008-section62.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate62.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate62.json');
  const before = fs.readFileSync(lane + '/t0008-section62.md', 'utf8');
  let after = before.replace(/@@GT62_F@@/g, gt.findings).replace(/@@GT62_P@@/g, (gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@GT62_R@@/g, gtrc);
  after = after.replace(/Tracker section gate: findings (\d+|@@GT62_F@@), prose (\d+|@@GT62_P@@), receipt (blake3:[0-9a-f]{64}|@@GT62_R@@)/, 'Tracker section gate: findings ' + gt.findings + ', prose ' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + ', receipt ' + gtrc);
  fs.writeFileSync(lane + '/t0008-section62.md', after);
  if (after === before) break;
}
console.log('tracker gate', gt.findings, gt.prose_strings != null ? gt.prose_strings : gt.prose, gtrc);
const tbody = tr.content + fs.readFileSync(lane + '/t0008-section62.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body62.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body62.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt62', 'systems_orchestration_manager', tr.digest);
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker digest', wt.digest, wt.bytes);

H.runScript(lane + '/git-sparse62.py', 'sparse-add62', 'systems_orchestration_manager', ['probes/T-HESPER-0062']);
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0062';
const mirrorStage = 'probes/T-HESPER-0062';
const files = [
  'report.md', 'report.md.gate.json', 'open-ticket-62.json', 'free-space-62-start.json', 'free-space-62-close.json',
  'live-config-pre-read62.json', 'live-config-dir-pre-list62.json', 'live-config-pre-hash62.json',
  'backup-exact62.json', 'backup62.json', 'backup/mcp_config.pre', 'live-new-content.json', 'wiring62.json',
  'live-pre-recheck62.json', 'live-write-wired62.json', 'live-write-wired62.claim.txt', 'live-write-wired62.proof.json', 'live-read-wired62.json',
  'live-rollback62.json', 'live-rollback62.claim.txt', 'live-rollback62.proof.json', 'live-read-rollback62.json',
  'live-write-back62.json', 'live-write-back62.claim.txt', 'live-write-back62.proof.json', 'live-read-back62.json',
  'live-read-final62.json', 'live-config-dir-final-list62.json',
  'checkin62-marlowe.json', 'checkin62-oriel.json', 'checkins62.json', 'authority-record-62.json', 't62-final-receipt.json',
  't0008-section62.md', 't0008-gate62.json', 'code-stage-list.json',
  'step1-open62.js', 'step2-reads62.js', 'step3-backup62.js', 'step4-wire62.js', 'step5-finalread62.js', 'backup62.py', 'free-space62.py', 'checkin62.js', 'git-sparse62.py', 'step6-final62.js', 'door62.js'
];
const staged = [];
const manifest = [];
let total = 0;
for (const flat of files) {
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('mirror source missing', flat); continue; }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm62-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes }); total += x.bytes;
}
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0062', mirror: mirrorRel, files: manifest, count: manifest.length + 1, total_bytes: total, note: 'lean text evidence; no binary, archive, database or token copy; live config wired through door with rollback proved' }, null, 2));
const wm = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror62-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0062.md', 'tickets/T-HESPER-0008.md', ...staged.filter(x => !x.startsWith('tickets/'))];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror files', manifest.length + 1, 'bytes', total + wm.bytes, 'stage', stage.length);

const msg = 'T-HESPER-0062: wire kiroku into real Antigravity mcp_config.json through door; rollback proved\n\n'
  + 'Live C:/Users/ala/.gemini/config/mcp_config.json was 0 bytes (blake3:af1349...); kept exact 0-byte backup. Wrote one-key mcpServers.kiroku block with installed kiroku binary, args [mcp], env KIROKU_DATA_DIR data-live, KIROKU_AGENT_ID hesper, KIROKU_BRIEF_BUDGET 8192: valid JSON 378 B, digest blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29. Restored backup through door and proved exact 0-byte digest match; wrote wired content back once more; final live file 378 B digest ed93c66d..., valid JSON. Switch on when mcpServers.kiroku present, off when absent; Antigravity App, IDE and CLI share this one file; exact off steps in ticket. No Antigravity session started, so live load unproven; no daemon/data-live init; timeouts 300 s connect / 180 s per call stated. Free space 1.208 GiB at 13:09Z and 1.207 GiB at 13:10Z. Lifestream refused 2 times; no Debian claim. Gate T62 ' + gf.g.findings + '/' + (gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose) + '; tracker ' + gt.findings + '/' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + '. Mirror lean.\n';
fs.writeFileSync(lane + '/commit-msg.txt', msg);
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T62;
fs.writeFileSync(lane + '/commit-claim.txt', claim);
const proof = H.sign(lane + '/commit-claim.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T62, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse((cres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T62], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-code.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse((pres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('push held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({
  commit: cout.head, pushed_head: pout.head, msg_digest: msgDg, staged_count: stage.length,
  t62_digest: tree62.digest, t62_bytes: tree62.bytes, root_ticket: { digest: rootTicket.digest, bytes: rootTicket.bytes },
  tracker_digest: wt.digest, authority_receipt: auth.digest,
  live_before: { digest: 'blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262', bytes: 0 },
  live_after: { digest: 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29', bytes: 378 },
  gate: { findings: gf.g.findings, prose: gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, receipt: H.hash(lane + '/report.md.gate.json') },
  tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc },
  mirror_count: manifest.length + 1, mirror_bytes: total + wm.bytes, pushed_head_file: pout
}, null, 2));
console.log('final-head', pout.head);
