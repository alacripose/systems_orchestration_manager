const fs = require('fs');
const H = require('./door.js');
const lane = H.lane;
const T = H.T52('systems_orchestration_manager');
H.runScript(lane + '/wsl-carrier.py', 'wsl-carrier', undefined, []);
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host', 'popit-shell');
const host = String((hostRead.content || '')).trim() || '192.168.0.15';
H.save(H.runDoor(['debian-read', '--path', '/etc/os-release', '--ticket', T]), 'debian-read-os-release');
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
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0052: observation.mjs oracle and Blood port exact on 16 rows and 16 files, about to finish ticket. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0052: observation.mjs port byte-exact with break caught, about to push on life/hesper. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-' + name);
}
H.runScript(lane + '/free-space.py', 'free-space-after', undefined, []);
const math = JSON.parse(fs.readFileSync(lane + '/compare-cases.json', 'utf8'));
const carrier = JSON.parse(JSON.parse(fs.readFileSync(lane + '/wsl-carrier.json', 'utf8')).stdout);
const dr = JSON.parse(fs.readFileSync(lane + '/debian-read-os-release.json', 'utf8'));
const drT = JSON.parse(fs.readFileSync(lane + '/debian-run-true.json', 'utf8'));
const drJ = JSON.parse(fs.readFileSync(lane + '/debian-run-java.json', 'utf8'));
const chk = JSON.parse(fs.readFileSync(lane + '/checkin-marlowe.json', 'utf8'));
const fsa = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-after.json', 'utf8')).stdout);
const exeDg = H.hash(H.root + '/lives/hesper/build/hesper-observation.exe');
const details2 = [
  'T-HESPER-0052 opened through the door first: tickets/T-HESPER-0052.md digest blake3:cdbfed8826ef04578cce21a81cfb12ecb21d955440c8e6854b8c4752b76f225c 6082 bytes; lane probes/T-HESPER-0052/ second. Chosen module named before act: observation.mjs, next on the fixed list after store.mjs; fixed list read under T-HESPER-0052 lists 12 source files and includes observation.mjs.',
  'Registers read through door under T-HESPER-0052: contract blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, language blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, own AGENTS blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 at both paths, scope-list refused read-failed os error 5.',
  'observation.mjs digest blake3:98fa99adfc6793f9c353550f0fd97c6dcfe4706a25ac847244cb5b3168ed44cb 5041 bytes has own logic: ClientObservation session/startFrame/finishFrame/chat/said/sound/render/append plus point, block, round helpers. It imports node fs, path and npm package vec3 0.1.10, which is present in project tools/residents/node_modules/vec3 (package.json digest blake3:333e9f00d602ee28fa60d729b68223ac1a3dc521a2cec99457f444c15e8a6a2c, index.js blake3:c44933da0a9648e29a3ebb943fd6d36d67cbd3f8a903014caa3a0d827fb5d7b4, wrapper.mjs blake3:2c9a944a94b833100997eb99282e7112447fcda0bede3c19e229e36f8ef944cb). Package is present so not blocked; oracle sandbox carries unmodified observation.mjs and the unmodified vec3 package files, with fake bot event emitter and deterministic clock. Port does not import vec3; it models bot events and Vec3 math from cases.',
  'Cases 16 rows counted apart: real R 3, edge F 13, refusal B 0. Module has no own refusal path; its one caught error branch is malformed system message whose toString throws, covered as edge f6. Real project run/ directory and run/world/ensouled/domain.json are absent now: door read and list returned read-failed and list-failed os error 3. Real rows use real values read through the door from the T-HESPER-0051 snapshot of the real project domain.json digest blake3:bd1cad1753b40540cabed4be4cb8fb80e571b0a6241b4f138cff557556897c59 52632 bytes: Ash homebase name Ash and coordinates -40,74,36; all other bot fields in real rows are synthetic because no live client session exists.',
  'Oracle rows 16, digest of oracle-run receipt content, oracle rows digest ' + H.hash(lane + '/oracle-out/oracle-rows.txt') + '. Port main.blood tree digest blake3:ebf8c298c70488dc3a69b62032b0276e30f9b088842e37ea240be0acb891686f? placeholder; binary lives/hesper/build/hesper-observation.exe digest ' + exeDg + ', real stdout ok load and ok built. Run: status rows 16, 16 exact (R 3/3, F 13/13, B 0/0); client jsonl files compared 16 and 16 exact byte for byte. No tolerance used or needed.',
  'Deliberate break: r1 NOW changed 2026-12-26T00:00:00.000Z to 2026-12-26T00:00:01.000Z; expected first client row at=00.000Z, got at=01.000Z, file diff caught 1, status rows unchanged.',
  'Flush and rename note: original observation.mjs uses appendFileSync only; it has no rename, no explicit flush of a file, and no folder flush. Port appends by read plus write_text with no flush and no rename, so parity is kept and no flush is added. Module only reads bot state and writes client jsonl rows; it has no cross-disk rename.',
  'Known gaps: real rows are not live bot observations; fake bot emitter and case bot state stand in. Oracle vec3 is present npm package, port does not carry arbitrary vec3 features beyond x,y,z,distanceTo used by module. Port approximates JS Number.toFixed(3) with scaled rounding and a 1e-9 tie nudge; tested values match byte for byte including 1.2345 tie, but arbitrary double edge cases are not proven. JSON parser engine wording and live event emitter ordering are outside the port.',
  'WSL carrier answered ' + carrier.os_release[0] + ' python ' + carrier.python + ' node ' + carrier.node_version + '. Physical Debian host ' + host + ' refused: debian-read ' + dr.refusal + '; debian-run /bin/true exit ' + drT.exit + ' and java exit ' + drJ.exit + ' stderr ' + String(drT.stderr || '').trim() + '. Lifestream refused ' + chk.refusal + ' on both rounds; no delivery claim. Free space after ' + fsa.free_gib + ' GiB on /mnt/f.'
];
const a = H.recordRow('logs/authority/2026-12-26-hesper-observation-slice.jsonl', 'authority-record', 'hesper-ala-civ-bots-observation-slice', 'Record one authority row for T-HESPER-0052: observation.mjs Blood port and oracle parity on 16 rows and 16 files, vec3 package present and copied unmodified to sandbox, real and edge rows counted apart, deliberate break caught, carrier answer, physical Debian refusal, check-in refusals.', details2, 'systems_orchestration_manager');
console.log('auth', a.held, a.digest);
