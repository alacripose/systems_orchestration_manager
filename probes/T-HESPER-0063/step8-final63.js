const fs = require('fs');
const cp = require('child_process');
const H = require('./door63.js');
const root = H.root, lane = H.lane;
const T63sys = H.T63('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';

function gateLoop(file, patchFn) {
  let g = {}, rc = '', status = '';
  for (let i = 0; i < 10; i++) {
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
function vals(g, rc) {
  return { f: g.findings, p: (g.prose_strings != null ? g.prose_strings : g.prose), w: (g.files_walked != null ? g.files_walked : 'unknown'), fl: (g.floor != null ? g.floor : 'unknown'), d: (g.gate_digest || g.digest || 'unknown'), pin: (g.pin || 'unknown'), r: rc };
}
function patchGateText(s, v) {
  if (/@@G63_F@@/.test(s)) {
    return s.replace(/@@G63_F@@/g, v.f).replace(/@@G63_P@@/g, v.p).replace(/@@G63_W@@/g, v.w).replace(/@@G63_FL@@/g, v.fl).replace(/@@G63_D@@/g, v.d).replace(/@@G63_PIN@@/g, v.pin).replace(/@@G63_R@@/g, v.r);
  }
  const seg = 'Gate writer rewrite and pinned gate run: findings ' + v.f + ', prose strings ' + v.p + ', files walked ' + v.w + ', floor ' + v.fl + ', gate digest ' + v.d + ', pin ' + v.pin + ', receipt ' + v.r + '.';
  return s.replace(/Gate writer rewrite and pinned gate run: findings [^\n]*?receipt blake3:[0-9a-f]{64}\./, seg);
}
function writeTicket(file, rel, tstr, outName) {
  const dg = H.hash(lane + '/' + file);
  const dest = root + '/' + rel;
  const claim = 'write|' + H.win(dest) + '|' + dg + '|' + tstr;
  fs.writeFileSync(lane + '/claim-' + outName + '.txt', claim);
  const proof = H.sign(lane + '/claim-' + outName + '.txt');
  const res = H.runDoor(['ticket', '--write', rel, '--ticket', tstr, '--proof', proof], Buffer.from(fs.readFileSync(lane + '/' + file, 'utf8'), 'utf8'));
  fs.writeFileSync(lane + '/' + outName + '.json', res.stdout || '');
  fs.writeFileSync(lane + '/' + outName + '.err', res.stderr || '');
  let j = {}; try { j = JSON.parse((res.stdout || '').split('\n{')[0]); } catch (e) {}
  console.log('ticket write', outName, 'exit', res.status, 'held', j.held, 'digest', j.digest, 'bytes', j.bytes, 'refusal', j.refusal || '');
  return j;
}

const ga = gateLoop('report.md', (s, g, rc) => patchGateText(s, vals(g, rc)));
console.log('gate initial', ga.g.findings, ga.g.prose_strings != null ? ga.g.prose_strings : ga.g.prose, H.hash(lane + '/report.md'));

const authDetails = [
  'T-HESPER-0063 opened first through door prove-write: opening digest blake3:cde75a238c42616ce6cccb9842556219aaa4fd16fb23dfea0bb98e962e2afa67, 6851 B. Read T-HESPER-0062 ticket blake3:3843de98..., 14554 B. Live C:/Users/ala/.gemini/config/mcp_config.json read through door under ala-gemini ticket: held true 378 B digest blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29, one mcpServers.kiroku entry with absolute command F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe, args ["mcp"], env keys KIROKU_DATA_DIR data-live, KIROKU_AGENT_ID hesper, KIROKU_BRIEF_BUDGET 8192; no cwd, no serverUrl; config.json untouched; file did not move.',
  'Backup: T62 0-byte backup copied through door script to probes/T-HESPER-0063/backup/mcp_config.pre (0 B, digest blake3:af1349..., sha256 e3b0c442...) and one copy written through door to lives/hesper/kiroku-wiring/mcp_config.pre (0 B, same digest, held true, list 1 file). Free space through door: start 1,259,147,264 B = 1.173 GiB at 2026-12-26T13:17:22Z; before init 1,257,078,784 B at 13:19:50Z; after init 1,256,435,712 B at 13:19:50Z; running 1,253,928,960 B at 13:21:42Z; after restart 1,252,597,760 B at 13:22:39Z; close 1,249,927,168 B = 1.164 GiB at 13:24:08Z.',
  'Initialized data-live via exact installed binary with init --data-dir F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live --skip-model --no-watcher --user-aliases user,hesper, exit 0; created 5 files 335,859 B (integrity_heads 92, config 8087, kiroku.db 327680, two lock files 0) plus dirs extracted/markdown. Patched config.toml through door to FTS-only trial-safe: backend none, updates off, auto-sync off, bind 127.0.0.1:47731; 8089 B digest blake3:7bbed588... .',
  'Launch shape from live settings: exact installed binary absolute path, args ["mcp"], same three env values from file plus lane isolation env; stdio initialize returned kiroku 1.4.12 protocol 2024-11-05, tools/list 11 tools, tools/call register/record/search before any host load. Auto-spawned daemon pid 12572 at 13:20:39.841Z; working set 10,973,184 B, peak 10,973,184 B, private 2,060,288 B, handles 128, threads 5 at OS probe 13:21:41.635Z; listener 127.0.0.1:47731 owned pid 12572; data-live running 15 files 584,625 B at probe 13:21:57.643Z.',
  'Round trip through launch shape: Hesper private note ep-2026-12-26-hesper-private-192fe8 text The amber feather waits beside the quiet door token live-hesper-amber-063; Marlowe private note ep-2026-12-26-marlowe-private-99405e text The cobalt lantern burns by the west window token live-marlowe-cobalt-063. Searches counts 1/0/0/1: each voice returns only own note and none of other; full snippet text shown. First raw-text assertion bug caught (query echo on zero hits), corrected by JSON parse; voice-isolation63.json pass. Note .daemon.lock unreadable from WSL while running; probe fixed; lock 0 B after stop.',
  'Stop1 sentinel through door: started 13:22:02.921Z, write 13:22:03.037Z, stopped observed 13:22:03.844Z, 923 ms, 1 poll, state 0,0, sentinel removed; OS probe 13:22:05.244Z no kiroku process/listener. Restart fresh launch shape auto-spawned pid 15016 at 13:22:12.980Z, tools 11; searches again counts 1/0/0/1 same episode ids/full text; daemon OS probe 13:22:38.992Z working set 11,874,304 B, peak 12,005,376 B, private 2,150,400 B, handles 128, threads 8. Stop2: started 13:22:39.894Z, write 13:22:40.011Z, stopped 13:22:40.876Z, 982 ms, state 0,0, sentinel removed; OS probe 13:22:42.326Z and final probe 13:24:09.560Z no kiroku process/listener. Locks .daemon.lock/.integrity_heads.lock/.restore.lock 0 B readable, no lock content; no sentinel. Final data-live 11 files 584,584 B.',
  'Data survives restart: totals 584,584 B and 11 files same; kiroku.db sha256 178eff... same, kiroku.db-wal a72fe... same, config 1c54f... same, Hesper markdown cc7019... 587 B same, Marlowe markdown 16bf4c... 592 B same; only SQLite shared-memory kiroku.db-shm sha changed 094068... to 1702cf... (32768 B). Lane-copy other-entry test: dummy entry command/args beside kiroku, added cwd to kiroku; dummy deep-equal, keys command and args, sha256 7b9f... same, blake3 869e... same; lane copy after edit door read 635 B digest e1fb5b...; live settings unchanged.',
  'Live settings final read through door 378 B digest blake3:ed93c66d... unchanged. Ala section in ticket and tracker: off steps, IDE check ask row A-63-01, timeout defaults 300 s connect/180 s per call; later ticket row L-63-01 for live other-entry survival proof; host reads file at start so restart running Antigravity session required. No Antigravity session started. Lifestream Marlowe/Oriel refused lifestream-not-answering (2 refusals); no Debian claim. Gate and tracker receipt follow.'
];
const auth = H.recordRow('logs/authority/2026-12-26-hesper-kiroku-data-live.jsonl', 'authority-record-63', 'hesper-kiroku-data-live-t0063', 'Record one authority row for T-HESPER-0063: initialize data-live FTS-only and prove exact stdio launch shape Antigravity will use without starting Antigravity, with two private voice notes and isolation, measurements, clean sentinel stop with no leftovers, fresh-start survival with data digests, lane-copy other-entry survival, backup copy, Ala section with off steps, IDE check ask row and timeouts, and later live other-entry row.', authDetails, 'systems_orchestration_manager');
if (!auth.held) { console.log('authority failed', auth.refusal, fs.readFileSync(lane + '/authority-record-63.json', 'utf8').slice(0, 800)); process.exit(1); }
console.log('authority held', auth.digest, auth.bytes);
let rpt = fs.readFileSync(lane + '/report.md', 'utf8').replace(/@@AUTH63@@/g, auth.digest);
fs.writeFileSync(lane + '/report.md', rpt);

const gf = gateLoop('report.md', (s, g, rc) => {
  s = s.replace(/@@AUTH63@@/g, auth.digest);
  return patchGateText(s, vals(g, rc));
});
const remain = (fs.readFileSync(lane + '/report.md', 'utf8').match(/@@[A-Z0-9_]+@@/g) || []);
console.log('gate final', gf.g.findings, gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, H.hash(lane + '/report.md'), fs.statSync(lane + '/report.md').size, H.hash(lane + '/report.md.gate.json'), 'remaining', remain);
if (remain.length) process.exit(1);

const rootTicket = writeTicket('report.md', 'tickets/T-HESPER-0063.md', T63sys, 't63-final-receipt');
const tree63 = H.doorWrite(lane + '/report.md', 'lives/hesper/tree/tickets/T-HESPER-0063.md', 'mirror63-tree-ticket', 'systems_orchestration_manager');
if (!tree63.held) { console.log('tree63 write failed', tree63.refusal); process.exit(1); }
console.log('T63 tree digest', tree63.digest, tree63.bytes);
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-final63', 'systems_orchestration_manager');
if (!tr.held) { console.log('tracker read failed', tr.refusal); process.exit(1); }
let section = `\n\n## T-HESPER-0063 - data-live initialized and stdio launch shape proved without starting Antigravity\n\n- **Ticket:** final digest \`${tree63.digest}\`, ${tree63.bytes} B; opening \`blake3:cde75a238c42616ce6cccb9842556219aaa4fd16fb23dfea0bb98e962e2afa67\`, 6,851 B. Branch \`life/hesper\`; commit/push follows.\n- **Live settings:** read through door 378 B digest \`blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29\`, one \`mcpServers.kiroku\` entry, absolute command, args \`["mcp"]\`, three env values, data dir \`lives/hesper/tools/kiroku/data-live\`; unchanged. Backup in lane \`probes/T-HESPER-0063/backup/mcp_config.pre\` and at \`lives/hesper/kiroku-wiring/mcp_config.pre\`, both 0 B digest \`blake3:af1349...\`.\n- **data-live and launch shape:** initialized FTS-only with installed binary (5 files 335,859 B; config patched updates/auto-sync off, loopback bind 47731), final 11 files 584,584 B. Launch shape used exact installed binary, args \`["mcp"]\` and same three env values; stdio initialize kiroku 1.4.12, tools/list 11 tools, then tools/call. Two private notes written through it: Hesper note \`ep-2026-12-26-hesper-private-192fe8\` text "The amber feather waits beside the quiet door." token \`live-hesper-amber-063\`; Marlowe note \`ep-2026-12-26-marlowe-private-99405e\` text "The cobalt lantern burns by the west window." token \`live-marlowe-cobalt-063\`. Searches counts 1/0/0/1: each voice returned only its own note and none of the other; full text shown. First harness raw-text check had a query-echo bug, corrected by JSON count/hits parse.\n- **Cost, stop, restart:** running data-live 15 files 584,625 B; daemon OS WorkingSet64 10,973,184 B (~10.47 MiB), peak 10,973,184 B, private 2,060,288 B, handles 128, threads 5 at 13:21:41Z (PowerShell Get-Process/Get-NetTCPConnection method). Stop1 sentinel 13:22:03.037Z, stop 13:22:03.844Z (923 ms), state 0,0; restart daemon pid 15016 working set 11,874,304 B; stop2 sentinel 13:22:40.011Z, stop 13:22:40.876Z (982 ms), state 0,0. Final and after-stop probes show no kiroku process, no listener 47731, locks all 0 B readable with no lock content, sentinel absent. Fresh start returned both notes with same episode ids and counts 1/0/0/1. Data digests before/after restart equal for \`kiroku.db\` \`178eff...\`, \`kiroku.db-wal\` \`a72fe...\`, config and both markdown notes; only \`kiroku.db-shm\` changed (SQLite shared-memory state file, 32,768 B).\n- **Other-entry lane copy:** dummy entry beside kiroku with keys \`command\` and \`args\`, then kiroku edited by adding \`cwd\`; dummy deep-equal, sha256 \`7b9f...\` and blake3 \`869e...\` same; lane copy door readback 635 B digest \`e1fb5b...\`; live settings untouched. Later ticket row \`L-63-01\` opens live other-entry proof.\n- **Free space and rows:** start 1,259,147,264 B = 1.173 GiB at 13:17:22Z; before init 1,257,078,784 B; after init 1,256,435,712 B; running 1,253,928,960 B; after restart 1,252,597,760 B; close 1,249,927,168 B = 1.164 GiB at 13:24:08Z. Ask row \`A-63-01\` for Ala's own IDE check steps; no Antigravity session started; host reads file at start so a running Antigravity session must be restarted before it sees the server.\n- **Lifestream and gate:** Marlowe/Oriel refused \`lifestream-not-answering\` (2 refusals); no Debian claim. Authority row \`logs/authority/2026-12-26-hesper-kiroku-data-live.jsonl\` receipt \`${auth.digest}\`. Gate T63 findings ${gf.g.findings}, prose ${gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose}, receipt \`${H.hash(lane + '/report.md.gate.json')}\`. Tracker section gate: findings @@GT63_F@@, prose @@GT63_P@@, receipt @@GT63_R@@. Mirror lean under \`probes/T-HESPER-0063/\`; commit as Hesper <hesper@family>, push \`life/hesper\`, never merge.\n\n### T-HESPER-0063 Ala section: turn off, IDE check, timeouts\n\n**Turn the setting off (exact steps, one line each).** Switch on when \`mcpServers.kiroku\` is present, off when absent; Antigravity App, IDE and CLI share one file; host reads it at start.\n1. Close any running Antigravity App, IDE or CLI session before editing.\n2. Keep a byte copy of the current \`C:/Users/ala/.gemini/config/mcp_config.json\` in a safe place.\n3. Replace \`C:/Users/ala/.gemini/config/mcp_config.json\` with the kept 0-byte backup at \`probes/T-HESPER-0063/backup/mcp_config.pre\` or \`lives/hesper/kiroku-wiring/mcp_config.pre\` (or remove only \`mcpServers.kiroku\` and keep every other key).\n4. Read back and confirm bytes 0 and digest \`blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262\` if you used the kept backup.\n5. Stop any kiroku daemon started for \`data-live\` if you want no kiroku process running; if you edited JSON instead, confirm \`mcpServers.kiroku\` is absent and no other server entry was dropped.\n6. Restart Antigravity App, IDE and CLI so all three read the absent key.\n\n**Check kiroku from Ala's own Antigravity IDE (ask row A-63-01; no Antigravity session started by me).**\n1. Close and reopen the Antigravity IDE session so it reads \`C:/Users/ala/.gemini/config/mcp_config.json\` at start.\n2. Open the IDE MCP servers or tools panel and confirm local stdio server \`kiroku\` is listed with command \`F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe\`, args \`mcp\`, env values for data-live, agent id hesper and brief budget 8192.\n3. Start one agent chat and ask it to call \`kiroku_search\` query \`live-hesper-amber-063\`, agent_id \`hesper\`, mode \`fts\`; expect one hit titled \`T063 live Hesper note: amber\` with the amber feather text (or call \`kiroku_boot\` agent_id \`hesper\` format \`brief\`).\n4. If \`kiroku\` does not appear, confirm live file 378 B digest \`blake3:ed93c66d...\` and restart the IDE; wait up to the timeout defaults for the first slow call.\n5. Do not edit the file during a running session; \`mcpServers.kiroku\` must stay present for the server entry to remain on.\n\n**Timeout defaults:** tool call timeouts about **300 s to connect** and **180 s per call**; a slow first start within those limits is not a fault. No Antigravity session was started; live host load remains unproven.\n`;
fs.writeFileSync(lane + '/t0008-section63.md', section);
let gt = {}, gtrc = '';
for (let i = 0; i < 8; i++) {
  let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section63.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-section63.md.rewrite.log', r.stdout || '');
  r = cp.spawnSync(rw, ['gate', lane + '/t0008-section63.md'], { cwd: root, encoding: 'utf8' });
  fs.writeFileSync(lane + '/t0008-gate63.json', r.stdout || '');
  try { gt = JSON.parse(r.stdout || '{}'); } catch (e) { gt = {}; }
  gtrc = H.hash(lane + '/t0008-gate63.json');
  const before = fs.readFileSync(lane + '/t0008-section63.md', 'utf8');
  let after = before.replace(/@@GT63_F@@/g, gt.findings).replace(/@@GT63_P@@/g, (gt.prose_strings != null ? gt.prose_strings : gt.prose)).replace(/@@GT63_R@@/g, gtrc);
  after = after.replace(/Tracker section gate: findings (\d+|@@GT63_F@@), prose (\d+|@@GT63_P@@), receipt (blake3:[0-9a-f]{64}|@@GT63_R@@)/, 'Tracker section gate: findings ' + gt.findings + ', prose ' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + ', receipt ' + gtrc);
  fs.writeFileSync(lane + '/t0008-section63.md', after);
  if (after === before) break;
}
console.log('tracker gate', gt.findings, gt.prose_strings != null ? gt.prose_strings : gt.prose, gtrc);
const tbody = tr.content + fs.readFileSync(lane + '/t0008-section63.md', 'utf8');
fs.writeFileSync(lane + '/t0008-body63.md', tbody);
const wt = H.doorWrite(lane + '/t0008-body63.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-receipt63', 'systems_orchestration_manager', tr.digest);
if (!wt.held) { console.log('tracker write failed', wt.refusal); process.exit(1); }
console.log('tracker digest', wt.digest, wt.bytes);

H.runScript(lane + '/git-sparse63.py', 'sparse-add63', 'systems_orchestration_manager', ['probes/T-HESPER-0063']);
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0063';
const mirrorStage = 'probes/T-HESPER-0063';
const files = [
  'report.md', 'report.md.gate.json', 'open-ticket-63.json', 'backup63.json', 'backup/mcp_config.pre',
  'free-space-63-start.json', 'free-space-63-before-init.json', 'free-space-63-after-init.json', 'free-space-63-running.json', 'free-space-63-after-restart.json', 'free-space-63-close.json',
  'live-config63-read.json', 'live-config63-check.json', 'live-config63-dir-list.json', 'live-config63-final.json', 'live-config63-dir-final.json',
  'write-perm-backup63.json', 'write-perm-backup63.claim.txt', 'write-perm-backup63.proof.json', 'list-perm-backup63.json', 'list-perm-backup63-final.json',
  'init-live63-result.json', 'step3-init63.js', 'init-live63.js', 'data-live-list63-after-init.json', 'data-live-config63-after-init.json', 'data-live-config63-patched-read.json', 'data-live-config63-patched.toml', 'config-live63.json',
  'data-live-after-init63.json', 'data-live-after-session163.json', 'data-live-after-stop163.json', 'data-live-after-session263.json', 'data-live-after-stop263.json', 'data-live-final63.json',
  'data-live-list63-after-session1.json', 'data-live-list63-after-session2.json', 'data-live-list63-stop1-after.json', 'data-live-list63-stop2-after.json', 'data-live-list63-final.json',
  'mcp-live63-first.json', 'mcp-live63-restart.json', 'voice-isolation63.json', 'measurements63.json',
  'osprobe-pre.json', 'osprobe-pre-session.json', 'osprobe-after-session1.json', 'osprobe-after-stop1.json', 'osprobe-after-session2.json', 'osprobe-after-stop2.json', 'osprobe-final-check.json',
  'stop63-stop1.json', 'stop63-stop2.json', 'restart-survival63.json',
  'other-entry63.json', 'settings-copy63-original.json', 'settings-copy63-with-dummy.json', 'settings-copy63-after-edit.json', 'dummy-entry63.json', 'dummy-entry63-after.json', 'other-entry63-door-read-after.json',
  'checkin63-marlowe.json', 'checkin63-oriel.json', 'checkins63.json',
  'final-state63.json', 'authority-record-63.json', 't63-final-receipt.json', 't0008-section63.md', 't0008-gate63.json',
  'door63.js', 'free-space63.py', 'step1-open63.js', 'copybackup63.py', 'step2-reads63.js', 'step3-read-more63.js', 'step3b-readt61.js', 'probe-data63.py', 'step4-config63.js', 'mcp-live63.js', 'analyze63.js', 'step5-measure63.js', 'stop63.js', 'step5b-after-restart63.js', 'step6-compare63.js', 'other-entry63.js', 'checkin63.js', 'step7-finalchecks63.js', 'git-sparse63.py', 'step8-final63.js'
];
const staged = [];
const manifest = [];
let total = 0;
for (const flat of files) {
  const src = lane + '/' + flat;
  if (!fs.existsSync(src)) { console.log('mirror source missing', flat); continue; }
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm63-' + flat.replace(/[^a-zA-Z0-9._-]/g, '_'), 'systems_orchestration_manager');
  if (!x.held) { console.log('mirror write failed', flat, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes }); total += x.bytes;
}
fs.writeFileSync(lane + '/mirror-list63.json', JSON.stringify({ ticket: 'T-HESPER-0063', mirror: mirrorRel, files: manifest, count: manifest.length + 1, total_bytes: total, note: 'lean text evidence; no binary, archive, database, token or data-live database copy; backup is 0 bytes; permanent backup copy lives/hesper/kiroku-wiring/mcp_config.pre is outside tree and recorded by receipt' }, null, 2));
const wm = H.doorWrite(lane + '/mirror-list63.json', mirrorRel + '/mirror-list63.json', 'mirror63-list', 'systems_orchestration_manager');
if (!wm.held) { console.log('mirror list failed', wm.refusal); process.exit(1); }
staged.push(mirrorStage + '/mirror-list63.json');
const stage = ['tickets/T-HESPER-0063.md', 'tickets/T-HESPER-0008.md', ...staged.filter(x => !x.startsWith('tickets/'))];
fs.writeFileSync(lane + '/commit-stage-list63.json', JSON.stringify(stage, null, 2));
console.log('mirror files', manifest.length + 1, 'bytes', total + wm.bytes, 'stage', stage.length);

const msg = 'T-HESPER-0063: initialize data-live and prove stdio launch shape without starting Antigravity\n\n'
  + 'Live settings checked through door unchanged at 378 B blake3:ed93c66d...; backup copied to lane and lives/hesper/kiroku-wiring/mcp_config.pre (0 B blake3:af1349...). data-live initialized FTS-only with installed kiroku binary: 5 files 335,859 B after init, config patched updates/auto-sync off and loopback bind 47731; final 11 files 584,584 B. Exact launch shape from file (absolute command, args [mcp], same three env values) proved over stdio: initialize kiroku 1.4.12, tools/list 11 tools, tools/call register/record/search. Two private notes: Hesper amber feather token live-hesper-amber-063, Marlowe cobalt lantern token live-marlowe-cobalt-063; searches counts 1/0/0/1 each voice only own note; full text shown. Running data-live 15 files 584,625 B; daemon OS working set 10,973,184 B peak 10,973,184 B private 2,060,288 B handles 128 threads 5 at 13:21:41Z. Stop1 sentinel write 13:22:03.037Z, stop 13:22:03.844Z, 923 ms, state 0,0; restart daemon pid 15016 working set 11,874,304 B; stop2 write 13:22:40.011Z, stop 13:22:40.876Z, 982 ms, state 0,0; no process, no listener, locks 0 B no content, no sentinel. Fresh start returned both notes same ids counts 1/0/0/1; kiroku.db/wal/config/markdown digests same before/after restart, only kiroku.db-shm changed. Lane-copy dummy entry beside kiroku survived kiroku edit with keys command/args and same sha256/blake3. Ala section with off steps, IDE check ask row A-63-01, timeouts 300 s connect / 180 s per call copied to tracker; later row L-63-01; no Antigravity session started and running session must restart. Lifestream 2 refusals; no Debian claim. Gate T63 ' + gf.g.findings + '/' + (gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose) + '; tracker ' + gt.findings + '/' + (gt.prose_strings != null ? gt.prose_strings : gt.prose) + '. Mirror lean.\n';
fs.writeFileSync(lane + '/commit-msg.txt', msg);
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T63sys;
fs.writeFileSync(lane + '/commit-claim63.txt', claim);
const proof = H.sign(lane + '/commit-claim63.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg.txt', '--proof', proof, '--ticket', T63sys, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const cres = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code63.json', cres.stdout || ''); fs.writeFileSync(lane + '/commit-code63.err', cres.stderr || '');
let cout = {}; try { cout = JSON.parse((cres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('commit held', cout.held, 'head', cout.head, 'files', cout.files || cout.staged, 'refusal', cout.refusal || '', (cres.stderr || '').slice(0, 300));
if (!cout.held) process.exit(1);
const pres = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T63sys], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code63.json', pres.stdout || ''); fs.writeFileSync(lane + '/push-code63.err', pres.stderr || '');
let pout = {}; try { pout = JSON.parse((pres.stdout || '').split('\n{')[0]); } catch (e) {}
console.log('push held', pout.held, 'head', pout.head, 'refspec', pout.refspec || '', 'refusal', pout.refusal || '', (pres.stderr || '').slice(0, 300));
if (!pout.held) process.exit(2);
fs.writeFileSync(lane + '/final-head63.json', JSON.stringify({
  commit: cout.head, pushed_head: pout.head, msg_digest: msgDg, staged_count: stage.length,
  t63_digest: tree63.digest, t63_bytes: tree63.bytes, root_ticket: { digest: rootTicket.digest, bytes: rootTicket.bytes },
  tracker_digest: wt.digest, authority_receipt: auth.digest,
  live_before: { digest: 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29', bytes: 378 },
  live_after: { digest: 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29', bytes: 378 },
  data_live: { total_bytes: 584584, file_count: 11 },
  gate: { findings: gf.g.findings, prose: gf.g.prose_strings != null ? gf.g.prose_strings : gf.g.prose, receipt: H.hash(lane + '/report.md.gate.json') },
  tracker_gate: { findings: gt.findings, prose: gt.prose_strings != null ? gt.prose_strings : gt.prose, receipt: gtrc },
  mirror_count: manifest.length + 1, mirror_bytes: total + wm.bytes, pushed_head_file: pout
}, null, 2));
console.log('final-head63', pout.head);
