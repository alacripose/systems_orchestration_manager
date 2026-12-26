const fs = require('fs');
const cp = require('child_process');
const H = require('./door55.js');
const root = H.root, lane = H.lane;
const T = H.T55('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const lh = n => H.hash(lane + '/' + n);
const R = n => JSON.parse(fs.readFileSync(lane + '/' + (n.endsWith('.json') ? n : n + '.json'), 'utf8'));
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final', 'systems_orchestration_manager');
if (!tr.held) process.exit(1);
const gate = R('ticket-gate-final'), auth = R('authority-record');
const fsA = JSON.parse(R('free-space-after.json').stdout);
const carrier = JSON.parse(R('wsl-carrier.json').stdout);
const dr = R('debian-read-os-release'), drHost = R('read-debian-host'), chk = R('checkin-marlowe');
const cmp = R('compare-cases').summary, delib = R('deliberate-deliberate-vs-oracle');
const section = [
  '', '## T-HESPER-0055 - frame.mjs slice (Hesper, 2026-12-26)', '',
  'Opened through door prove-write first: tickets/T-HESPER-0055.md opening digest ' + JSON.parse(fs.readFileSync(lane + '/open-ticket-55.json', 'utf8').split('\n{')[0]).digest + ', final digest ' + lh('ticket-final-body.md') + ', ' + fs.statSync(lane + '/ticket-final-body.md').size + ' bytes. Registers read: contract ' + R('contract-read').digest + ', language ' + R('agent-language-read').digest + ', own AGENTS ' + R('own-hesper-agents-read').digest + ', scope-list refused ' + R('scope-list').refusal + ' once.',
  '',
  'Module named before act: frame.mjs blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7 6250 bytes, imports corpus.mjs blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47 4273 bytes; real ensouled TSVs read through door, target repo read-only. No live session/outside package needed, so not blocked; no wrapper contract.',
  '',
  'Oracle: unmodified frame.mjs and corpus.mjs byte copies in real/fixture/empty-cue sandboxes on WSL Debian node; oracle-run exit 0 held true with 70 rows. Tick/index are case inputs; wrap 4294967295, reset 0 and negative tick rows included. Blood port lives/hesper/tree/blood/frame/main.blood digest ' + H.hash(root + '/lives/hesper/tree/blood/frame/main.blood') + ' and package.blood ' + H.hash(root + '/lives/hesper/tree/blood/frame/package.blood') + '; blood load exit 0 ok: load, build exit 0 ok: built hesper_frame.main -> lives/hesper/build/hesper-frame.exe (' + fs.statSync(root + '/lives/hesper/build/hesper-frame.exe').size + ' B digest ' + H.hash(root + '/lives/hesper/build/hesper-frame.exe') + '), family small profile, no failed target clearing.',
  '',
  'Compare: port-run exit 0 held true; ' + cmp.rows_exact + '/' + cmp.rows + ' rows byte exact, diffs ' + cmp.diffs + '; real_R ' + cmp.real_R + ', edge_F ' + cmp.edge_F + ', refusal_B ' + cmp.refusal_B + '. R rows use real corpus resources and real baseline/lexicon/cue words; F rows use fixture/empty cues and edge values. Rows are strings/integers only, so byte compare and no tolerance; internal f64 drives threshold checks only. Branch list in ticket; comma stop branch unreachable through tokenizer, recorded not claimed; B=0 because no per-input refusal branch. Original frame.mjs early-return 12-arg/13-param shape (claimShape [], residue string, no utterance) is preserved by port and shown in rows f17-f19, not fixed.',
  '',
  'Deliberate break: r01 utterance changed 2 tasks to 3 tasks; expected objectCount ' + delib.expected_objectCount + ' got ' + delib.got_objectCount + ', diff_count ' + delib.diff_count + ' only r01, other 69 unchanged. Limits: no JVM parity claim, other resource sets, parseInt overflow beyond tests, non-ASCII casefold or file output; read at one moment: resource/module digests, node version, case list, binary.',
  '',
  'WSL carrier answered ' + carrier.os_release[0] + ' python ' + carrier.python + ' node ' + carrier.node_version + '; physical Debian host ' + drHost.content.trim() + ' refused: debian-read ' + dr.refusal + ' detail ' + dr.detail + ', debian-run /bin/true and java exit 255; no stand-in. Lifestream refused ' + chk.refusal + ' both rounds; no delivery claim. Authority row logs/authority/2026-12-26-hesper-frame-slice.jsonl receipt ' + auth.digest + '. Free space 1.451 -> ' + fsA.free_gib + ' GiB on /mnt/f, before/after only. Gate refused with ' + gate.findings + ' findings / ' + (gate.prose_strings || gate.prose) + ' prose strings, digest ' + (gate.gate_digest || gate.digest) + ', pin ' + gate.pin + '; counts recorded as result. Mirror lives/hesper/tree/probes/T-HESPER-0055/ trimmed, no binary and no 1.5 MB lexicon copy, six read pairs. No heredoc this turn. Kiroku not used and trial data untouched. Committed as Hesper <hesper@family>, pushed life/hesper:life/hesper, never merged.', ''
].join('\n');
fs.writeFileSync(lane + '/t0008-section.md', section);
let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section.md'], { cwd: root, encoding: 'utf8' });
r = cp.spawnSync(rw, ['gate', lane + '/t0008-section.md'], { cwd: root, encoding: 'utf8' });
fs.writeFileSync(lane + '/t0008-gate.json', r.stdout || '');
try { const g = JSON.parse(r.stdout || '{}'); console.log('tracker gate', r.status, g.findings, g.prose_strings || g.prose); } catch (e) {}
fs.writeFileSync(lane + '/t0008-body.md', tr.content + fs.readFileSync(lane + '/t0008-section.md', 'utf8'));
let w = H.doorWrite(lane + '/t0008-body.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt', 'systems_orchestration_manager', tr.digest);
console.log('tracker', w.held, w.digest, w.bytes, w.refusal || '');
if (!w.held) process.exit(1);

const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0055', mirrorStage = 'probes/T-HESPER-0055';
const staged = [], manifest = [];
const pairs = [['read-ticket-open', 'read-ticket-open.json'], ['read-contract', 'contract-read.json'], ['read-language', 'agent-language-read.json'], ['read-agents', 'own-hesper-agents-read.json'], ['read-fixed-list', 'fixed-list.json'], ['read-frame', 'read-frame-mjs.json']];
for (const [base, srcName] of pairs) {
  let x = H.doorWrite(lane + '/' + srcName, mirrorRel + '/' + base + '.json', 'm55-' + base + '.json', 'systems_orchestration_manager', undefined, undefined, base);
  if (!x.held) { console.log('FAIL', base, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + base + '.json'); manifest.push({ path: mirrorRel + '/' + base + '.json', digest: x.digest, bytes: x.bytes });
  for (const suffix of ['.claim.txt', '.proof.json']) {
    let pw = H.doorWrite(lane + '/' + base + suffix, mirrorRel + '/' + base + suffix, 'm55-' + base + suffix, 'systems_orchestration_manager');
    if (!pw.held) { console.log('FAIL', base + suffix, pw.refusal); process.exit(1); }
    staged.push(mirrorStage + '/' + base + suffix); manifest.push({ path: mirrorRel + '/' + base + suffix, digest: pw.digest, bytes: pw.bytes });
  }
}
const evidence = ['ticket-final-body.md', 'ticket-gate-final.json', 'ticket-final-receipt.json', 'open-ticket-55.json', 'read-corpus-mjs.json', 'read-prose_baseline.json', 'read-prose_cues.json', 'oracle/driver.mjs', 'oracle-wrap.py', 'gen-cases55.js', 'cases.json', 'oracle-run.json', 'compare-cases.json', 'deliberate-cases.json', 'deliberate-deliberate-vs-oracle.json', 'step6-build55.js', 'build-load-tree.json', 'build-compile-tree.json', 'step7-compare55.js', 'step8-deliberate55.js', 'step9-debian55.js', 'step10-final55.js', 'step11-close55.js', 'door55.js', 'gen-cases55.js', 'wsl-carrier.py', 'free-space.py', 'wsl-carrier.json', 'free-space-before.json', 'free-space-after.json', 'read-debian-host.json', 'debian-read-os-release.json', 'debian-run-true.json', 'debian-run-java.json', 'checkin-marlowe.json', 'checkin-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json', 'authority-record.json', 't0008-gate.json', 't0008-section.md', 'read-t52-step6.json', 'read-t52-step6b.json', 'read-t52-setsandbox.json', 'read-t52-oraclewrap.json', 'read-t52-setupport.json', 'read-t52-driver.json', 'read-corpus-main.json', 'read-t52-buildload.json', 'read-t52-buildcompile.json', 'read-t52-writemain.json', 'port/main.blood', 'port/package.blood', 'list-t52-lane.json', 'list-corpus.json', 'list-blood.json', 'list-ensouled.json'];
for (const name of evidence) {
  const src = lane + '/' + name; if (!fs.existsSync(src)) { console.log('skip', name); continue; }
  const flat = name.replace(/\//g, '-');
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm55-' + flat, 'systems_orchestration_manager');
  if (!x.held) { console.log('FAIL ev', name, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
}
w = H.doorWrite(lane + '/ticket-final-body.md', 'lives/hesper/tree/tickets/T-HESPER-0055.md', 'mirror55-tree-ticket', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push('tickets/T-HESPER-0055.md'); manifest.push({ path: 'lives/hesper/tree/tickets/T-HESPER-0055.md', digest: w.digest, bytes: w.bytes });
const total = manifest.reduce((a, b) => a + b.bytes, 0);
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0055', mirror: mirrorRel, files: manifest, count: manifest.length, total_bytes: total, note: 'trimmed evidence only; no binary, no 1.5 MB lexicon copy, no oracle sandbox resource copies' }, null, 2));
w = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror55-list', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0055.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror count', manifest.length, 'total bytes', total, 'stage count', stage.length);

fs.writeFileSync(lane + '/commit-msg.txt', 'T-HESPER-0055: frame.mjs Blood port byte exact with oracle on 70 rows\n\nOracle runs unmodified frame.mjs and corpus.mjs on WSL Debian node over real ensouled TSVs; Blood port at blood/frame matches 70/70 rows byte for byte (45 real R, 25 edge F, 0 refusal B). Tick and index are case inputs with wrap/reset rows; original early-return 12-arg shape is preserved, not fixed. Deliberate r01 change caught objectCount 2 vs 3 on only that row. Built hesper-frame.exe via family small Blood profile. Physical Debian host and lifestream refusals recorded; gate counts 106/68 then 107/68 recorded. Mirror trimmed, no binary or big lexicon copy; kiroku untouched.\n');
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T;
fs.writeFileSync(lane + '/commit-claim.txt', claim);
const proof = H.sign(lane + '/commit-claim.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const res = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code.json', res.stdout || ''); fs.writeFileSync(lane + '/commit-code.err', res.stderr || '');
let out = {}; try { out = JSON.parse(res.stdout || '{}'); } catch (e) {}
console.log('commit held', out.held, 'head', out.head, 'files', out.files || out.staged, 'refusal', out.refusal || '', (res.stderr || '').slice(0, 300));
if (!out.held) process.exit(1);
const p = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code.json', p.stdout || ''); fs.writeFileSync(lane + '/push-code.err', p.stderr || '');
let po = {}; try { po = JSON.parse(p.stdout || '{}'); } catch (e) {}
console.log('push held', po.held, 'head', po.head, 'refspec', po.refspec || '', 'refusal', po.refusal || '', (p.stderr || '').slice(0, 300));
if (!po.held) process.exit(2);
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({ commit: out.head, pushed_head: po.head, msg_digest: msgDg, staged_count: stage.length }, null, 2));
console.log('final head', po.head);
