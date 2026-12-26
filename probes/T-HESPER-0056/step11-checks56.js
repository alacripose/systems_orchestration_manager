const fs = require('fs');
const H = require('./door56.js');
const lane = H.lane;
const T = H.T56('systems_orchestration_manager');
H.runScript(lane + '/wsl-carrier56.py', 'wsl-carrier', 'systems_orchestration_manager');
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host', undefined, H.T56('popit-shell'));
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
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0056: kiroku wiring decision and plan being written, no live config, rollback drill and module-load refusal row done. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0056: plan ticket/gate next, push life/hesper after refusals recorded. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-' + name);
}
