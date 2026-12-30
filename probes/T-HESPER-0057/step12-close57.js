const fs = require('fs');
const cp = require('child_process');
const H = require('./door57.js');
const root = H.root, lane = H.lane;
const T57 = H.T57('systems_orchestration_manager'), T58 = H.T58('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const R = n => JSON.parse(fs.readFileSync(lane + '/' + (n.endsWith('.json') ? n : n + '.json'), 'utf8'));
H.runScript(lane + '/git-sparse57.py', 'sparse-add57', 'systems_orchestration_manager', ['probes/T-HESPER-0057']);
const sp = R('sparse-add57');
console.log('sparse', sp.exit, (sp.stdout || '').slice(0, 180));
if (sp.exit !== 0) process.exit(1);
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final', 'systems_orchestration_manager');
if (!tr.held) process.exit(1);
const g57 = R('report.md.gate.json'), g58 = R('t58-final.md.gate.json');
const a57 = R('authority-record-57'), a58 = R('authority-record-58');
const ml = R('module-load-b01-run');
const free = JSON.parse(R('free-space-now').stdout);
const t58dg = H.hash(lane + '/t58-final.md'), t57dg = H.hash(lane + '/report.md');
const section = [
  '', '## T-HESPER-0058 - defect D-56-01 ticket (Hesper, 2026-12-26)', '',
  'Separate defect ticket opened through door prove-write first: tickets/T-HESPER-0058.md opening digest blake3:cbac887bfac551119963191f68837551a0f13cc4de60ce82ee62cfb16ebbf0a4 2909 bytes; final digest ' + t58dg + ' ' + fs.statSync(lane + '/t58-final.md').size + ' bytes. Facts and evidence only. No code change. Nothing is fixed.',
  '',
  'Points at T-HESPER-0055 ticket digest blake3:fde3c07e8e174a48a771cbfd22109213465be67bc2cf6211da1daa608133284e and row f17: f17 F parse {"frameId":"frame:2:0","tick":2,"source":"chat","actor":"hesper","verb":"","verbState":"unknown","objectKind":"","objectCount":null,"recipient":"","modality":"","claimShape":[],"residue":""}. Plain fault: frame.mjs empty-token early return calls frame() with 12 arguments for 13 parameters, so claimShape is [], residue is plain text and utterance is omitted. frame.mjs digest blake3:1bd307cb2dac375e6ab09960e7d69cc59df8de063774981cde43a64a49d84be7 6250 bytes; T55 port preserved it; T56 D-56-01/E-D-56-01 recorded it. Buffy decision 3 and 6. Gate refused ' + g58.findings + ' findings / ' + (g58.prose_strings || g58.prose) + ' prose strings; authority row logs/authority/2026-12-26-hesper-defect-d56-01.jsonl receipt ' + a58.digest + '. This ticket is recorded here and in T57 ticket.',
  '',
  '## T-HESPER-0057 - body.mjs Blood port blocked at live boundary (Hesper, 2026-12-26)', '',
  'Opened through door prove-write first: tickets/T-HESPER-0057.md opening digest blake3:704e50ad431a7e3aa49319f35da80c9aecfb4c2c8728edb62e40f89da0dd2541 5455 bytes; final digest ' + t57dg + ' ' + fs.statSync(lane + '/report.md').size + ' bytes. Registers read: contract ac4a8497... 85367, language 40145546... 2952, own AGENTS both paths 2304d724...; T55 ticket fde3c07e... 15021 and T56 ticket 9a2a3b5c... 30123 read through door.',
  '',
  'body.mjs read through door: digest blake3:7a836d22695eb9f5c8d508022ab50a1b563d72d18a885434f5de480d28ee6ddc 11728 bytes; header says body boundary is motor capabilities, not tasks. Direct imports read: vec3 0.1.10 (package 333e9f00... 821, wrapper 2c9a944a... 78, index c44933da... 5407) and ./pathfinder.mjs 0c8257a5... 267 which imports mineflayer-pathfinder 2.4.5 (package ad97fd4e... 848, index f103ddeb... 21819, lib 11 files); residents package e4b9a0dc... 355 depends on mineflayer ^4.20.1, mineflayer-collectblock, mineflayer-pathfinder, mineflayer-tool; node_modules list shows them present. body.mjs imports no corpus; shared corpus port read blood/corpus main 97ea0913... 18794 package ef037100... 70 and not copied; frame port fc64a63f.../196f8475... read.',
  '',
  'Blocked: body.mjs is async live mineflayer motor calling bot inventory/findBlocks/blockAt/entity/oxygenLevel/pathfinder/setControlState/collectBlock/players/recipesFor/craft/equip/placeBlock/openContainer/toss/consume/lookAt/attack/food plus setTimeout setInterval Promise.race Math.random and recursive ensure. No live Minecraft bot/session tested and no fabricated bot/mc/recipes wrapper contract allowed, so no Blood port written, no oracle method rows, R=0 F=0 B=1. 23 functions identified (21 Body methods + withTimeout/fmt), 0 entered, all 23 never reached; grammar rules entered 0. What would make false: unmodified module runs deterministic methods without live bot or fake double, or a named fake-bot contract is authorized.',
  '',
  'Extra module-load refusal row B-57-01 tested on WSL Debian node with unmodified body.mjs and pathfinder.mjs copies in missing-corpus sandbox without node_modules: exit 0 held true output ' + ml.stdout.trim() + '; receipt ' + H.hash(lane + '/module-load-b01-run.json') + '. Target node_modules present per door list. Defect ticket T58 opened separately and recorded above; final digest ' + t58dg + '.',
  '',
  'Buffy decisions 2-8 recorded: live wiring target Antigravity/Gemini only, Freebuff out; binary lives/hesper/tools/kiroku/, test data lives/hesper/tools/kiroku/data-test; first live test FTS-only; --no-auto-allow; T58 now; b01 stays T56 lane; daemon memory measurement in live wiring ticket. No live kiroku change; kiroku trial data untouched; no heredoc; no C: writes/temp.',
  '',
  'Carrier WSL Debian 13 trixie python 3.13.5 node v22.23.4 kernel 6.18.33.2-microsoft-standard-WSL2; physical Debian 192.168.0.15 refused debian-transport-failed No route to host; debian-run /bin/true and java exit 255 held true; Marlowe/Oriel refused lifestream-not-answering both rounds, 4 refusals. Free space ' + free.free_bytes + ' bytes = ' + free.free_gib + ' GiB on /mnt/f read at ' + free.time_utc + ' (fell from 1.476 GiB at 11:37:17Z; other processes active). Authority row logs/authority/2026-12-26-hesper-body-slice.jsonl receipt ' + a57.digest + '; T58 authority row ' + a58.digest + '. Gate refused T57 ' + g57.findings + ' findings / ' + (g57.prose_strings || g57.prose) + ' prose strings; T58 ' + g58.findings + ' / ' + (g58.prose_strings || g58.prose) + '. Mirror lean, no binary/archive/database/token/body source copy; commit as Hesper <hesper@family>, push life/hesper:life/hesper, never merge.', ''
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
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0057', mirrorStage = 'probes/T-HESPER-0057';
const staged = [], manifest = [];
const pairs = [['read-ticket-open', 'read-t56-ticket-open.json'], ['read-t58-ticket-open', 'read-t58-ticket-open.json'], ['read-contract', 'contract-read.json'], ['read-language', 'agent-language-read.json'], ['read-own-hesper-agents', 'own-hesper-agents-read.json'], ['read-own-agents', 'own-agents-read.json'], ['read-t55-ticket', 'read-t57-t55-ticket.json'], ['read-t56-ticket', 'read-t57-t56-ticket.json']];
for (const [base, srcName] of pairs) {
  let x = H.doorWrite(lane + '/' + srcName, mirrorRel + '/' + base + '.json', 'm57-' + base + '.json', 'systems_orchestration_manager', undefined, undefined, base);
  if (!x.held) { console.log('FAIL', base, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + base + '.json'); manifest.push({ path: mirrorRel + '/' + base + '.json', digest: x.digest, bytes: x.bytes });
  for (const suffix of ['.claim.txt', '.proof.json']) {
    let pw = H.doorWrite(lane + '/' + base + suffix, mirrorRel + '/' + base + suffix, 'm57-' + base + suffix, 'systems_orchestration_manager');
    if (!pw.held) { console.log('FAIL', base + suffix, pw.refusal); process.exit(1); }
    staged.push(mirrorStage + '/' + base + suffix); manifest.push({ path: mirrorRel + '/' + base + suffix, digest: pw.digest, bytes: pw.bytes });
  }
}
const evidence = ['report.md', 't58-final.md', 'report.md.gate.json', 't58-final.md.gate.json', 't57-final-receipt.json', 't58-final-receipt.json', 'open-ticket-57.json', 'open-ticket-58.json', 'read-body-mjs.json', 'read-pathfinder-mjs.json', 'read-residents-package.json', 'read-vec3-package.json', 'read-vec3-wrapper.json', 'read-pathfinder-package.json', 'list-pathfinder-lib.json', 'list-residents-node-modules.json', 'read-blood-corpus-package.json', 'read-blood-frame-package.json', 'cases-extra57.json', 'module-load-driver57.mjs', 'module-load-b01-run.json', 'oracle-wrap57.py', 'step1-open57.js', 'step2-open58.js', 'step2-reads57.js', 'step3-imports57.js', 'step4-body-docs57.js', 'step5-imports-more57.js', 'step6-blood-docs57.js', 'step7-blood-list57.js', 'step8-blood-readme57.js', 'step9-extra57.js', 'step10-checks57.js', 'step11-final57.js', 'step12-close57.js', 'door57.js', 'free-space57.py', 'wsl-carrier57.py', 'git-sparse57.py', 'wsl-carrier.json', 'free-space-now.json', 'read-debian-host.json', 'debian-read-os-release.json', 'debian-run-true.json', 'debian-run-java.json', 'checkin-marlowe.json', 'checkin-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json', 'authority-record-57.json', 'authority-record-58.json', 't0008-gate.json', 't0008-section.md'];
for (const name of evidence) {
  const src = lane + '/' + name; if (!fs.existsSync(src)) { console.log('skip', name); continue; }
  const flat = name.replace(/\//g, '-');
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm57-' + flat, 'systems_orchestration_manager');
  if (!x.held) { console.log('FAIL ev', name, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
}
w = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0057.md', 'mirror57-tree-ticket', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push('tickets/T-HESPER-0057.md'); manifest.push({ path: 'lives/hesper/tree/tickets/T-HESPER-0057.md', digest: w.digest, bytes: w.bytes });
w = H.doorWrite(lane + '/t58-final.md', 'lives/hesper/tree/tickets/T-HESPER-0058.md', 'mirror58-tree-ticket', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push('tickets/T-HESPER-0058.md'); manifest.push({ path: 'lives/hesper/tree/tickets/T-HESPER-0058.md', digest: w.digest, bytes: w.bytes });
const total = manifest.reduce((a, b) => a + b.bytes, 0);
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0057', also: 'T-HESPER-0058', mirror: mirrorRel, files: manifest, count: manifest.length, total_bytes: total, note: 'lean evidence; no binary, archive, database, token or body source copy; no live kiroku change' }, null, 2));
w = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror57-list', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0057.md', 'tickets/T-HESPER-0058.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror count', manifest.length, 'total bytes', total, 'stage count', stage.length);
fs.writeFileSync(lane + '/commit-msg.txt', 'T-HESPER-0057: body.mjs port blocked at live boundary; T-HESPER-0058 defect ticket for D-56-01\n\nRead body.mjs 11728 B through door; it is a live async mineflayer motor importing npm vec3 and ./pathfinder.mjs -> mineflayer-pathfinder, with no corpus import. Recorded blocked at live-session/outside-package boundary; no Blood port or fake wrapper contract written. Added module-load refusal row b01 tested on WSL Debian node (ERR_MODULE_NOT_FOUND vec3). Opened separate defect ticket T-HESPER-0058 for preserved frame.mjs early-return 12-arg/13-param bug pointing at T55 ticket and row f17; facts only, nothing fixed, no code change. Recorded in tracker; mirror lean; free space 0.307 GiB at 11:55Z; Debian and lifestream refusals recorded; gate T57 111/54, T58 47/46. No live kiroku change; trial data untouched.\n');
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T57;
fs.writeFileSync(lane + '/commit-claim.txt', claim);
const proof = H.sign(lane + '/commit-claim.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T57, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const res = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code.json', res.stdout || ''); fs.writeFileSync(lane + '/commit-code.err', res.stderr || '');
let out = {}; try { out = JSON.parse(res.stdout || '{}'); } catch (e) {}
console.log('commit held', out.held, 'head', out.head, 'files', out.files || out.staged, 'refusal', out.refusal || '', (res.stderr || '').slice(0, 300));
if (!out.held) process.exit(1);
const p = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T57], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code.json', p.stdout || ''); fs.writeFileSync(lane + '/push-code.err', p.stderr || '');
let po = {}; try { po = JSON.parse(p.stdout || '{}'); } catch (e) {}
console.log('push held', po.held, 'head', po.head, 'refspec', po.refspec || '', 'refusal', po.refusal || '', (p.stderr || '').slice(0, 300));
if (!po.held) process.exit(2);
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({ commit: out.head, pushed_head: po.head, msg_digest: msgDg, staged_count: stage.length, t57_digest: t57dg, t58_digest: t58dg }, null, 2));
console.log('final head', po.head);
