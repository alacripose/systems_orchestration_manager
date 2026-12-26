const fs = require('fs');
const cp = require('child_process');
const H = require('./door64.js');
const lane = H.lane;
const root = H.root;
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const T64sys = H.T64('systems_orchestration_manager');
function vals(g, rc) {
  return { f: g.findings, p: (g.prose_strings != null ? g.prose_strings : g.prose), w: (g.files_walked != null ? g.files_walked : 'unknown'), fl: (g.floor != null ? g.floor : 'unknown'), d: (g.gate_digest || g.digest || 'unknown'), pin: (g.pin || 'unknown'), r: rc };
}
function patchReport(s, v) {
  if (/@@G64_F@@/.test(s)) {
    return s.replace(/@@G64_F@@/g, v.f).replace(/@@G64_P@@/g, v.p).replace(/@@G64_W@@/g, v.w).replace(/@@G64_FL@@/g, v.fl).replace(/@@G64_D@@/g, v.d).replace(/@@G64_PIN@@/g, v.pin).replace(/@@G64_R@@/g, v.r);
  }
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt [^\n]*?\./, seg);
}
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
    const after = patchFn(before, vals(g, rc));
    fs.writeFileSync(lane + '/' + file, after);
    if (after === before) break;
  }
  return { g, rc, status };
}
let rep = fs.readFileSync(lane + '/report.md', 'utf8');
rep = rep.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt [^\n]*?\./, 'Gate writer rewrite and pinned gate run: findings @@G64_F@@, prose strings @@G64_P@@, files walked @@G64_W@@, floor @@G64_FL@@, gate digest @@G64_D@@, pin @@G64_PIN@@, receipt @@G64_R@@.');
fs.writeFileSync(lane + '/report.md', rep);
const gr = gateLoop('report.md', patchReport);
const repAfter = fs.readFileSync(lane + '/report.md', 'utf8');
if (/undefined/.test(repAfter) || /@@G64/.test(repAfter)) { console.log('PATCH FAILED', repAfter.slice(-2000)); process.exit(1); }
console.log('report gate fixed', gr.status, gr.g.findings, gr.g.prose_strings, H.hash(lane + '/report.md.gate.json'));
// write root ticket through ticket command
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
const rootTicket = writeTicket('report.md', 'tickets/T-HESPER-0064.md', T64sys, 't64-root-ticket-fixed');
if (!rootTicket.held) process.exit(1);
const tree64 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0064.md', 't64-tree-ticket-fixed', 'systems_orchestration_manager');
if (!tree64.held) { console.log('tree write failed', tree64.refusal); process.exit(1); }
console.log('tree ticket fixed', tree64.digest, tree64.bytes);
// rebuild tracker section from current section file, updating tree digest/bytes, then regate
let sec = fs.readFileSync(lane + '/t0008-section64.md', 'utf8');
sec = sec.replace(/blake3:f1f90991e6a327ff7623790352e5e56b536158bcf81008473bab9e4627410627/g, tree64.digest).replace(/15114 B/g, tree64.bytes + ' B');
fs.writeFileSync(lane + '/t0008-section64.md', sec);
let gt = {}, gtrc = '';
for (let i = 0; i < 8; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section64.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section64.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/t0008-section64.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate64.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate64.json');
  const before = fs.readFileSync(lane + '/t0008-section64.md', 'utf8');
  let after = before.replace(/Tracker section gate: findings \d+, prose \d+, receipt blake3:[0-9a-f]{64}/, 'Tracker section gate: findings ' + gt.findings + ', prose ' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + ', receipt ' + gtrc);
  fs.writeFileSync(lane + '/t0008-section64.md', after);
  if (after === before) break;
}
console.log('tracker gate fixed', gt.findings, gt.prose_strings != null ? gt.prose_strings : gt.prose, gtrc);
const orig = JSON.parse(fs.readFileSync(lane + '/read-tracker64-before.json', 'utf8'));
const tbody = orig.content + fs.readFileSync(lane + '/t0008-section64.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body64.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body64.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt64-fixed', 'systems_orchestration_manager', 'blake3:4d90a3802b0ece28c7c3c3deee18bfd28996a84022d775cdd05a8ed7976bcd75');
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker fixed', wt.digest, wt.bytes);
fs.writeFileSync(lane + '/tickets64-receipt.json', JSON.stringify({ root_ticket: { digest: rootTicket.digest, bytes: rootTicket.bytes }, tree_ticket: { digest: tree64.digest, bytes: tree64.bytes }, tracker: { digest: wt.digest, bytes: wt.bytes }, report_gate: { findings: gr.g.findings, prose: gr.g.prose_strings != null ? gr.g.prose_strings : gr.g.prose, receipt: H.hash(lane + '/report.md.gate.json'), gate_digest: gr.g.gate_digest, pin: gr.g.pin }, tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc, gate_digest: gt.gate_digest, pin: gt.pin } }, null, 2));
console.log(JSON.stringify({ root: rootTicket.digest, tree: tree64.digest, tracker: wt.digest, report_receipt: H.hash(lane + '/report.md.gate.json'), tracker_receipt: gtrc }));
