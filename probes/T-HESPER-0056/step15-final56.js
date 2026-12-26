const fs = require('fs');
const cp = require('child_process');
const H = require('./door56.js');
const root = H.root, lane = H.lane;
const T = H.T56('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
let text = fs.readFileSync(lane + '/plan.md', 'utf8');
text = text.replace('Opening ticket digest blake3:557d180b9afb858372cccfa9334d9be51bae861382d7ee9e70ac810566693d49', 'Opening ticket digest blake3:051c76a9fe519edb2f7fbf5acb167b6561e8fe50fca02876dc701dcd28546f17');
text = text.replace('final digest computed after gate.', 'final digest is in ticket-final-receipt.json.');
text = text.replace(/receipt ticket-gate-final\.json digest (?:to-be-computed|blake3:[0-9a-f]{64})\./g, 'receipt ticket-gate-final.json digest blake3:557d180b9afb858372cccfa9334d9be51bae861382d7ee9e70ac810566693d49.');
fs.writeFileSync(lane + '/plan.md', text);
let g = {};
for (let i = 0; i < 2; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/plan.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/ticket-rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/plan.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/ticket-gate-final.json', r.stdout || '');
  try { g = JSON.parse(r.stdout || '{}'); } catch (e) {}
  const rc = H.hash(lane + '/ticket-gate-final.json');
  let next = fs.readFileSync(lane + '/plan.md', 'utf8');
  next = next.replace(/receipt ticket-gate-final\.json digest (?:to-be-computed|blake3:[0-9a-f]{64})\./g, 'receipt ticket-gate-final.json digest ' + rc + '.');
  next = next.replace(/findings \d+, prose strings \d+/g, 'findings ' + g.findings + ', prose strings ' + (g.prose_strings || g.prose));
  if (next === fs.readFileSync(lane + '/plan.md', 'utf8')) break;
  fs.writeFileSync(lane + '/plan.md', next);
}
let rr = cp.spawnSync(rw, ['gate', lane + '/plan.md'], { cwd: root, encoding: 'utf8' });
fs.writeFileSync(lane + '/ticket-gate-final.json', rr.stdout || '');
try { g = JSON.parse(rr.stdout || '{}'); } catch (e) {}
const dg = H.hash(lane + '/plan.md');
const bytes = fs.statSync(lane + '/plan.md').size;
console.log('final plan', dg, bytes, 'gate', rr.status, g.findings, g.prose_strings || g.prose, g.gate_digest || g.digest, g.pin, 'receipt', H.hash(lane + '/ticket-gate-final.json'));
const s = fs.readFileSync(lane + '/plan.md', 'utf8');
console.log('opening fixed', s.includes('Opening ticket digest blake3:051c76a9'));
console.log('placeholder gone', !s.includes('to-be-') && !s.includes('__'));
const dest = root + '/tickets/T-HESPER-0056.md';
const claim = 'write|' + H.win(dest) + '|' + dg + '|' + T;
fs.writeFileSync(lane + '/ticket-final-claim.txt', claim);
const proof = H.sign(lane + '/ticket-final-claim.txt');
const res = H.runDoor(['ticket', '--write', 'tickets/T-HESPER-0056.md', '--ticket', T, '--proof', proof], Buffer.from(s, 'utf8'));
const j = H.save(res, 'ticket-final-receipt');
console.log('ticket write', j.held, j.bytes, j.digest, j.refusal || '');
if (!j.held) process.exit(1);
fs.writeFileSync(lane + '/final-ticket-digest.txt', dg + ' ' + bytes + '\n');
