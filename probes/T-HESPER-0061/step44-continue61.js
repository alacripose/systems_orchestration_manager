const fs = require('fs');
const cp = require('child_process');
const H = require('./door61.js');
const root = H.root, lane = H.lane;
const T61 = H.T61('systems_orchestration_manager');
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

// Load existing authority digest and remove tracker gate placeholders from report (tracker gate recorded in tracker section).
const authRaw = JSON.parse(fs.readFileSync(lane + '/authority-record-61.json', 'utf8').split('\n{')[0]);
const auth = { digest: authRaw.digest };
if (!auth.digest) { console.log('no auth digest'); process.exit(1); }
console.log('auth existing', auth.digest, authRaw.bytes);
let rpt0 = fs.readFileSync(lane + '/report.md', 'utf8');
rpt0 = rpt0.replace(/ Tracker section gate: findings @@GT61_F@@, prose @@GT61_P@@, receipt @@GT61_R@@\./, ' Tracker section gate counts and receipt are recorded in the tracker section.');
fs.writeFileSync(lane + '/report.md', rpt0);
const gf = gateLoop('report.md', (s, g, rc) => {
  const v = vals(g, rc);
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt blake3:[0-9a-f]{64}\./, seg);
});
const reportRemain = (fs.readFileSync(lane + '/report.md', 'utf8').match(/@@[A-Z0-9_]+@@/g) || []);
console.log('gate final', gf.g.findings, gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, H.hash(lane + '/report.md'), fs.statSync(lane + '/report.md').size, H.hash(lane + '/report.md.gate.json'), 'remaining', reportRemain);
if (reportRemain.length) process.exit(1);

const rootTicket = writeTicket('report.md', 'tickets/T-HESPER-0061.md', T61, 't61-final-receipt');
const tree61 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0061.md', 'mirror61-tree-ticket', 'systems_orchestration_manager');
if (!tree61.held) { console.log('tree61 write failed', tree61.refusal); process.exit(1); }
console.log('T61 tree digest', tree61.digest, tree61.bytes);

