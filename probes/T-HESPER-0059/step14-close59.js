const fs = require('fs');
const cp = require('child_process');
const H = require('./door59.js');
const root = H.root, lane = H.lane;
const T59 = H.T59('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const info = JSON.parse(fs.readFileSync(lane + '/close-info.json', 'utf8'));
const R = n => JSON.parse(fs.readFileSync(lane + '/' + n, 'utf8'));

// sparse add mirror dir
H.runScript(lane + '/git-sparse59.py', 'sparse-add59', 'systems_orchestration_manager', ['probes/T-HESPER-0059']);
const sp = R('sparse-add59.json');
console.log('sparse', sp.held, sp.exit, (sp.stdout || '').slice(0, 120), sp.refusal || '');

// tracker fresh read and append
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final59', 'systems_orchestration_manager');
if (!tr.held) { console.log('tracker read failed', tr.refusal); process.exit(1); }
let section = `\n\n## T-HESPER-0059 - read-only boundary survey; T-HESPER-0057 closed as blocked proof\n\n- **Ticket:** T-HESPER-0059 final digest \`${info.t59_digest}\`, ${info.t59_bytes} B; opening digest \`blake3:c98a24acafa2c8de3a75352867b63ad42d399b6f6b128ae68815638d6f1cc74a\`, 5,244 B. Branch \`life/hesper\`; commit/push follows this tracker write.\n- **Free space first through door:** 308,776,960 B = 0.288 GiB at 2026-12-26T12:00:31.140238+00:00; later 306,733,056 B = 0.286 GiB at 12:03:48Z; at close 306,073,600 B = 0.285 GiB at 12:06:15Z. All below 0.5 GiB, so **no build at all**: no Blood build, no oracle run, no port source. Other processes active; point readings.\n- **Fixed list walk:** list-residents-src receipt \`blake3:af7a15581fcd196517f735b469bc911595a441206be0ac15aaa4e18e36df1d9c\`, content \`blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96\`, 12 files. Already ported before: axis.mjs (T42), corpus.mjs (shared), frame.mjs (T55), observation.mjs (T52), pathfinder.mjs (T47 manifest), perception.mjs (T50), recipes.mjs (T48), store.mjs (T51), verbs.mjs (T46). Remaining unported: **body.mjs** \`7a836d22...\` blocked by \`vec3\` \`333e9f00...\` and \`./pathfinder.mjs\` \`0c8257a5...\` -> \`mineflayer-pathfinder\` \`ad97fd4e...\`; **main.mjs** \`33644d9d...\` blocked by \`mineflayer\` \`5c1b342b...\`, \`minecraft-data\` \`bc7b778d...\`, \`vec3\` \`333e9f00...\`, \`./pathfinder.mjs\`, \`mineflayer-tool\` \`912ce500...\`; **say.mjs** \`34183010...\` blocked by \`import mineflayer from "mineflayer";\` (\`5c1b342b...\`) and live \`mineflayer.createBot\`. \`say.mjs\` and \`pathfinder.mjs\` confirmed from source this piece, not memory. No fake contract or stand-in types; no unblocked unported module exists; no module chosen; boundary survey and stop. Compare counts R=0 F=0 B=3 source-classified blocked unported modules (not tested rows).\n- **T-HESPER-0057 closure:** accepted at \`db5505dc92bceda514395fa90e82d38adc866857\`; closed as blocked proof per Buffy decision 4 with blocked finding kept; tree/root digest \`${info.t57_tree_digest}\`, ${info.t57_tree_bytes} B; closure gate refused findings ${info.t57_gate.findings}, prose strings ${info.t57_gate.prose}, receipt \`${info.t57_gate.receipt}\`. **T-HESPER-0058 stays open and untouched.** \`b01\` stays in T57 lane.\n- **T59 gate:** writer rewrite and pinned gate run, refusal counts recorded as result: findings ${info.t59_gate.findings}, prose strings ${info.t59_gate.prose}, gate digest \`${info.t59_gate.gate_digest}\`, pin \`${info.t59_gate.pin}\`, receipt \`${info.t59_gate.receipt}\`.\n- **Lifestream:** Marlowe and Oriel both rounds refused \`lifestream-not-answering\` (192.168.0.2:8842 active refusal), 4 refusals total; no delivery claim. No Debian claim made this piece; no WSL carrier claim. Authority row \`logs/authority/2026-12-26-hesper-boundary-survey.jsonl\` receipt \`${info.auth59}\`.\n- **This tracker section gate:** refusal counts recorded as result: findings @@GT_F@@, prose strings @@GT_P@@, receipt @@GT_R@@. Mirror lean under \`probes/T-HESPER-0059/\`; no binary/archive/database/token/target source copy; no live kiroku change; commit as Hesper <hesper@family>, push \`life/hesper\`, never merge.\n`;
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
  const after = before.replace(/@@GT_F@@/g, String(gt.findings)).replace(/@@GT_P@@/g, String(gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@GT_R@@/g, gtrc);
  fs.writeFileSync(lane + '/t0008-section.md', after);
  if (after === before) break;
}
console.log('tracker section gate', gt.findings, gt.prose_strings || gt.prose, gtrc);
const tbody = tr.content + fs.readFileSync(lane + '/t0008-section.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body.md', tbody);
let wt = H.doorWrite(lane + '/t0008-body.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt', 'systems_orchestration_manager', tr.digest);
console.log('tracker write', wt.held, wt.digest, wt.bytes, wt.refusal || '');
if (!wt.held) process.exit(1);

// mirror lean evidence
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0059';
const mirrorStage = 'probes/T-HESPER-0059';
const staged = [], manifest = [];
const evidence = [
  'report.md', 'report.md.gate.json', 't59-final-receipt.json', 't57-closed.md', 't57-closed.md.gate.json', 't57-closed-root-receipt.json',
  'boundary-survey.json', 'free-space-now.json', 'free-space-after-survey.json', 'free-space-close.json',
  'read-t56-fixed-list.json', 'list-residents-src.json', 'read-tree-t57-close.json', 'read-say-mjs.json', 'read-pathfinder-mjs.json',
  'open-ticket-59.json', 'authority-record-59.json', 'checkin-marlowe.json', 'checkin-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json',
  'close-info.json', 't0008-gate.json', 't0008-section.md', 'door59.js', 'free-space59.py', 'step1-open59.js', 'step6-survey59.js', 'step13-finaldocs59.js', 'step14-close59.js', 'git-sparse59.py'
];
for (const flat of evidence) {
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('missing evidence', flat); process.exit(1); }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm59-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat);
  manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
}
const total = manifest.reduce((a, b) => a + b.bytes, 0);
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0059', also: 'T-HESPER-0057 closure', mirror: mirrorRel, files: manifest, count: manifest.length, total_bytes: total, note: 'lean text evidence; no binary, archive, database, token or target source copy; no live kiroku change' }, null, 2));
let wm = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror59-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0059.md', 'tickets/T-HESPER-0057.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(stage, null, 2));
console.log('mirror count', manifest.length + 1, 'total bytes', total + wm.bytes, 'stage count', stage.length);

