const fs = require('fs');
const cp = require('child_process');
const H = require('./door54.js');
const root = H.root, lane = H.lane;
const T = H.T54('systems_orchestration_manager');
const rw = root + '/lives/sable/build/stream-gate-runner.exe';
const lh = n => H.hash(lane + '/' + n);
const R = n => JSON.parse(fs.readFileSync(lane + '/' + (n.endsWith('.json') ? n : n + '.json'), 'utf8'));
const sp = H.runScript(lane + '/git-sparse.py', 'sparse-add-54', 'systems_orchestration_manager', ['probes/T-HESPER-0054']);
console.log('sparse', sp.held, sp.exit);
const tr = H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker-54', 'systems_orchestration_manager');
if (!tr.held) process.exit(1);
const gate = R('ticket-gate-final-54'), auth = R('authority-record-54');
const stop = R('daemon-stop-54'), dur = R('daemon-state-during-54'), rem = R('removed-lane-files-54');
const fsA = JSON.parse(R('free-space-after-54.json').stdout);
const carrier = JSON.parse(R('wsl-carrier-54.json').stdout);
const dr = R('debian-read-os-release-54'), drHost = R('read-debian-host-54'), chk = R('checkin-54-marlowe');
const bytesDuring = dur.dataFiles.reduce((a, b) => a + b.bytes, 0);
const section = [
  '', '## T-HESPER-0054 - shared kiroku daemon test (Hesper, 2026-12-26)', '',
  'Opened through door prove-write first: tickets/T-HESPER-0054.md opening digest ' + JSON.parse(fs.readFileSync(lane + '/open-ticket-54.json', 'utf8').split('\n{')[0]).digest + ', final digest ' + lh('ticket-54-final-body.md') + ', ' + fs.statSync(lane + '/ticket-54-final-body.md').size + ' bytes. Registers read: contract ' + R('contract-read-54').digest + ', language ' + R('agent-language-read-54').digest + ', own AGENTS ' + R('own-hesper-agents-read-54').digest + ', scope-list refused ' + R('scope-list-54').refusal + ' once.',
  '',
  'Same lane probes/T-HESPER-0053, same kiroku 1.4.12 binary, full-text only. Started one shared daemon with `build/kiroku.exe daemon --data-dir <lane>/data --http 127.0.0.1:47731`; pid 8072; socket list showed LocalAddress 127.0.0.1 LocalPort 47731 State Listen OwningProcess 8072; .http_addr 127.0.0.1:47731; GET /health returned 200 {"ok":true,"service":"kiroku","transport":"streamable-http","version":"1.4.12"}. Watcher/sleep/backup/update false; no 0.0.0.0 listener.',
  '',
  'Two clients at once over HTTP: `mcp --data-dir <lane>/data --agent hesper --remote http://127.0.0.1:47731/mcp` and the marlowe twin; both initialized 1.4.12 and 11 tools. Concurrent kiroku_record calls took 340 ms total and both OK: Hesper private sealed-otter-054 episode b53661, Marlowe group shared-heron-054 episode 497154. Readback: Heself search sealed-otter-054 count 1 self; Marlowe search sealed-otter-054 count 0 hits []; Marlowe boot/timeline no private token or id; group note visible both ways; Heself boot ep=5(hesper:3,marlowe:2) integrity ok #a4442b6b; Marlowe boot integrity ok anomalies 0; CLI search/boot via door exit 0. Two records at once touch issue 24 shape only; old load path and timeout not reproduced.',
  '',
  'Stop with own route: wrote empty `<lane>/data/.daemon.stop`; daemon consumed it (file gone) and exited in ' + stop.elapsed_ms + ' ms after ' + stop.polls + ' poll. After stop Get-Process kiroku empty, port 47731 empty, no kiroku listener; lock files .backup.lock/.daemon.lock/.integrity_heads.lock/.restore.lock remain 0 B released, no process owns them; no kill needed. Firewall: no Windows Security Alert/firewall window seen at startup or during run; rules matching kiroku empty; total firewall rule count 886 -> 886; no rule changed. Limit: a brief prompt could have opened and closed between checks.',
  '',
  'Sizes: lane data ' + bytesDuring + ' B in ' + dur.dataFiles.length + ' files during daemon; ' + rem.data_after_bytes + ' B in ' + rem.data_after_files + ' files after stop. Removed after test, not committed: build/kiroku.exe 18515968 B sha256 c5a10113..., zip 7042710 B sha256 a4eea702..., dist/kiroku/ 12 entries; existence after false. Receipt removed-lane-files-54.json. Mirror trimmed to small evidence, no binary/archive/database/token, six carried read pairs.',
  '',
  'Registers/refusals: WSL carrier answered ' + carrier.os_release[0] + ' python ' + carrier.python + ' node ' + carrier.node_version + '; physical host 192.168.0.15 refused: debian-read ' + dr.refusal + ' detail ' + dr.detail + ', debian-run /bin/true and java exit 255; read-debian-host-54 refused ' + drHost.refusal + ' (wrong ticket project suffix, recorded as result). Lifestream refused ' + chk.refusal + ' both rounds. Free space 1.519 -> ' + fsA.free_gib + ' GiB on /mnt/f, before/after only. Gate refused with ' + gate.findings + ' findings / ' + (gate.prose_strings || gate.prose) + ' prose strings, digest ' + (gate.gate_digest || gate.digest) + ', pin ' + gate.pin + '; counts recorded as result. Authority row logs/authority/2026-12-26-hesper-kiroku-shared-daemon.jsonl receipt ' + auth.digest + '. No heredoc this turn. Next module named in ticket: frame.mjs 6250 B on fixed list digest 94cc4041..., next after observation.mjs. Wiring into family still separate, not applied. Committed as Hesper <hesper@family>, pushed life/hesper:life/hesper, never merged.', ''
].join('\n');
fs.writeFileSync(lane + '/t0008-section-54.md', section);
let r = cp.spawnSync(rw, ['rewrite', lane + '/t0008-section-54.md'], { cwd: root, encoding: 'utf8' });
r = cp.spawnSync(rw, ['gate', lane + '/t0008-section-54.md'], { cwd: root, encoding: 'utf8' });
fs.writeFileSync(lane + '/t0008-gate-54.json', r.stdout || '');
try { const g = JSON.parse(r.stdout || '{}'); console.log('tracker gate', r.status, g.findings, g.prose_strings || g.prose); } catch (e) {}
fs.writeFileSync(lane + '/t0008-body-54.md', tr.content + fs.readFileSync(lane + '/t0008-section-54.md', 'utf8'));
let w = H.doorWrite(lane + '/t0008-body-54.md', 'lives/hesper/tree/tickets/T-HESPER-0008.md', 't0008-54-receipt', 'systems_orchestration_manager', tr.digest);
console.log('tracker', w.held, w.digest, w.bytes, w.refusal || '');
if (!w.held) process.exit(1);

