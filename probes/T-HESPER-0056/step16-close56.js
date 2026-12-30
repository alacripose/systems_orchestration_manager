const fs = require('fs');
const cp = require('child_process');
const H = require('./door56.js');
const root = H.root, lane = H.lane;
const T = H.T56('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const R = n => JSON.parse(fs.readFileSync(lane + '/' + (n.endsWith('.json') ? n : n + '.json'), 'utf8'));
const planDg = H.hash(lane + '/plan.md');
const planBytes = fs.statSync(lane + '/plan.md').size;
const rb = R('rollback-proof');
const gate = R('ticket-gate-final');
const auth = R('authority-record');
const free = JSON.parse(R('free-space-now').stdout);
const ml = R('module-load-b01-run');
const c55 = JSON.parse(fs.readFileSync(lane + '/read-t56-cases55.json', 'utf8'));
// sparse-add mirror path through door script
H.runScript(lane + '/git-sparse56.py', 'sparse-add56', 'systems_orchestration_manager', ['probes/T-HESPER-0056']);
const sp = R('sparse-add56');
console.log('sparse', sp.exit, (sp.stdout || '').slice(0, 200));
if (sp.exit !== 0) process.exit(1);
// fresh tracker read
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final', 'systems_orchestration_manager');
if (!tr.held) process.exit(1);
const section = [
  '', '## T-HESPER-0056 - kiroku wiring decision and plan (written only, Hesper, 2026-12-26)', '',
  'Opened through door prove-write first: tickets/T-HESPER-0056.md opening digest blake3:051c76a9fe519edb2f7fbf5acb167b6561e8fe50fca02876dc701d28546f17 4876 bytes; final digest ' + planDg + ' ' + planBytes + ' bytes. Registers read: contract ' + R('contract-read').digest + ', language ' + R('agent-language-read').digest + ', own AGENTS ' + R('own-hesper-agents-read').digest + '; scope-list refused read-failed once.',
  '',
  'Release facts re-read: GitHub releases/latest still v1.4.12 published 2026-12-25T03:38:02Z; README/BOOTSTRAP/SECURITY/setup.rs read. T53/T54 read back through door: 16-file data 532,691 bytes; stop 943 ms one poll; no process/port/listeners; locks/WAL remain; two concurrent HTTP clients, two records 340 ms; private memo hidden from Marlowe, group visible both ways, integrity ok; watcher/sleep/backup/off, updates off; binary/archive removed, trial data untouched.',
  '',
  'Harness configs read through door under ala-gemini suffix: C:/Users/ala/.gemini/config/mcp_config.json exists 0 bytes, read content-absent, empty digest af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262; config.json 123 bytes digest da1b8135... only userSettings; antigravity-cli absent; 14 other candidate home configs refused scope-out, 2 wrong-suffix refusals, not claimed present/absent. Exact kiroku setup.rs target key mcpServers.kiroku with command/args [mcp]/env KIROKU_DATA_DIR/KIROKU_AGENT_ID/KIROKU_BRIEF_BUDGET 8192; auto-allow avoided with --no-auto-allow; target is user-global, one worktree change lands on all. Freebuff is not in install-mcp supported list.',
  '',
  'Empty-file trap: 0-byte mcp_config.json makes install-mcp --apply fail JSON parse; live change must write JSON directly or seed {} after backup, rollback restores exact 0 bytes. Rollback drill on lane copies only, live config untouched: pre 0 B digest af1349..., on 314 B digest 2c5458f7... key present, restored 0 B digest af1349... key absent equals pre true, config.json digest da1b... unchanged, rollback_proved true; receipt rollback-proof.json ' + H.hash(lane + '/rollback-proof.json') + '.',
  '',
  'Extra module-load refusal row b01 in cases-extra56.json tested on WSL Debian node: unmodified frame.mjs 6250 B digest 1bd307cb... and corpus.mjs 4273 B digest b4e87a1c... in missing-corpus sandbox with ensouled absent; run exit 0 held true, row ' + ml.stdout.trim() + '; B=1 extra set; T55 R=45 F=25 B=0 kept separate. Defect row D-56-01 recorded for preserved frame.mjs early-return 12-arg/13-param bug against ala_civ_bots_prototype, keep as is in every port, separate ticket later, not fixed; evidence row E-D-56-01 cites T55 ticket fde3c07e... and row f17. Evidence row E-B-56-01 cites run receipt ' + H.hash(lane + '/module-load-b01-run.json') + '.',
  '',
  'Plan holds replacement/not list, four failures (daemon absent, two agents at once, disk full, daemon stops mid-way) with check and harness-alive answer, cost line, order of work, defect row and module-load refusal row. Cost: data 532,691 B, light binary 18,515,968 B, archive 7,042,710 B; memory not measured (balanced ONNX docs 275-420 MB RSS, FTS-only unknown); free space ' + free.free_gib + ' GiB (' + free.free_bytes + ' B) on /mnt/f read at ' + free.time_utc + '.',
  '',
  'Carrier WSL Debian 13 trixie python 3.13.5 node v22.23.4 kernel 6.18.33.2-microsoft-standard-WSL2; physical Debian 192.168.0.15 refused debian-transport-failed No route to host; debian-run /bin/true and java exit 255 held true; Marlowe/Oriel refused lifestream-not-answering both rounds, 4 refusals. Authority row logs/authority/2026-12-26-hesper-kiroku-wiring-plan.jsonl receipt ' + auth.digest + '. Gate refused ' + gate.findings + ' findings / ' + (gate.prose_strings || gate.prose) + ' prose strings, digest ' + (gate.gate_digest || gate.digest) + ', pin ' + gate.pin + '; counts recorded. No live configuration change; kiroku trial data untouched. Mirror lean, no binary/archive/database/token/setup src; commit as Hesper <hesper@family>, push life/hesper:life/hesper, never merge.', ''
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

const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0056', mirrorStage = 'probes/T-HESPER-0056';
const staged = [], manifest = [];
const pairs = [['read-ticket-open', 'read-ticket-open.json'], ['read-contract', 'contract-read.json'], ['read-language', 'agent-language-read.json'], ['read-own-hesper-agents', 'own-hesper-agents-read.json'], ['read-own-agents', 'own-agents-read.json'], ['read-t53-ticket', 'read-t53-ticket.json'], ['read-t54-ticket', 'read-t54-ticket.json']];
for (const [base, srcName] of pairs) {
  let x = H.doorWrite(lane + '/' + srcName, mirrorRel + '/' + base + '.json', 'm56-' + base + '.json', 'systems_orchestration_manager', undefined, undefined, base);
  if (!x.held) { console.log('FAIL', base, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + base + '.json'); manifest.push({ path: mirrorRel + '/' + base + '.json', digest: x.digest, bytes: x.bytes });
  for (const suffix of ['.claim.txt', '.proof.json']) {
    let pw = H.doorWrite(lane + '/' + base + suffix, mirrorRel + '/' + base + suffix, 'm56-' + base + suffix, 'systems_orchestration_manager');
    if (!pw.held) { console.log('FAIL', base + suffix, pw.refusal); process.exit(1); }
    staged.push(mirrorStage + '/' + base + suffix); manifest.push({ path: mirrorRel + '/' + base + suffix, digest: pw.digest, bytes: pw.bytes });
  }
}
const evidence = ['plan.md', 'ticket-gate-final.json', 'ticket-final-receipt.json', 'open-ticket-56.json', 'rollback-proof.json', 'backup/mcp_config.pre', 'backup/config.pre', 'drill/mcp_config.work.json', 'rollback-drill56.cjs', 'cases-extra56.json', 'module-load-driver56.mjs', 'module-load-b01-run.json', 'oracle-wrap56.py', 'read-agy-ide-config.json', 'read-agy-mcp-config.json', 'list-alagemini.json', 'list-alagemini-config.json', 'read-agy-outside.json', 'read-t54-stop.json', 'read-t54-after.json', 'read-t54-config.json', 'read-t54-removed.json', 'read-t53-clean.json', 'read-t54-clients.json', 'read-debian-host.json', 'debian-read-os-release.json', 'debian-run-true.json', 'debian-run-java.json', 'checkin-marlowe.json', 'checkin-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json', 'wsl-carrier.json', 'free-space-now.json', 'hash-empty.json', 'authority-record.json', 'door56.js', 'step1-open56.js', 'step2-reads56.js', 'step3-lists56.js', 'step4-ala-gemini56.js', 'step5-gemini-more56.js', 'step6-proof56.js', 'step7-more56.js', 'step8-read55more56.js', 'step9-extra56.js', 'step10-more56.js', 'step11-checks56.js', 'step12-final56.js', 'step13-authority56.js', 'step14-finalize56.js', 'step15-final56.js', 'step16-close56.js', 'free-space56.py', 'wsl-carrier56.py', 'git-sparse56.py', 'fetch-setup56.js', 'setup-hits.txt', 't0008-gate.json', 't0008-section.md', 'read-t56-git-sparse.json', 'read-t56-step9-55.json'];
for (const name of evidence) {
  const src = lane + '/' + name; if (!fs.existsSync(src)) { console.log('skip', name); continue; }
  const flat = name.replace(/\//g, '-');
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm56-' + flat, 'systems_orchestration_manager');
  if (!x.held) { console.log('FAIL ev', name, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
}
w = H.doorWrite(lane + '/plan.md', 'lives/hesper/tree/tickets/T-HESPER-0056.md', 'mirror56-tree-ticket', 'systems_orchestration_manager');
if (!w.held) { console.log('FAIL tree ticket', w.refusal); process.exit(1); }
staged.push('tickets/T-HESPER-0056.md'); manifest.push({ path: 'lives/hesper/tree/tickets/T-HESPER-0056.md', digest: w.digest, bytes: w.bytes });
const total = manifest.reduce((a, b) => a + b.bytes, 0);
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0056', mirror: mirrorRel, files: manifest, count: manifest.length, total_bytes: total, note: 'lean evidence; no binary, archive, database, token or setup-src copy; live config never changed' }, null, 2));
w = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror56-list', 'systems_orchestration_manager');
if (!w.held) { console.log('FAIL mirror list', w.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0056.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror count', manifest.length, 'total bytes', total, 'stage count', stage.length);
fs.writeFileSync(lane + '/commit-msg.txt', 'T-HESPER-0056: written kiroku wiring decision and plan, no live config change\n\nAdded gated wiring decision and plan after T55 acceptance. Exact accessible harness config read through door: C:/Users/ala/.gemini/config/mcp_config.json 0 bytes empty, key mcpServers.kiroku would carry kiroku; config.json 123 bytes unchanged; Freebuff not in kiroku install-mcp list. Rollback drill on lane copies proves exact 0-byte restore and shows empty-file JSON parse trap. Extra module-load missing-file refusal row b01 tested on WSL Debian node; preserved frame.mjs early-return bug recorded as defect D-56-01, not fixed. T53/T54 facts read back; release still v1.4.12. Cost disk 532,691 B trial data, memory RSS not measured, free 1.476 GiB at 11:37Z. Debian and lifestream refusals recorded; gate 296/127 then 298/127. No live configuration change and kiroku trial data untouched.\n');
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
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({ commit: out.head, pushed_head: po.head, msg_digest: msgDg, staged_count: stage.length, ticket_digest: planDg, ticket_bytes: planBytes }, null, 2));
console.log('final head', po.head);
