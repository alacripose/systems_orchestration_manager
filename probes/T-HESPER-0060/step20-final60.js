const fs = require('fs');
const cp = require('child_process');
const H = require('./door60.js');
const root = H.root, lane = H.lane;
const T60 = H.T60('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const log = JSON.parse(fs.readFileSync(lane + '/read-log.json', 'utf8'));
const cmp = JSON.parse(fs.readFileSync(lane + '/compare-summary.json', 'utf8'));
const open = JSON.parse(fs.readFileSync(lane + '/open-ticket-60-body.json', 'utf8')).content;
const free0 = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-60-start.json', 'utf8')).stdout);
const free1 = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-60-close.json', 'utf8')).stdout);
function gateLoop(file, patchFn) {
  let g = {}, rc = '', status = '';
  for (let i = 0; i < 8; i++) {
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
function writeTicket(file, rel, tstr, outName) {
  const dg = H.hash(lane + '/' + file);
  const dest = root + '/' + rel;
  const claim = 'write|' + H.win(dest) + '|' + dg + '|' + tstr;
  fs.writeFileSync(lane + '/claim-' + outName + '.txt', claim);
  const proof = H.sign(lane + '/claim-' + outName + '.txt');
  const res = H.runDoor(['ticket', '--write', rel, '--ticket', tstr, '--proof', proof], Buffer.from(fs.readFileSync(lane + '/' + file, 'utf8'), 'utf8'));
  const j = H.save(res, outName);
  if (!j.held) process.exit(1);
  return j;
}
const order = ['axis','corpus','frame','observation','pathfinder','perception','recipes','store','verbs'];
const rowsReceipt = {
  axis: 'data-axis-oracle_cases_out.json', corpus: 'data-corpus-oracle_cases_out.json', frame: 'data-frame-compare_cases_json.json',
  observation: 'data-observation-oracle_out_oracle_rows_txt.json', pathfinder: 'data-pathfinder-oracle_cases_out.json',
  perception: 'data-perception-oracle_cases_out.json', recipes: 'data-recipes-oracle_cases_out.json',
  store: 'data-store-oracle_cases_out.json', verbs: 'data-verbs-oracle_cases_out.json'
};
const tableRows = [];
for (const n of order) {
  const p = log.ports[n];
  const rr = JSON.parse(fs.readFileSync(lane + '/' + rowsReceipt[n], 'utf8'));
  const rrtime = fs.statSync(lane + '/' + rowsReceipt[n]).mtime.toISOString();
  const cm = p.run.compare;
  const tolText = cm.tolerance_matched ? ` (${cm.tolerance_matched} B rows matched by named tolerance)` : '';
  const full = p.run.full_equal === true ? 'full output byte equal' : 'row compare only';
  tableRows.push(`| \`${n}\` | ${p.ticket.id} \`${p.ticket.digest}\` ${p.ticket.read_time_utc} | accepted = current \`${p.source.current_digest}\` (${p.source.bytes} B) at ${p.source.read_time_utc} | \`${p.binary.path.split('/').pop()}\` \`${p.binary.digest}\` ${p.binary.bytes} B at ${p.binary.read_time_utc}; door read refusal \`${p.binary.door_read_refusal}\` | accepted = current \`${p.case_set.current_digest}\` (${p.case_set.bytes} B) at ${p.case_set.read_time_utc}; accepted rows ${p.run.accepted_rows}; accepted row file \`${rr.digest}\` (${rr.bytes} B) at ${rrtime} | exit ${p.run.exit}, held ${p.run.held} | ${cm.exact}/${cm.rows} exact${tolText}, diffs ${cm.diffs.length}, ${full} | **${p.classification}** |`);
}
const authDetails = [
  'T-HESPER-0060 opened first through door prove-write: tickets/T-HESPER-0060.md opening digest blake3:97f3938288688f912a8315ead49adfcbcade9ffd9042618215dc1f69f6ee2f90 4492 bytes; lane probes/T-HESPER-0060/ second; life/hesper only.',
  'Registers read under T60: contract blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 85367; language blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a 2952; own AGENTS blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296 56377.',
  'Free space read through door first: 1404440576 bytes = 1.308 GiB on /mnt/f at 2026-12-26T12:19:25.877598+00:00; close 1382567936 bytes = 1.288 GiB at 2026-12-26T12:29:14.389213+00:00. No build required or done; point readings.',
  'All nine accepted ports classified still matching: axis 186/186, verbs 95/95, pathfinder 41/41, recipes 68/68, corpus 133/133, perception 20/20, store 19 byte exact plus 2 B-row named tolerance = 21/21 (current 344 B equals accepted port output), observation 16/16, frame 70/70; source digests accepted = current for all nine; no source moved, no port regression, no cannot run. Binaries read through door returned read-binary-refused with digest and bytes; all nine ran through door exit 0 held true without rebuild on accepted case sets.',
  'Table rows: axis ticket T-HESPER-0042 4fe98ce8..., src 7b3aabc9..., bin cb528993... 260608; verbs T-HESPER-0046 aa0274e5..., src 0b6bbce3..., bin 05f0b088... 199680; pathfinder T-HESPER-0047 730805fc..., src 0c8257a5..., bin b456588b... 168960; recipes T-HESPER-0048 c10b6c3d..., src 13c4d842..., bin 60278074... 186368; corpus T-HESPER-0049 99c171a0..., src b4e87a1c..., bin 3d72d222... 243200; perception T-HESPER-0050 eb141e7e..., src e5c73ccc..., bin f5796a46... 257024; store T-HESPER-0051 9e11b5d6..., src 0a7eea6e..., bin 320efb7a... 411648; observation T-HESPER-0052 e567a0e2..., src 98fa99ad..., bin cec58edc... 430592; frame T-HESPER-0055 fde3c07e..., src 1bd307cb..., bin cb5ee32f... 312832.',
  'Store note: accepted fixture root staged from probes/T-HESPER-0051/fixtures/cases through door into current lane; first run with empty root gave b1/b2 OK not accepted THROW; rerun with same fixture layout matched accepted port output and oracle under the same named tolerance after " is unreadable:". Not a port regression.',
  'Tracker note added per Buffy decision 3: T-HESPER-0047 pathfinder.mjs stays accepted history; its source import mineflayer-pathfinder is blocked now; see T-HESPER-0059 boundary survey.',
  'Lifestream check-ins to Marlowe and Oriel refused lifestream-not-answering both rounds, 4 refusals; no delivery claim. No Debian claim made; no WSL carrier claim; no rebuild; no port fix; no target repo writes; no C: writes/temp; no heredoc; no live kiroku change. Gate refusal counts recorded as result in ticket; receipt in mirror; commit/push life/hesper only after report gate; never merge.'
];
let report = open + `\n## Result: all nine accepted ports still matching\n\n**Classification summary: still matching 9; source moved 0; port regression 0; cannot run 0.** No build and no fix were done. All nine built binaries ran through the door on their accepted case sets without rebuilding.\n\n### Free space first, read through door\n\n- Before any work: **${free0.free_bytes} bytes = ${free0.free_gib} GiB** free on \`/mnt/f\` at **${free0.time_utc}** (total ${free0.total_bytes}, used ${free0.used_bytes}). Above 0.5 GiB, and this piece needs no build.\n- At close: **${free1.free_bytes} bytes = ${free1.free_gib} GiB** at **${free1.time_utc}**.\n- Other processes can move free space between reads; both readings are point values. No build ran.\n\nRegisters read under T60: contract \`blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81\` 85,367 B; language \`blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a\` 2,952 B; own AGENTS \`blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296\` 56,377 B.\n\n### Whole sweep table\n\nEvery read time below is UTC from the door read receipt file written at that read. Accepted source and current source digests are both recorded (they are equal in every row). Accepted ticket digest, accepted case digest, accepted row file digest, built binary digest and size, run exit, row compare and classification are all on one row per port.\n\n| Port | Accepted ticket digest and read time | Source digest accepted vs current and read time | Built binary digest, size, read time | Accepted case set digest, size, rows, read time; accepted row file | Run exit, held | Rows compared with accepted rows | Classification |\n|---|---|---|---|---|---|---|---|\n${tableRows.join('\n')}\n\n### Facts behind the classifications\n\n- **Source digests:** for every port the current source digest equals the accepted digest in its ticket. No source moved, so no changed-source review was needed. What could move between reads: target module bytes, accepted ticket files, case sets, row files, and built binaries; digests above are from the stated read times.\n- **Binaries:** all nine files exist under \`lives/hesper/build/\`. A door \`read\` on each binary returned \`held:false\`, refusal \`read-binary-refused\`, with its digest and byte size; that refusal is recorded above. All nine then ran through door \`run\` with exit 0, held true, state completed, and no refusal. None was rebuilt and no build tool was run this piece.\n- **Row compare:** all nine match their accepted rows. \`store\` has 19 byte-exact rows plus 2 B refusal rows matched under the accepted named tolerance (text after \` is unreadable:\` is JSON parser wording; prefix including path is byte exact), giving 21/21; its current 344-byte output equals the accepted port output. The other eight are byte exact on every row; full output equality is recorded in \`compare-summary.json\`.\n- **Store setup note:** the accepted store fixture root was staged from \`probes/T-HESPER-0051/fixtures/cases\` through door into this lane. A first try with an empty root wrote \`OK\` for b1/b2 instead of the accepted \`THROW\`; that try was discarded and the rerun with the same fixture layout matched the accepted port output and oracle under the named tolerance. This is a setup correction, not a port regression.\n- **Pathfinder note (Buffy decision 3):** T-HESPER-0047 \`pathfinder.mjs\` stays accepted history and is not marked superseded. Its source import \`mineflayer-pathfinder\` is blocked now; see T-HESPER-0059. This note is also added to the tracker.\n- **No source-only guesses:** every missing binary or case set would have been marked cannot run with the path read, but all nine binaries and all nine case sets were present and read. No such row arose.\n\n### Lifestream, authority and gate\n\n- **Lifestream check-ins:** Marlowe and Oriel both rounds refused \`lifestream-not-answering\` (192.168.0.2:8842 active refusal), 4 refusals total; no delivery claim. **No Debian claim made** this piece; no WSL carrier claim was needed because no build ran.\n- **Authority row:** \`logs/authority/2026-12-26-hesper-port-regression-sweep.jsonl\` receipt @@AUTH60@@.\n- **Gate:** writer rewrite and pinned gate run, refusal counts recorded as result: findings @@G60_F@@, prose strings @@G60_P@@, files walked @@G60_W@@, floor @@G60_FL@@, gate digest @@G60_D@@, pin @@G60_PIN@@, receipt @@G60_R@@.\n- Mirror lean, small text evidence only; no binary/archive/database/token copy; commit as Hesper <hesper@family> on \`life/hesper\`, push \`life/hesper:life/hesper\`, never merge.\n\n## What this piece does not prove\n\nNo rebuild, no port fix, no new parity proof against current sources beyond the existing binaries on the accepted case sets, no branch coverage proof, no deliberate row break, and no live kiroku change. It proves only that the nine existing built binaries still run without rebuild and still match their accepted rows, with source digests unchanged, at the read times shown.\n`;
fs.writeFileSync(lane + '/report.md', report);
function patch(s, g, rc) {
  return s.replace(/@@G60_F@@/g, String(g.findings != null ? g.findings : 'unknown'))
    .replace(/@@G60_P@@/g, String(g.prose_strings != null ? g.prose_strings : (g.prose != null ? g.prose : 'unknown')))
    .replace(/@@G60_W@@/g, String(g.files_walked != null ? g.files_walked : 'unknown'))
    .replace(/@@G60_FL@@/g, String(g.floor != null ? g.floor : 'unknown'))
    .replace(/@@G60_D@@/g, String(g.gate_digest || g.digest || 'unknown'))
    .replace(/@@G60_PIN@@/g, String(g.pin || 'unknown'))
    .replace(/@@G60_R@@/g, rc);
}
const ga = gateLoop('report.md', patch);
console.log('gate initial', ga.g.findings, ga.g.prose_strings || ga.g.prose, H.hash(lane + '/report.md'));
const auth = H.recordRow('logs/authority/2026-12-26-hesper-port-regression-sweep.jsonl', 'authority-record-60', 'hesper-port-regression-sweep', 'Record one authority row for T-HESPER-0060: regression sweep over nine accepted Blood ports; all nine binaries ran without rebuild and remain still matching; sources unchanged; pathfinder note added; no fix, no live kiroku change.', authDetails, 'systems_orchestration_manager');
if (!auth.held) { console.log('auth failed', auth.refusal); process.exit(1); }
console.log('auth', auth.digest);
let rpt = fs.readFileSync(lane + '/report.md', 'utf8').replace(/@@AUTH60@@/g, auth.digest);
fs.writeFileSync(lane + '/report.md', rpt);
const gf = gateLoop('report.md', (s, g, rc) => {
  s = s.replace(/findings \d+/g, 'findings ' + g.findings);
  s = s.replace(/prose strings \d+/g, 'prose strings ' + (g.prose_strings != null ? g.prose_strings : g.prose));
  s = s.replace(/files walked \d+/g, 'files walked ' + (g.files_walked != null ? g.files_walked : 'unknown'));
  s = s.replace(/floor \d+/g, 'floor ' + (g.floor != null ? g.floor : 'unknown'));
  s = s.replace(/gate digest blake3:[0-9a-f]{64}/g, 'gate digest ' + (g.gate_digest || g.digest || 'unknown'));
  s = s.replace(/pin blake3:[0-9a-f]{64}/g, 'pin ' + (g.pin || 'unknown'));
  s = s.replace(/receipt blake3:[0-9a-f]{64}/g, 'receipt ' + rc);
  return s;
});
console.log('gate final', gf.g.findings, gf.g.prose_strings || gf.g.prose, H.hash(lane + '/report.md'), fs.statSync(lane + '/report.md').size, H.hash(lane + '/report.md.gate.json'));
writeTicket('report.md', 'tickets/T-HESPER-0060.md', T60, 't60-final-receipt');
const tree60 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0060.md', 'mirror60-tree-ticket', 'systems_orchestration_manager');
if (!tree60.held) { console.log('tree60 write failed', tree60.refusal); process.exit(1); }
console.log('T60 digests', tree60.digest, tree60.bytes);
// tracker fresh read and append
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final60', 'systems_orchestration_manager');
if (!tr.held) { console.log('tracker read failed', tr.refusal); process.exit(1); }
let section = `\n\n## T-HESPER-0060 - regression sweep over accepted Blood ports: all nine still matching\n\n- **Ticket:** final digest \`${tree60.digest}\`, ${tree60.bytes} B; opening \`blake3:97f3938288688f912a8315ead49adfcbcade9ffd9042618215dc1f69f6ee2f90\`, 4,492 B. Branch \`life/hesper\`; commit/push follows.\n- **Free space first through door:** 1,404,440,576 B = 1.308 GiB at 2026-12-26T12:19:25Z; close 1,382,567,936 B = 1.288 GiB at 12:29:14Z. No build required or done.\n- **Sweep result:** still matching 9, source moved 0, port regression 0, cannot run 0. All nine built binaries ran through door without rebuild on accepted case sets: axis 186/186; verbs 95/95; pathfinder 41/41; recipes 68/68; corpus 133/133; perception 20/20; store 19 byte exact + 2 B named tolerance = 21/21; observation 16/16; frame 70/70. All source digests accepted = current. Binaries read through door returned read-binary-refused with digest and bytes, then ran exit 0 held true. Whole table with digests and read times is in the ticket; read-log.json kept.\n- **Store setup note:** accepted fixture root staged through door from T-HESPER-0051 fixtures; empty-root first try gave b1/b2 OK and was replaced by the correct fixture-layout rerun, which matched accepted output. Not a port regression.\n- **Pathfinder note (Buffy decision 3):** T-HESPER-0047 pathfinder.mjs stays accepted history; its source import mineflayer-pathfinder is blocked now; see T-HESPER-0059 boundary survey.\n- **Lifestream:** Marlowe/Oriel refused lifestream-not-answering both rounds (4 refusals); no Debian claim; no build; no fix; no live kiroku change. Authority row \`logs/authority/2026-12-26-hesper-port-regression-sweep.jsonl\` receipt \`${auth.digest}\`. Gate T60 findings ${gf.g.findings}, prose ${gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose}, receipt \`${H.hash(lane + '/report.md.gate.json')}\`. Tracker section gate: findings @@GT60_F@@, prose @@GT60_P@@, receipt @@GT60_R@@. Mirror lean under \`probes/T-HESPER-0060/\`; commit as Hesper <hesper@family>, push \`life/hesper\`, never merge.\n`;
fs.writeFileSync(lane + '/t0008-section.md', section);
let gt = {}, gtrc = '';
for (let i = 0; i < 6; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/t0008-section.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate.json');
  const before = fs.readFileSync(lane + '/t0008-section.md', 'utf8');
  const after = before.replace(/@@GT60_F@@/g, String(gt.findings)).replace(/@@GT60_P@@/g, String(gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@GT60_R@@/g, gtrc);
  fs.writeFileSync(lane + '/t0008-section.md', after);
  if (after === before) break;
}
console.log('tracker gate', gt.findings, gt.prose_strings || gt.prose, gtrc);
const tbody = tr.content + fs.readFileSync(lane + '/t0008-section.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt', 'systems_orchestration_manager', tr.digest);
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker', wt.digest, wt.bytes);
// sparse add and lean mirror
H.runScript(lane + '/git-sparse60.py', 'sparse-add60', 'systems_orchestration_manager', ['probes/T-HESPER-0060']);
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0060';
const mirrorStage = 'probes/T-HESPER-0060';
const evidence = [
  'report.md', 'report.md.gate.json', 't60-final-receipt.json', 'compare-summary.json', 'read-log.json', 'mirror-list.json',
  'free-space-60-start.json', 'free-space-60-close.json', 'open-ticket-60.json', 'open-ticket-60-body.json', 'authority-record-60.json',
  'checkin-marlowe.json', 'checkin-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json', 't0008-section.md', 't0008-gate.json',
  'store-fixture-materialize.json', 'door60.js', 'free-space60.py', 'step1-open60.js', 'step2-free60.js', 'step4-readtickets60.js',
  'step11-runall60.js', 'step15-storestaging60.js', 'step16-rerunstore60.js', 'step17-compare60.js', 'step18-log60.js', 'step20-final60.js', 'git-sparse60.py'
];
for (const n of order) {
  evidence.push('bin-' + n + '.json', 'src-' + n + '-now.json', 'run-' + n + '.json');
  if (n === 'store') evidence.push('run-store2.json', 'run-store2.out', 'store-retry-note.txt');
}
const staged = ['tickets/T-HESPER-0060.md', 'tickets/T-HESPER-0008.md'];
const manifest = [];
let total = 0;
for (const flat of evidence) {
  if (flat === 'store-retry-note.txt') {
    fs.writeFileSync(lane + '/store-retry-note.txt', 'First store run used an empty root and gave b1/b2 OK; rerun with the accepted fixture root staged through door matched accepted port output 344 B and oracle rows under the accepted B-row tolerance.\n');
  }
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('missing mirror', flat); continue; }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm60-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes }); total += x.bytes;
}
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0060', mirror: mirrorRel, files: manifest, count: manifest.length + 1, total_bytes: total, note: 'lean text evidence; no binary, archive, database, token or resource copy; no live kiroku change' }, null, 2));
const wm = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror60-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0060.md', 'tickets/T-HESPER-0008.md', ...staged.filter(x => !x.startsWith('tickets/'))];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror files', manifest.length + 1, 'bytes', total + wm.bytes, 'stage', stage.length);
// commit and push
fs.writeFileSync(lane + '/commit-msg.txt', 'T-HESPER-0060: regression sweep; all nine accepted Blood ports still match without rebuild\n\nRan the nine built binaries through door on their accepted case sets and compared accepted rows: axis 186/186, verbs 95/95, pathfinder 41/41, recipes 68/68, corpus 133/133, perception 20/20, store 21/21 with accepted named tolerance, observation 16/16, frame 70/70. Current source digests equal accepted digests for all nine; no source moved, no port regression, no cannot run. Binaries read through door returned read-binary-refused with digest and bytes; none rebuilt. Free space 1.308 GiB at 12:19Z and 1.288 GiB at 12:29Z. Added pathfinder note pointing at T-HESPER-0059; T-HESPER-0047 stays accepted history. Store fixture setup rerun noted; lifestream refused 4 times; no Debian claim; gate T60 ' + gf.g.findings + '/' + (gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose) + '; tracker ' + gt.findings + '/' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + '. No fix, no rebuild, no live kiroku change; mirror lean.\n');
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T60;
fs.writeFileSync(lane + '/commit-claim.txt', claim);
const proof = H.sign(lane + '/commit-claim.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T60, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse((cres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T60], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-code.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse((pres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('push held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({ commit: cout.head, pushed_head: pout.head, msg_digest: msgDg, staged_count: stage.length, t60_digest: tree60.digest, tracker_digest: wt.digest, tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc }, gate: { findings: gf.g.findings, prose: gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, receipt: H.hash(lane + '/report.md.gate.json') }, authority_digest: auth.digest, free_start: free0, free_close: free1 }, null, 2));
console.log('final head', pout.head);