// commit and push
fs.writeFileSync(lane + '/commit-msg.txt', 'T-HESPER-0059: read-only boundary survey; all remaining unported modules blocked; T57 closed as blocked proof\n\nWalked the fixed list through door past frame.mjs and body.mjs. Free space was 0.288 GiB at 12:00:31Z and 0.285 GiB at 12:06:15Z, below 0.5 GiB, so no build, oracle run or port source was made. Already ported: axis, corpus, frame, observation, pathfinder, perception, recipes, store, verbs. Remaining unported body.mjs, main.mjs and say.mjs are all blocked by outside/live imports (vec3, mineflayer-pathfinder, mineflayer, minecraft-data, mineflayer-tool); say.mjs and pathfinder.mjs confirmed directly from source. No module chosen; no fake contract or stand-in types; R=0 F=0 B=3 blocked unported modules by source classification. Closed T-HESPER-0057 as blocked proof with finding kept (digest ' + info.t57_tree_digest + '); T-HESPER-0058 stays open and untouched; b01 stays T57 lane. Lifestream refused 4 times; no Debian claim. Gate T59 ' + info.t59_gate.findings + '/' + info.t59_gate.prose + '; T57 closure ' + info.t57_gate.findings + '/' + info.t57_gate.prose + '. No live kiroku change; mirror lean; commit/push life/hesper only.\n');
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T59;
fs.writeFileSync(lane + '/commit-claim.txt', claim);
const proof = H.sign(lane + '/commit-claim.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T59, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse(cres.stdout || '{}'); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T59], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-code.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse(pres.stdout || '{}'); } catch (e) {}
console.log('push held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
fs.writeFileSync(lane + '/final-head.json', JSON.stringify({ commit: cout.head, pushed_head: pout.head, msg_digest: msgDg, staged_count: stage.length, t59_digest: info.t59_digest, t57_digest: info.t57_tree_digest, tracker_digest: wt.digest, tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc }, authority_digest: info.auth59, free_space_gib: info.free.free_gib, free_space_time_utc: info.free.time_utc }, null, 2));
console.log('final head', pout.head);
