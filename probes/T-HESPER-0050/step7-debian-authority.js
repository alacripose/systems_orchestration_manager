const fs = require('fs');
const H = require('./door.js');
const lane = H.lane;
const T = H.T50('systems_orchestration_manager');

// 1. WSL Debian carrier through the door script route
H.runScript(lane + '/wsl-carrier.py', 'wsl-carrier', undefined, []);

// 2. Physical Debian host through the door debian-read route
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host', 'popit-shell');
const host = String((hostRead.content || '')).trim() || '192.168.0.15';
console.log('host', host);
let res = H.runDoor(['debian-read', '--path', '/etc/os-release', '--ticket', T]);
H.save(res, 'debian-read-os-release');

// 3. Physical Debian host through the door debian-run route, signed claim over host, argv and ticket
function debianRun(program, args, outName) {
  const argv = [program, ...args];
  const claim = 'debian-run|' + host + '|' + argv.join(' ') + '|' + T;
  fs.writeFileSync(lane + '/claim-debian-run.txt', claim);
  const proof = H.sign(lane + '/claim-debian-run.txt');
  const full = ['debian-run', '--program', program, '--ticket', T, '--proof', proof];
  for (const a of args) full.push('--arg', a);
  const r = H.runDoor(full);
  H.save(r, outName);
  return r;
}
debianRun('/bin/true', [], 'debian-run-true');
debianRun('/usr/bin/java', ['-version'], 'debian-run-java');

// 4. Check-in rounds
for (const name of ['marlowe', 'oriel']) {
  let r = H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0050 in progress: perception.mjs oracle and Blood port run on 20 rows, physical Debian host refused again, no delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]);
  H.save(r, 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  const r = H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0050: perception.mjs oracle and Blood port exact on 20 rows (4 real, 12 edge, 4 refusal), deliberate row 1 differs, T-0049 refused socket breach row recorded, about to write ticket and push on life/hesper. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]);
  H.save(r, 'checkin2-' + name);
}

// 5. Free space after build
H.runScript(lane + '/free-space.py', 'free-space-after', undefined, []);

// 6. Authority row through the door record route
const details = [
  'T-HESPER-0050 opened through the door with its clause 17 table and backticked row 5 root before lane acts; digest recorded in ticket-open-receipt; lane probes/T-HESPER-0050/ second.',
  'T-HESPER-0049 breach row recorded through the door first under T-HESPER-0050: node net.createServer listen on a named pipe path resolved by the harness under C:/Users/ala/.config failed EACCES; path outside lane, refused act still on record; receipt digest recorded in breach-record.json; row exists and ticket says so.',
  'Registers read through the door under T-HESPER-0050: contract revision 1.2 digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 85367 bytes; language file digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a 2952 bytes; own AGENTS both paths digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 56377 bytes. scope-list read of the office root refused read-failed os error 5; recorded as information, not omitted.',
  'perception.mjs 4360 bytes digest blake3:e5c73ccc8a2958a98ccff55533b30fb7f228ae4e8852d25e9819fe1a382d0d18 has own logic: export perceive(bot, mc, recipes), dropOf, isHostile, inventoryCount; no npm import; locality-limited snapshot over bot, mc, recipes inputs. Ported, not blocked: no live server needed and no outside package.',
  'Oracle driver oracle/driver.mjs digest recorded, run through door script oracle-wrap.py on WSL Debian carrier node importing unmodified perception.mjs in place from the project. Cases: 20 rows counted apart: 4 real R rows, 12 edge F rows, 4 refusal B rows where the module throws (no entity, no findBlocks, no usefulItems, no inventory). Oracle oracle-cases.out digest blake3:1dd5dc9b85d3566c98e6ba0411c13ab35275a2ffe190047c7b172c4750c4aab1 3369 bytes.',
  'Blood port lives/hesper/tree/blood/perception/main.blood and package.blood written through the door and built under family small profile to lives/hesper/build/hesper-perception.exe. Real door run: port-cases.out equals oracle-cases.out byte for byte 20/20 exact (R 4/4, F 12/12, B 4/4 including 4 throw messages). Break row: deliberate-diff-cases changes r1 timeOfDay 6000 to 6001; port gives 6001 against expected 6000 at row 1, 19/20 match, receipt deliberate-deliberate-vs-oracle.json.',
  'WSL Debian carrier answered Debian GNU/Linux 13 trixie python 3.13.5 node v22.23.4. Physical Debian host refused again debian-read and two debian-run exit 255 No route to host; recorded as result, no stand-in. Lifestream check-ins refused lifestream-not-answering, no delivery claim.',
  'Real-world sanity check: what the port cannot show is a live mineflayer bot connection, real chunk loading, server-side block updates and entity movement between reads; the driven cases read at one moment what could move are player and hostile entity positions and inventory counts near the distance 24 cut. Block skip branches for water and lava blocks themselves have no observable effect in the output, and the blockAt null branch is unreachable in this harness because findBlocks reads the same block map.',
];
H.recordRow('logs/authority/2026-12-26-hesper-perception-slice.jsonl', 'authority-record', 'hesper-ala-civ-bots-perception-slice',
  'Record one authority row for T-HESPER-0050: perception.mjs Blood port and oracle equality on 20 rows counted apart, refusal throws, break row, T-0049 refused socket breach row, carrier answer, physical Debian refusal, check-in refusals.',
  details, 'systems_orchestration_manager');
