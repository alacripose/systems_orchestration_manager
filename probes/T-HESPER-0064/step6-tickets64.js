const fs = require('fs');
const cp = require('child_process');
const H = require('./door64.js');
const lane = H.lane;
const root = H.root;
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const T64sys = H.T64('systems_orchestration_manager');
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
function patchReport(s, v) {
  if (/@@G64_F@@/.test(s)) {
    return s.replace(/@@G64_F@@/g, v.f).replace(/@@G64_P@@/g, v.p).replace(/@@G64_W@@/g, v.w).replace(/@@G64_FL@@/g, v.fl).replace(/@@G64_D@@/g, v.d).replace(/@@G64_PIN@@/g, v.pin).replace(/@@G64_R@@/g, v.r);
  }
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt blake3:[0-9a-f]{64}\./, seg);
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
const gr = gateLoop('report.md', patchReport);
console.log('report gate', gr.status, gr.g.findings, gr.g.prose_strings != null ? gr.g.prose_strings : gr.g.prose, H.hash(lane + '/report.md'));
const rootTicket = writeTicket('report.md', 'tickets/T-HESPER-0064.md', T64sys, 't64-root-ticket');
if (!rootTicket.held) process.exit(1);
const tree64 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0064.md', 't64-tree-ticket', 'systems_orchestration_manager');
if (!tree64.held) { console.log('tree write failed', tree64.refusal); process.exit(1); }
console.log('tree ticket', tree64.digest, tree64.bytes);
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker64-final', 'systems_orchestration_manager');
if (!tr.held || tr.digest !== 'blake3:e17e42ea29120570f7fa9f809d516b1d24e0395e63f29f998cb9e583643647ae') { console.log('tracker moved or failed', tr.refusal || '', tr.digest); process.exit(1); }
let sectionFile = 't0008-section64.md';
let s0 = fs.readFileSync(lane + '/' + sectionFile, 'utf8').replace(/@@T64_DIGEST@@/g, tree64.digest).replace(/@@T64_BYTES@@/g, tree64.bytes);
fs.writeFileSync(lane + '/' + sectionFile, s0);
let gt = {}, gtrc = '';
for (let i = 0; i < 8; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/' + sectionFile], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section64.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/' + sectionFile], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate64.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate64.json');
  const before = fs.readFileSync(lane + '/' + sectionFile, 'utf8');
  let after = before.replace(/@@GT64_F@@/g, gt.findings).replace(/@@GT64_P@@/g, (gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@GT64_R@@/g, gtrc);
  after = after.replace(/Tracker section gate: findings (\d+|@@GT64_F@@), prose (\d+|@@GT64_P@@), receipt (blake3:[0-9a-f]{64}|@@GT64_R@@)/, 'Tracker section gate: findings ' + gt.findings + ', prose ' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + ', receipt ' + gtrc);
  fs.writeFileSync(lane + '/' + sectionFile, after);
  if (after === before) break;
}
console.log('tracker gate', gt.findings, gt.prose_strings != null ? gt.prose_strings : gt.prose, gtrc);
const tbody = tr.content + fs.readFileSync(lane + '/' + sectionFile, 'utf8');
fs.writeFileSync(lane + '/t0008-body64.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body64.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt64', 'systems_orchestration_manager', tr.digest);
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker digest', wt.digest, wt.bytes);
fs.writeFileSync(lane + '/tickets64-receipt.json', JSON.stringify({ root_ticket: { digest: rootTicket.digest, bytes: rootTicket.bytes }, tree_ticket: { digest: tree64.digest, bytes: tree64.bytes }, tracker: { digest: wt.digest, bytes: wt.bytes }, report_gate: { findings: gr.g.findings, prose: gr.g.prose_strings != null ? gr.g.prose_strings : gr.g.prose, receipt: H.hash(lane + '/report.md.gate.json'), gate_digest: gr.g.gate_digest || gr.g.digest, pin: gr.g.pin }, tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc, gate_digest: gt.gate_digest || gt.digest, pin: gt.pin } }, null, 2));
console.log(JSON.stringify({ root: rootTicket.digest, tree: tree64.digest, tracker: wt.digest }));