const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final61', 'systems_orchestration_manager');
if (!tr.held) { console.log('tracker read failed', tr.refusal); process.exit(1); }
let section = `\n\n## T-HESPER-0061 - first live kiroku test, lane FTS-only, real config untouched\n\n- **Ticket:** final digest \`${tree61.digest}\`, ${tree61.bytes} B; opening \`blake3:531fbb5fa800a69076982aaa941ff1d3825f83503146d0c62722f11210b4268f\`, 5,508 B. Branch \`life/hesper\`; commit/push follows.\n- **Install and free space:** kiroku v1.4.12 light binary installed through door \`write --encoding base64\` at \`lives/hesper/tools/kiroku/kiroku.exe\`, digest \`blake3:109bfbf4a75c20b6e3d5a76e91f95f002c2c5b111179cf2cfb1699d7cba2d313\`, 18,515,968 B; archive 7,042,710 B removed after unpacking; version \`kiroku 1.4.12\`. Data dir \`data-test\` only, FTS-only, config digest \`blake3:c6c95184cc30297ad3649666fa284b369c9439fda1356741887c6fd810d8d7ea\`. Free space first 1,366,777,856 B = 1.273 GiB at 2026-12-26T12:34:08Z; after stop 1,308,999,680 B = 1.219 GiB at 12:46:47Z.\n- **Measurements:** daemon pid 10672, start dispatch 12:43:33.574Z to OS StartTime 12:43:33.655Z (81 ms), health 200 at 12:43:40.456Z; OS memory via PowerShell \`Get-Process kiroku\`: working set 10,752,000 to 13,459,456 B, peak 13,815,808 B (13.18 MiB) after voices; data-test 368,630 B before daemon and 509,818 B after stop (net +141,188 B); stop sentinel 964 ms, sentinel removed, no process/port; DB/WAL/token/config/markdown digests identical before and after stop.\n- **Starts and voices:** daemon-up MCP session worked with 11 tools; daemon-absent stdio MCP auto-spawned a daemon (pid 20104, installed path) and worked, stopped by sentinel 993 ms; remote absent probe failed named \`kiroku_tool_unavailable\` with stderr HTTP endpoint failed mutual HMAC /health authentication while harness stayed alive. Marlowe search \`private-kestrel-061\` returned count 0 hits []; Hesper search returned count 1 hit \`ep-2026-12-26-hesper-private-917eb4\`.\n- **Config, ask, gap:** lane copy 0 B -> valid JSON \`mcpServers.kiroku\` block 394 B -> rollback exact 0 B digest \`blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262\`; real \`C:/Users/ala/.gemini/config/mcp_config.json\` read content-absent 0 B before and after, never changed. Door ask row A-61-01 recorded only (hash-only binary route; no door change). Named gap G-61-01: future sweeps compare observation \`.client.jsonl\` files; no sweep change in this ticket.\n- **Lifestream and gate:** Marlowe/Oriel refused \`lifestream-not-answering\` both rounds (4 refusals); no Debian claim. Authority row \`logs/authority/2026-12-26-hesper-kiroku-live-test.jsonl\` receipt \`${auth.digest}\`. Gate T61 findings ${gf.g.findings}, prose ${gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose}, receipt \`${H.hash(lane + '/report.md.gate.json')}\`. Tracker section gate: findings @@GT61_F@@, prose @@GT61_P@@, receipt @@GT61_R@@. Mirror lean under \`probes/T-HESPER-0061/\`; commit as Hesper <hesper@family>, push \`life/hesper\`, never merge.\n`;
fs.writeFileSync(lane + '/t0008-section61.md', section);
let gt = {}, gtrc = '';
for (let i = 0; i < 8; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section61.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section61.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/t0008-section61.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate61.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate61.json');
  const before = fs.readFileSync(lane + '/t0008-section61.md', 'utf8');
  let after = before.replace(/@@GT61_F@@/g, gt.findings).replace(/@@GT61_P@@/g, (gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@GT61_R@@/g, gtrc);
  after = after.replace(/Tracker section gate: findings (\d+|@@GT61_F@@), prose (\d+|@@GT61_P@@), receipt (blake3:[0-9a-f]{64}|@@GT61_R@@)/, 'Tracker section gate: findings ' + gt.findings + ', prose ' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + ', receipt ' + gtrc);
  fs.writeFileSync(lane + '/t0008-section61.md', after);
  if (after === before) break;
}
console.log('tracker gate', gt.findings, gt.prose_strings != null ? gt.prose_strings : gt.prose, gtrc);
const tbody = tr.content + fs.readFileSync(lane + '/t0008-section61.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body61.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body61.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt61', 'systems_orchestration_manager', tr.digest);
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker digest', wt.digest, wt.bytes);

H.runScript(lane + '/git-sparse61.py', 'sparse-add61', 'systems_orchestration_manager', ['probes/T-HESPER-0061']);
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0061';
const mirrorStage = 'probes/T-HESPER-0061';
const files = [
  'report.md', 'report.md.gate.json',
  'free-space-61-start.json', 'free-space-61-predaemon.json', 'free-space-61-running.json', 'free-space-61-afterstop.json',
  'download-unpack-61.json', 'write-installed-binary-b64.json', 'write-installed-binary.claim.txt', 'write-installed-binary.proof.json', 'read-installed-binary.json', 'version-lane-copy.json', 'version-installed.json', 'list-installed-dir.json',
  'init-61.json', 'read-config61-after-init.json', 'read-config61-patched.json', 'doctor-61-prestart.json', 'doctor-61-running.json',
  'osprobe-61-prestart.json', 'osprobe-61-running.json', 'osprobe-61-befstop.json', 'osprobe-61-afterstop.json',
  'list-data61-after-init.json', 'list-data61-befstop.json', 'list-data61-afterstop.json',
  'localprobe-prestart.json', 'localprobe-running-1.json', 'localprobe-running-2.json', 'localprobe-running-after-up.json', 'localprobe-running-before-stop.json', 'localprobe-after-stop.json', 'localprobe-after-autodaemon-stop.json', 'localprobe-after-remote-down.json', 'localprobe-after-timeout-check.json',
  'start-daemon61.json', 'start-dispatch61.json', 'start-daemon61-return.json', 'stop-daemon61.json', 'stop-autodaemon61.json',
  'mcp-up61-log.json', 'mcp-down61-log.json', 'mcp-remote-down61-log.json', 'cli-search-marlowe61.json', 'cli-search-hesper61.json', 'cli-boot-marlowe61.json',
  'configsim61.json', 'real-mcp-config-read.json', 'real-mcp-config-after61.json', 'configsim-copy-empty61.json', 'configsim-write-block61.json', 'configsim-read-after-block61.json', 'configsim-rollback61.json', 'configsim-read-restored61.json',
  'checkin1-marlowe.json', 'checkin1-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json', 'checkins61.json', 'checkins2-61.json',
  'authority-record-61.json', 't61-final-receipt.json', 't0008-section61.md', 't0008-gate61.json', 'code-stage-list.json',
  'step6-download61.py', 'step11-init61.js', 'step12-config61.js', 'step16-start61.js', 'daemon-bg61.js', 'step22-stop61.js', 'step24-stop-autodaemon61.js', 'localprobe61.js', 'osprobe61.py', 'mcp-harness61.js', 'step25-configsim61.js', 'git-sparse61.py', 'step44-continue61.js', 'door61.js', 'step1-open61.js', 'step2-reads61.js'
];
const staged = [];
const manifest = [];
let total = 0;
for (const flat of files) {
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('mirror source missing', flat); continue; }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm61-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes }); total += x.bytes;
}
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0061', mirror: mirrorRel, files: manifest, count: manifest.length + 1, total_bytes: total, note: 'lean text evidence; no binary, archive, database, token or resource copy; no live Antigravity config change' }, null, 2));
const wm = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror61-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0061.md', 'tickets/T-HESPER-0008.md', ...staged.filter(x => !x.startsWith('tickets/'))];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror files', manifest.length + 1, 'bytes', total + wm.bytes, 'stage', stage.length);