const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0054', mirrorStage = 'probes/T-HESPER-0054';
const staged = [], manifest = [];
const pairMap = [['read-ticket-54-open', 'read-ticket-54-open.json'], ['read-contract-54', 'contract-read-54.json'], ['read-language-54', 'agent-language-read-54.json'], ['read-agents-54', 'own-agents-read-54.json'], ['read-hesper-agents-54', 'own-hesper-agents-read-54.json'], ['read-free-space-54', 'free-space-before-54.json']];
for (const [base, srcName] of pairMap) {
  let x = H.doorWrite(lane + '/' + srcName, mirrorRel + '/' + base + '.json', 'm54-' + base + '.json', 'systems_orchestration_manager', undefined, undefined, base);
  if (!x.held) { console.log('FAIL', base, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + base + '.json'); manifest.push({ path: mirrorRel + '/' + base + '.json', digest: x.digest, bytes: x.bytes });
  for (const suffix of ['.claim.txt', '.proof.json']) {
    let pw = H.doorWrite(lane + '/' + base + suffix, mirrorRel + '/' + base + suffix, 'm54-' + base + suffix, 'systems_orchestration_manager');
    if (!pw.held) { console.log('FAIL', base + suffix, pw.refusal); process.exit(1); }
    staged.push(mirrorStage + '/' + base + suffix); manifest.push({ path: mirrorRel + '/' + base + suffix, digest: pw.digest, bytes: pw.bytes });
  }
}
const evidence = ['ticket-54-final-body.md', 'ticket-gate-final-54.json', 'ticket-54-final-receipt.json', 'open-ticket-54.json', 'daemon-two-clients.js', 'daemon-two-clients-log.json', 'daemon-two-clients.out', 'daemon-privacy-check-54.json', 'daemon-cli-readback-54.json', 'daemon-state.ps1', 'daemon-state-during-54.json', 'daemon-state-after-stop-54.json', 'daemon-stop-54.json', 'step3-readback54.js', 'step4-stop54.js', 'step5-debian54.js', 'step6-remove54.js', 'step8-final54.js', 'door54.js', 'step1-open54.js', 'step2-reads54.js', 'step9-close54.js', 'search-hesper-private-54.json', 'search-marlowe-private-54.json', 'boot-hesper-54.json', 'boot-marlowe-54.json', 'removed-lane-files-54.json', 'data/config.toml', 'help-mcp.json', 'wsl-carrier-54.json', 'wsl-carrier.py', 'free-space.py', 'free-space-before-54.json', 'free-space-after-54.json', 'debian-read-os-release-54.json', 'read-debian-host-54.json', 'debian-run-true-54.json', 'debian-run-java-54.json', 'checkin-54-marlowe.json', 'checkin-54-oriel.json', 'checkin2-54-marlowe.json', 'checkin2-54-oriel.json', 'authority-record-54.json', 't0008-gate-54.json', 't0008-section-54.md', 'read-tracker-54.json', 'read-t52-ticket.json'];
for (const name of evidence) {
  const src = lane + '/' + name; if (!fs.existsSync(src)) { console.log('skip', name); continue; }
  const flat = name.replace(/\//g, '-');
  const x = H.doorWrite(src, mirrorRel + '/' + flat, 'm54-' + flat, 'systems_orchestration_manager');
  if (!x.held) { console.log('FAIL ev', name, x.refusal); process.exit(1); }
  staged.push(mirrorStage + '/' + flat); manifest.push({ path: mirrorRel + '/' + flat, digest: x.digest, bytes: x.bytes });
}
w = H.doorWrite(lane + '/ticket-54-final-body.md', 'lives/hesper/tree/tickets/T-HESPER-0054.md', 'mirror54-tree-ticket', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push('tickets/T-HESPER-0054.md'); manifest.push({ path: 'lives/hesper/tree/tickets/T-HESPER-0054.md', digest: w.digest, bytes: w.bytes });
const total = manifest.reduce((a, b) => a + b.bytes, 0);
fs.writeFileSync(lane + '/mirror-list-54.json', JSON.stringify({ ticket: 'T-HESPER-0054', mirror: mirrorRel, files: manifest, count: manifest.length, total_bytes: total, note: 'trimmed to small evidence only; no binary, archive, database, token or extracted docs copy' }, null, 2));
w = H.doorWrite(lane + '/mirror-list-54.json', mirrorRel + '/mirror-list.json', 'mirror54-list', 'systems_orchestration_manager');
if (!w.held) process.exit(1);
staged.push(mirrorStage + '/mirror-list.json');
const stage = ['tickets/T-HESPER-0054.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/code-stage-list-54.json', JSON.stringify(stage, null, 2));
console.log('mirror count', manifest.length, 'total bytes', total, 'stage count', stage.length);

fs.writeFileSync(lane + '/commit-msg-54.txt', 'T-HESPER-0054: shared kiroku daemon loopback HTTP test with own stop route\n\nOne shared kiroku 1.4.12 daemon on 127.0.0.1:47731 with watcher/sleep/backup/update off. Two simultaneous MCP clients hesper and marlowe recorded two episodes at once (340 ms), private memo stayed hidden from the other voice, group notes visible both ways, boot integrity ok. Own .daemon.stop sentinel stopped daemon in 943 ms; process list, port and listener empty after; lock files remain 0-byte released files. Firewall prompt not seen, kiroku rules empty, rule count 886 -> 886, no rule changed. Two records touch issue 24 shape only, old load path not reproduced. Data 532,691 B after stop. Removed lane binary 18,515,968 B and archive 7,042,710 B after test, not committed. WSL carrier answered; physical Debian and lifestream refusals recorded; read-debian-host wrong-suffix refusal recorded. Next module named: frame.mjs 6250 B after observation.mjs. Wiring separate, not applied. Gate counts 143/64 then 144/64 recorded as result.\n');
const worktree = root + '/lives/hesper/tree';
const msgDg = H.hash(lane + '/commit-msg-54.txt');
const claim = 'commit|' + H.win(worktree) + '|' + msgDg + '|' + T;
fs.writeFileSync(lane + '/commit-claim-54.txt', claim);
const proof = H.sign(lane + '/commit-claim-54.txt');
const args = ['commit', '--path', worktree, '--message-file', lane + '/commit-msg-54.txt', '--proof', proof, '--ticket', T, '--name', 'Hesper', '--email', 'hesper@family'];
for (const s of stage) args.push('--stage', s);
const res = cp.spawnSync(H.D, args, { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/commit-code-54.json', res.stdout || ''); fs.writeFileSync(lane + '/commit-code-54.err', res.stderr || '');
let out = {}; try { out = JSON.parse(res.stdout || '{}'); } catch (e) {}
console.log('commit held', out.held, 'head', out.head, 'files', out.files || out.staged, 'refusal', out.refusal || '', (res.stderr || '').slice(0, 300));
if (!out.held) process.exit(1);
const p = cp.spawnSync(H.D, ['push', '--branch', 'life/hesper', '--ticket', T], { cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
fs.writeFileSync(lane + '/push-code-54.json', p.stdout || ''); fs.writeFileSync(lane + '/push-code-54.err', p.stderr || '');
let po = {}; try { po = JSON.parse(p.stdout || '{}'); } catch (e) {}
console.log('push held', po.held, 'head', po.head, 'refspec', po.refspec || '', 'refusal', po.refusal || '', (p.stderr || '').slice(0, 300));
if (!po.held) process.exit(2);
fs.writeFileSync(lane + '/final-head-54.json', JSON.stringify({ commit: out.head, pushed_head: po.head, msg_digest: msgDg, staged_count: stage.length }, null, 2));
console.log('final head', po.head);
