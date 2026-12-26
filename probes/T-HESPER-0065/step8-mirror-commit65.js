const fs = require('fs');
const cp = require('child_process');
const H = require('./door65.js');
const lane = H.lane;
const root = H.root;
const T65sys = H.T65('systems_orchestration_manager');
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0065';
const mirrorStage = 'probes/T-HESPER-0065';
const sp = H.runScript(lane + '/git-sparse65.py', 'sparse-add65', 'systems_orchestration_manager', ['probes/T-HESPER-0065']);
if (!sp.held) { console.log('sparse add failed', sp.refusal); process.exit(1); }
const files = [
  'report.md', 'report.md.gate.json', 'open-ticket-65.json', 'open-ticket-65.md', 'open-ticket-65.md.gate.json',
  'live-config65-before.json', 'live-config65-before-check.json', 'live-config65-after.json',
  'data-live-config65-before.json', 'data-live-config65-final.json', 'kiroku-exe65.json',
  'list-data-live65-start.json', 'list-data-live65-final.json', 'list-wiring65.json',
  'stop65-stop1.json', 'stop-sentinel65-stop1.json', 'stop-sentinel65-stop1.claim.txt', 'stop-sentinel65-stop1.proof.json',
  'data-live-after-stop165.json', 'data-live-list65-stop1-after.json', 'data-live-probe65-after-stop1.json',
  'osprobe-pre65.json', 'osprobe-after-ag-launch.json', 'osprobe-before-cleanup65.json', 'osprobe-afterstop65.json', 'osprobe-final65.json',
  'antigravity-start65.json', 'antigravity-start65.out.txt',
  'checkin65-marlowe.json', 'checkin65-oriel.json', 'checkins65.json',
  'free-space65-start.json', 'free-space65-corrected.json',
  'authority-record-65.json', 'tickets65-receipt.json', 't65-root-ticket.json', 't65-tree-ticket.json', 't0008-receipt65.json',
  't0008-section65.md', 't0008-gate65.json',
  'door65.js', 'step1-open65.js', 'step2-reads65.js', 'step3-start-ag65.js', 'step6-docs65.js', 'step6b-publish65.js',
  'step6c-final65.js', 'step7-authority65.js', 'step8-mirror-commit65.js', 'checkin65.js', 'osprobe65.js', 'stop65.js',
  'free-space65.py', 'probe-data65.py', 'git-sparse65.py'
];
const staged = [];
const manifest = [];
let total = 0;
for (const flat of files) {
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('mirror missing', flat); process.exit(1); }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm65-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat);
  manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
  total += x.bytes;
}
fs.writeFileSync(lane + '/mirror-list65.json', JSON.stringify({ ticket: 'T-HESPER-0065', mirror: mirrorRel, files: manifest, count: manifest.length + 1, total_bytes: total, note: 'lean text evidence; no binary, archive, database, token, data-live database copy or note markdown copy; no Antigravity proof; live settings read only and unchanged' }, null, 2));
const wm = H.doorWrite(lane + '/mirror-list65.json', mirrorRel + '/mirror-list65.json', 'mirror65-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list65.json');
const stage = ['tickets/T-HESPER-0065.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/commit-stage-list65.json', JSON.stringify(stage, null, 2));
console.log('mirror files', manifest.length + 1, 'bytes', total + wm.bytes, 'stage', stage.length);
const msg = 'T-HESPER-0065: close Antigravity line, add Freebuff runbook and PWA kiroku route ticket\n\nRecord Ala\'s decision closing the Antigravity line, keep live settings untouched, write the Freebuff family agent runbook from T-HESPER-0064 facts, write the Basement Chat PWA kiroku route ticket for Marlowe, stop the daemon, and record refusals, gate receipts, authority row and lean mirror. Buffy reviews and merges the pull request.\n';
fs.writeFileSync(lane + '/commit-msg.txt', msg);
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T65sys;
fs.writeFileSync(lane + '/commit-claim65.txt', claim);
const proof = H.sign(lane + '/commit-claim65.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T65sys, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code65.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code65.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse((cres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T65sys], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-local65.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-local65.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse((pres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('push local held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'remote', pout.remote, 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
fs.writeFileSync(lane + '/local-head65.json', JSON.stringify({ commit: cout.head, local_push: pout, msg_digest: msgDg, staged_count: stage.length, mirror_count: manifest.length + 1, mirror_bytes: total + wm.bytes, commit_receipt: cout }, null, 2));
console.log('local-head65', pout.head);