const msg = 'T-HESPER-0061: first live kiroku test FTS-only in lane; real Antigravity config untouched\n\n'
  + 'Installed kiroku 1.4.12 through door base64 write at lives/hesper/tools/kiroku/kiroku.exe (blake3:109bfbf4..., 18,515,968 B), archive removed after unpacking. Used data-test only, FTS-only, config digest blake3:c6c95184... . Daemon pid 10672: working set 10.26 to 12.84 MiB, peak 13,815,808 B (13.18 MiB) at 12:45:33Z; data-test 368,630 B before daemon, 509,818 B after stop; sentinel stop 964 ms; DB/WAL/token/config/markdown digests identical before and after stop; free space 1.273 GiB at 12:34Z and 1.219 GiB at 12:46Z. Daemon-up MCP session worked; daemon-absent stdio path auto-spawned and worked; remote absent path failed named kiroku_tool_unavailable while harness stayed alive. Marlowe search private note count 0 hits [], Hesper count 1 hit. Lane config copy block 394 B valid JSON rolled back to exact 0 B digest af1349...; real mcp_config.json read content-absent 0 B before and after, not changed. Door ask row A-61-01 recorded only; observation .client.jsonl named gap G-61-01 only. Lifestream refused 4 times; no Debian claim. Gate T61 ' + gf.g.findings + '/' + (gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose) + '; tracker ' + gt.findings + '/' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + '. Mirror lean.\n';
fs.writeFileSync(lane + '/commit-msg.txt', msg);
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T61;
fs.writeFileSync(lane + '/commit-claim.txt', claim);
const proof = H.sign(lane + '/commit-claim.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T61, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse((cres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T61], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-code.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse((pres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('push held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({
  commit: cout.head, pushed_head: pout.head, msg_digest: msgDg, staged_count: stage.length,
  t61_digest: tree61.digest, t61_bytes: tree61.bytes, root_ticket: { digest: rootTicket.digest, bytes: rootTicket.bytes },
  tracker_digest: wt.digest, authority_receipt: auth.digest,
  gate: { findings: gf.g.findings, prose: gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, receipt: H.hash(lane + '/report.md.gate.json') },
  tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc },
  mirror_count: manifest.length + 1, mirror_bytes: total + wm.bytes, pushed_head_file: pout
}, null, 2));
console.log('final-head', pout.head);
