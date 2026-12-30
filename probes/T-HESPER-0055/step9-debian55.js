const fs = require('fs');
const cp = require('child_process');
const H = require('./door55.js');
const lane = H.lane;
const T = H.T55('systems_orchestration_manager');
H.runScript(lane + '/wsl-carrier.py', 'wsl-carrier', undefined, [], T);
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host', undefined, H.T55('popit-shell'));
const host = String(hostRead.content || '').trim() || '192.168.0.15';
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
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0055: frame.mjs oracle and Blood port byte exact on 70 rows (45 R, 25 F, 0 B), deliberate r01 break caught, about to finish ticket. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0055: frame.mjs port exact and gate/ticket next, push life/hesper after refusals recorded. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-' + name);
}
H.runScript(lane + '/free-space.py', 'free-space-after', undefined, [], T);
const carrier = JSON.parse(JSON.parse(fs.readFileSync(lane + '/wsl-carrier.json', 'utf8')).stdout);
const dr = JSON.parse(fs.readFileSync(lane + '/debian-read-os-release.json', 'utf8'));
const drT = JSON.parse(fs.readFileSync(lane + '/debian-run-true.json', 'utf8'));
const drJ = JSON.parse(fs.readFileSync(lane + '/debian-run-java.json', 'utf8'));
const chk = JSON.parse(fs.readFileSync(lane + '/checkin-marlowe.json', 'utf8'));
const fsa = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-after.json', 'utf8')).stdout);
const cmp = JSON.parse(fs.readFileSync(lane + '/compare-cases.json', 'utf8')).summary;
const delib = JSON.parse(fs.readFileSync(lane + '/deliberate-deliberate-vs-oracle.json', 'utf8'));
const frameDg = JSON.parse(fs.readFileSync(lane + '/read-frame-mjs.json', 'utf8')).digest;
const corpusDg = JSON.parse(fs.readFileSync(lane + '/read-corpus-mjs.json', 'utf8')).digest;
const buildExe = H.root + '/lives/hesper/build/hesper-frame.exe';
const exeBytes = fs.statSync(buildExe).size;
const exeDg = H.hash(buildExe);
const details = [
  'T-HESPER-0055 opened through door prove-write first: tickets/T-HESPER-0055.md opening digest blake3:ea42aedd49c9d77df8d024c74c733b982dc631790660175304931e218f10c40a, 4414 bytes; lane probes/T-HESPER-0055/ second.',
  'Registers read: contract ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 85367, language 40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, own AGENTS both paths 2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296, fixed list af7a1558...; scope-list refused read-failed once.',
  'Module named before act: frame.mjs digest ' + frameDg + ' 6250 bytes; corpus.mjs digest ' + corpusDg + ' 4273 bytes; real resources prose_lexicon.tsv 1495801 B, prose_baseline.tsv 585 B, prose_cues.tsv 2119 B read through door, target repo read-only.',
  'Oracle: WSL Debian carrier /usr/local/bin/node runs unmodified frame.mjs and corpus.mjs copied byte-for-byte into oracle-sandbox, oracle-fixture and oracle-empty trees with matching resource paths; oracle-run exit 0 held true, 70 rows. Clock tick and index are case inputs; wrap/reset edge rows f19 tick 4294967295 index 4294967295, f20 tick 0 index 5, f21 tick -1 index -2.',
  'Blood port: lives/hesper/tree/blood/frame/main.blood and package.blood written through door; built with blood.exe --release using db lives/hesper/build/corpus-db and family small profile to lives/hesper/build/hesper-frame.exe ' + exeBytes + ' bytes digest ' + exeDg + '; load exit 0 held true ok: load, build exit 0 held true ok: built hesper_frame.main.',
  'Compare: port-run exit 0 held true; ' + cmp.rows_exact + '/' + cmp.rows + ' rows byte exact, 0 diffs; real_R ' + cmp.real_R + ', edge_F ' + cmp.edge_F + ', refusal_B ' + cmp.refusal_B + '. R rows use real corpus resources and real baseline/lexicon/cue words; F rows use fixture/empty-cue resources and edge values (null utterance, omitted args, huge/zero/negative ticks, leading-zero count, comma stripping). No tolerance needed: rows are strings/integers, internal f64 only drives threshold checks and outputs no float.',
  'Early-return parity finding preserved, not fixed: frame.mjs empty-token branch passes 12 args to 13-param frame(), so result has claimShape [], residue text string, and utterance omitted by JSON.stringify. Port reproduces that exact shape on f17/f18/f19; fixing it would have broken parity.',
  'Deliberate break: changed r01 utterance from "you must execute 2 tasks" to "you must execute 3 tasks" in deliberate-cases.json; port output differed on r01 only, expected objectCount ' + delib.expected_objectCount + ' got ' + delib.got_objectCount + ', diff_count ' + delib.diff_count + ', all other 69 rows unchanged. Branch note: comma stop check inside parseFrame is unreachable through corpus.tokens because tokenizer emits no comma token; r16 "read a, b" records comma being dropped by tokenizer; B=0 because frame.mjs has no per-input refusal branch (only module-load failure on missing corpus file).',
  'What port cannot show: no live game session needed; module is pure over corpus resources and case inputs. Does not show JVM FrameParser parity, other resource sets beyond real/fixture/empty, huge-number parseInt overflow beyond tested values, non-ASCII casefolding, or file output (module returns objects/strings only). Read at one moment that could move: resource TSV digests, frame.mjs/corpus.mjs digests, oracle node version, case list, compiled binary.',
  'WSL carrier answered ' + carrier.os_release[0] + ' python ' + carrier.python + ' node ' + carrier.node_version + '; physical Debian host ' + host + ' refused: debian-read ' + dr.refusal + ' detail ' + dr.detail + '; debian-run /bin/true exit ' + drT.exit + ' and java exit ' + drJ.exit + ' (No route to host). Lifestream refused ' + chk.refusal + ' both rounds; no delivery claim. Free space before 1.451 GiB after ' + fsa.free_gib + ' GiB on /mnt/f; before/after only, other processes active.'
];
grade: 0;
const a = H.recordRow('logs/authority/2026-12-26-hesper-frame-slice.jsonl', 'authority-record', 'hesper-ala-civ-bots-frame-slice', 'Record one authority row for T-HESPER-0055: frame.mjs oracle on WSL carrier vs Blood port under blood/frame, 70 rows byte exact (45 R, 25 F, 0 B), deliberate r01 break caught, original early-return arg-shift bug preserved, real resources read-only, carrier answer, Debian and check-in refusals.', details, 'systems_orchestration_manager');
console.log('auth', a.held, a.digest);
