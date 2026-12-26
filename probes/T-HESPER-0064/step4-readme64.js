const fs = require('fs');
const cp = require('child_process');
const H = require('./door64.js');
const lane = H.lane;
const rw = H.root + '/lives/sable/build/stream-gate-runner.exe';
const file = lane + '/README-draft.md';
let g = {}, rc = '', status = '';
for (let i = 0; i < 10; i++) {
  let r = cp.spawnSync(rw, ['rewrite', file], { cwd: H.root, encoding: 'utf8' });
  fs.writeFileSync(file + '.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', file], { cwd: H.root, encoding: 'utf8' });
  fs.writeFileSync(file + '.gate.json', r.stdout || '');
  try { g = JSON.parse(r.stdout || '{}'); } catch (e) { g = {}; }
  rc = H.hash(file + '.gate.json');
  status = r.status;
  break;
}
console.log('readme gate', status, g.findings, g.prose_strings != null ? g.prose_strings : g.prose, rc);
const w = H.doorWrite(file, 'lives/hesper/kiroku-wiring/README.md', 'write-readme64', 'systems_orchestration_manager', null, null, 'write-readme64');
if (!w.held) process.exit(1);
const rd = H.doorRead(H.root + '/lives/hesper/kiroku-wiring/README.md', 'readme64-readback', 'systems_orchestration_manager');
const pre = H.doorRead(H.root + '/lives/hesper/kiroku-wiring/mcp_config.pre', 'backup64-read', 'systems_orchestration_manager');
const list = H.doorList(H.root + '/lives/hesper/kiroku-wiring', 'list-wiring64-after', 'systems_orchestration_manager');
const rec = { gate: { status, findings: g.findings, prose: g.prose_strings != null ? g.prose_strings : g.prose, receipt: rc, gate_digest: g.gate_digest || g.digest, pin: g.pin, files_walked: g.files_walked, floor: g.floor }, write: { held: w.held, digest: w.digest, bytes: w.bytes }, readback: { held: rd.held, digest: rd.digest, bytes: rd.bytes }, backup: { held: pre.held, digest: pre.digest, bytes: pre.bytes, content: pre.content }, listing: list.entries };
fs.writeFileSync(lane + '/readme64-receipt.json', JSON.stringify(rec, null, 2));
console.log(JSON.stringify(rec, null, 2));
if (rd.digest !== w.digest || pre.bytes !== 0) process.exit(1);
