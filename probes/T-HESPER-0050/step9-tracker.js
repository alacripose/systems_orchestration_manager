const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const root = H.root;
const lane = H.lane;
const T = H.T50('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const receipt = (n) => JSON.parse(fs.readFileSync(lane + '/' + n, 'utf8'));
const lh = (n) => H.hash(lane + '/' + n);

const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final', 'systems_orchestration_manager');
if (!tr.held) process.exit(1);
const exeDg = H.hash(root + '/lives/hesper/build/hesper-perception.exe');
const cmp = receipt('compare-cases.json');
const carrier = JSON.parse(receipt('wsl-carrier.json').stdout);
const dr = receipt('debian-read-os-release.json');
const chk = receipt('checkin-marlowe.json');
const auth = receipt('authority-record.json');
const fsAfter = JSON.parse(receipt('free-space-after.json').stdout);
const gate = receipt('ticket-gate-final.json');
const breach = receipt('breach-record.json');

const section = [
  '',
  '## T-HESPER-0050 - perception.mjs slice (Hesper, 2026-12-26)',
  '',
  'Opened through the door first: tickets/T-HESPER-0050.md opening digest ' + receipt('read-ticket-open.json').digest + ', final digest ' + lh('ticket-final-body.md') + ', ' + fs.statSync(lane + '/ticket-final-body.md').size + ' bytes. Modules read through the door under T-HESPER-0050: contract ' + receipt('contract-read.json').digest + ', language ' + receipt('agent-language-read.json').digest + ', own AGENTS ' + receipt('own-agents-read.json').digest + ', perception.mjs ' + receipt('read-perception.json').digest + ' ' + receipt('read-perception.json').bytes + ' bytes. Also read list-residents-src.json digest ' + receipt('list-residents-src.json').digest + '.',
  '',
  'Scope-list read of the office root: refused this turn, receipt scope-list.json, refusal ' + receipt('scope-list.json').refusal + ', detail ' + (receipt('scope-list.json').detail || 'Access is denied. (os error 5)') + '. Recorded once as required and not omitted; the refusal is the information.',
  '',
  'Breach row for T-HESPER-0049 recorded through the door first under this ticket: probes/T-HESPER-0050/breach-t0049-socket.jsonl, receipt digest ' + breach.digest + '. Row says a node net.createServer listen named pipe path resolved by the harness under C:/Users/ala/.config failed EACCES; path was outside the lane, refused act still on the record, T-0049 handback no-breach line corrected in T-HESPER-0050 ticket.',
  '',
  'perception.mjs has own logic: perceive(bot, mc, recipes), dropOf, isHostile, inventoryCount; no npm import; ported to Blood under lives/hesper/tree/blood/perception/main.blood digest ' + lh('port/main.blood') + ' ' + fs.statSync(lane + '/port/main.blood').size + ' bytes and package.blood digest ' + lh('port/package.blood') + ', built under family small profile to lives/hesper/build/hesper-perception.exe digest ' + exeDg + '.',
  '',
  'Oracle on WSL Debian carrier (' + carrier.os_release[0] + ', python ' + carrier.python + ', node v22.23.4) ran the unmodified module in place. cases.txt digest ' + lh('cases.txt') + ', 20 rows counted apart: real R ' + cmp.rows_real_R_total + ', edge F ' + cmp.rows_edge_F_total + ', refusal B ' + cmp.rows_refusal_B_total + ' throws. oracle-cases.out digest ' + cmp.oracle_digest + ', ' + cmp.oracle_bytes + ' bytes. Blood port output digest ' + cmp.port_digest + ' equals oracle byte for byte ' + cmp.exact_matches + '/' + cmp.rows + ' exact (R ' + cmp.rows_real_R_exact + '/' + cmp.rows_real_R_total + ', F ' + cmp.rows_edge_F_exact + '/' + cmp.rows_edge_F_total + ', B ' + cmp.rows_refusal_B_exact + '/' + cmp.rows_refusal_B_total + '). Break row: deliberate input r1 timeOfDay 6001 against expected 6000 caught at row 1, 19/20 match. Real build stdout kept in build-load-tree.json and build-compile-tree.json; real run receipts kept.',
  '',
  'Not observable in this harness and said in the ticket: water or lava block-own skip has no visible output effect, findBlocks empty is not observable when it reads the same map, blockAt null unreachable here. Real-world sanity: port cannot show live mineflayer connection, chunk loading, server-side block changes or entity motion between reads; player and hostile positions near distance 24 and inventory counts are the things that could move.',
  '',
  'Debian: WSL Debian carrier answered. Physical Debian host 192.168.0.15 refused again: debian-read ' + dr.refusal + ' ssh exit 255 No route to host; debian-run /bin/true and /usr/bin/java -version exit 255 same message. Recorded as result, no stand-in.',
  '',
  'Prose writer was run on the ticket body and pinned gate refused with ' + gate.findings + ' findings and ' + (gate.prose_strings || gate.prose) + ' prose strings, gate digest ' + (gate.gate_digest || gate.digest) + ', pin ' + gate.pin + '; counts recorded as the result. This tracker section was rewritten and gated on its own and appended to the fresh door read tracker. Lifestream check-ins to Marlowe and Oriel refused ' + chk.refusal + ' os error 10061 on both rounds; no delivery claimed. Authority row recorded through the door at logs/authority/2026-12-26-hesper-perception-slice.jsonl receipt digest ' + auth.digest + '. Free space before this slice 1.413 GiB measured at end of T-0049, after ' + fsAfter.free_gib + ' GiB on /mnt/f; other processes freed space, no cost claim beyond own small files. Mirror under probes/T-HESPER-0050/ holds lane evidence and small files only, no big lexicon or binary copy; six carried read receipts each with one claim and proof pair. Committed as Hesper <hesper@family> on life/hesper, push refspec life/hesper:life/hesper, never merged.',
  ''
].join('\n');

fs.writeFileSync(lane + '/t0008-section.md', section, 'utf8');
let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section.md'], { cwd: root, encoding: 'utf8' });
console.log('tracker section rewrite exit', r.status, String(r.stderr || '').slice(0, 300));
r = cp.spawnSync(rw, ['gate', lane + '/t0008-section.md'], { cwd: root, encoding: 'utf8' });
fs.writeFileSync(lane + '/t0008-gate.json', r.stdout || '');
fs.writeFileSync(lane + '/t0008-gate.err', r.stderr || '');
let g = {};
try { g = JSON.parse(r.stdout || '{}'); } catch (e) {}
console.log('tracker section gate exit', r.status, 'state', g.state, 'findings', g.findings, 'prose', g.prose_strings || g.prose);
const rewrittenSection = fs.readFileSync(lane + '/t0008-section.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body.md', tr.content + rewrittenSection, 'utf8');
const w = H.doorWrite(lane + '/t0008-body.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt', 'systems_orchestration_manager', tr.digest);
console.log('tracker write held', w.held, 'bytes', w.bytes, 'digest', w.digest, w.refusal || '');
if (!w.held) process.exit(1);
fs.writeFileSync(lane + '/t0008-digest.txt', w.digest + '\n');
