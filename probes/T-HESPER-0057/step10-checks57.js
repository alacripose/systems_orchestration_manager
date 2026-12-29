const fs = require('fs');
const H = require('./door57.js');
const lane = H.lane;
const T = H.T57('systems_orchestration_manager');
H.runScript(lane + '/wsl-carrier57.py', 'wsl-carrier', 'systems_orchestration_manager');
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host', undefined, H.T57('popit-shell'));
H.save(H.runDoor(['debian-read', '--path', '/etc/os-release', '--ticket', T]), 'debian-read-os-release');
const host = String(hostRead.content || '').trim() || '192.168.0.15';
function debianRun(program, args, outName) {
  const claim = 'debian-run|' + host + '|' + [program, ...args].join(' ') + '|' + T;
  fs.writeFileSync(lane + '/claim-debian-run.txt', claim);
  const proof = H.sign(lane + '/claim-debian-run.txt');
  const full = ['debian-run', '--program', program, '--ticket', T, '--proof', proof];
  for (const a of args) full.push('--arg', a);
  H.save(H.runDoor(full), outName);
}
debianRun('/bin/true', [], 'debian-run-true');
debianRun('/usr/bin/java', ['-version'], 'debian-run-java');
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0057: body.mjs read through door, found live mineflayer motor with async bot calls and npm vec3/pathfinder; recording blocked proof and defect ticket T58. No kiroku live change. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0057: blocked port proof, T58 defect ticket, tracker/gate/commit next. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-' + name);
}
H.runScript(lane + '/free-space57.py', 'free-space-now', 'systems_orchestration_manager');
