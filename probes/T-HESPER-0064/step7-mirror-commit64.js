const fs = require('fs');
const cp = require('child_process');
const H = require('./door64.js');
const lane = H.lane;
const root = H.root;
const T64sys = H.T64('systems_orchestration_manager');
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0064';
const mirrorStage = 'probes/T-HESPER-0064';
H.runScript(lane + '/git-sparse64.py', 'sparse-add64', 'systems_orchestration_manager', ['probes/T-HESPER-0064']);
const files = [
  'report.md', 'report.md.gate.json', 'open-ticket-64.json', 'open-ticket-64.md', 'open-ticket-64.md.gate.json',
  'config-live64.json', 'data-live-config64-before.json', 'data-live-config64-after.json', 'data-live-config64-patched.toml',
  'write-data-live-config64-patched.json', 'write-data-live-config64.claim.txt', 'write-data-live-config64.proof.json',
  'live-config64-read.json', 'live-config64-check.json', 'kiroku-exe64.json',
  'mcp-live64.json', 'mcp-live64.js', 'osprobe64.js', 'osprobe-pre64.json', 'osprobe-running64.json', 'osprobe-afterstop64.json', 'osprobe-final64.json',
  'stop64.js', 'stop64-stop1.json', 'stop-sentinel64-stop1.json', 'stop-sentinel64-stop1.claim.txt', 'stop-sentinel64-stop1.proof.json',
  'list-data-live64-start.json', 'list-wiring64.json', 'list-wiring64-after.json', 'data-live-list64-stop1-after.json',
  'data-live-after-stop164.json', 'readme64-receipt.json', 'README-draft.md', 'README-draft.md.gate.json',
  'free-space64-start.json', 'free-space64-after.json', 'free-space64.py', 'probe-data64.py', 'git-sparse64.py',
  'checkin64.js', 'checkins64.json', 'checkin64-marlowe.json', 'checkin64-oriel.json',
  'authority-record-64.json', 'tickets64-receipt.json', 't0008-section64.md', 't0008-gate64.json',
  'door64.js', 'step1-open64.js', 'step2-reads64.js', 'step3-config64.js', 'step4-readme64.js', 'step5-authority64.js', 'step6-tickets64.js', 'step6b-fix64.js', 'step7-mirror-commit64.js'
];
const staged = [];
const manifest = [];
let total = 0;
for (const flat of files) {
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('mirror missing', flat); process.exit(1); }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm64-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat);
  manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
  total += x.bytes;
}
fs.writeFileSync(lane + '/mirror-list64.json', JSON.stringify({ ticket: 'T-HESPER-0064', mirror: mirrorRel, files: manifest, count: manifest.length + 1, total_bytes: total, note: 'lean text evidence; no binary, archive, database, token, data-live database copy or note markdown copy; note texts and digests are ticket evidence rows only; README lives outside tree and is recorded by receipt' }, null, 2));
const wm = H.doorWrite(lane + '/mirror-list64.json', mirrorRel + '/mirror-list64.json', 'mirror64-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list64.json');
const stage = ['tickets/T-HESPER-0064.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/commit-stage-list64.json', JSON.stringify(stage, null, 2));
console.log('mirror files', manifest.length + 1, 'bytes', total + wm.bytes, 'stage', stage.length);
const msg = 'T-HESPER-0064: move kiroku data-live to loopback port 47717 and finish handover documents\n\nRecord README beside the kept 0-byte backup, ONNX decision, shm normal line, issue #24 rule, four-step civilian runbook, and the two kept fixture note evidence rows after one proved start and one clean sentinel stop on 47717.\n';
fs.writeFileSync(lane + '/commit-msg.txt', msg);
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T64sys;
fs.writeFileSync(lane + '/commit-claim64.txt', claim);
const proof = H.sign(lane + '/commit-claim64.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T64sys, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code64.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code64.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse((cres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T64sys], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code64.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-code64.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse((pres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('push held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
const tr = JSON.parse(fs.readFileSync(lane + '/tickets64-receipt.json', 'utf8'));
const auth = JSON.parse(fs.readFileSync(lane + '/authority-record-64.json', 'utf8').split('\n{')[0]);
const finalCfg = H.doorRead(root + '/lives/hesper/tools/kiroku/data-live/config.toml', 'data-live-config64-final', 'systems_orchestration_manager');
const finalLive = H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'live-config64-final', 'ala-gemini');
fs.writeFileSync(lane + '/final-head64.json', JSON.stringify({
  commit: cout.head, pushed_head: pout.head, msg_digest: msgDg, staged_count: stage.length,
  t64_digest: tr.tree_ticket.digest, t64_bytes: tr.tree_ticket.bytes, root_ticket: tr.root_ticket,
  tracker_digest: tr.tracker.digest, tracker_bytes: tr.tracker.bytes,
  authority_receipt: auth.digest, authority_bytes: auth.bytes,
  report_gate: tr.report_gate, tracker_gate: tr.tracker_gate,
  mirror_count: manifest.length + 1, mirror_bytes: total + wm.bytes,
  final_config: { held: finalCfg.held, digest: finalCfg.digest, bytes: finalCfg.bytes, bind_47717: finalCfg.content.includes('bind = "127.0.0.1:47717"') },
  final_live: { held: finalLive.held, digest: finalLive.digest, bytes: finalLive.bytes },
  pushed_head_file: pout
}, null, 2));
console.log('final-head64', pout.head);
console.log('final config', finalCfg.digest, finalCfg.bytes, finalCfg.content.includes('bind = "127.0.0.1:47717"'));
console.log('final live', finalLive.digest, finalLive.bytes);
