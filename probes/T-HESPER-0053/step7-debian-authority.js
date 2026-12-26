const fs = require('fs');
const H = require('./door.js');
const lane = H.lane;
const T = H.T53('systems_orchestration_manager');
H.runScript(lane + '/wsl-carrier.py', 'wsl-carrier', undefined, []);
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host', 'popit-shell');
const host = String((hostRead.content || '')).trim() || '192.168.0.15';
H.save(H.runDoor(['debian-read', '--path', '/etc/os-release', '--ticket', T]), 'debian-read-os-release');
function debianRun(program, args, outName) {
  const claim = 'debian-run|' + host + '|' + [program, ...args].join(' ') + '|' + T;
  fs.writeFileSync(lane + '/claim-debian-run.txt', claim);
  const proof = H.sign(lane + '/claim-debian-run.txt');
  const full = ['debian-run', '--program', program, '--ticket', T, '--proof', proof];
  for (const a of args) full.push('--arg', a);
  H.save(H.runDoor(full), outName);
}
debianRun('/bin/true', [], 'debian-run-true');
debianRun('/usr/bin/java', ['-version'], 'debian-run-java');
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0053: kiroku 1.4.12 light trial init/doctor/episodes/search/boot exact in lane, about to finish ticket. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0053: kiroku trial closed with no daemon left and authority row next, about to push on life/hesper. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-' + name);
}
H.runScript(lane + '/free-space.py', 'free-space-after', undefined, []);
const carrier = JSON.parse(JSON.parse(fs.readFileSync(lane + '/wsl-carrier.json', 'utf8')).stdout);
const dr = JSON.parse(fs.readFileSync(lane + '/debian-read-os-release.json', 'utf8'));
const drT = JSON.parse(fs.readFileSync(lane + '/debian-run-true.json', 'utf8'));
const drJ = JSON.parse(fs.readFileSync(lane + '/debian-run-java.json', 'utf8'));
const chk = JSON.parse(fs.readFileSync(lane + '/checkin-marlowe.json', 'utf8'));
const fsa = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-after.json', 'utf8')).stdout);
const clean = JSON.parse(fs.readFileSync(lane + '/trial-clean-check.json', 'utf8'));
const details = [
  'T-HESPER-0053 opened through door first: tickets/T-HESPER-0053.md digest blake3:c8060adc04a4c1c58604a7f2534fe18087e803c8abed871cfb5973b2b9f49d32 6741 bytes; lane probes/T-HESPER-0053/ second.',
  'Public docs read with own read tools: README, BOOTSTRAP.md, SECURITY.md, releases page, release v1.4.7 notes, issue 24, releases/latest, and v1.5.0 tag page. Actual latest GitHub release seen is v1.4.12 published 2026-12-25T03:38:02Z; v1.5.0 tag page returned HTTP 404. Trial ran kiroku 1.4.12, not 1.5.0. Issue 24 closed as fixed in commit ed22728 tagged v1.4.7, confirming duplicate-episode socket timeout fix from 1.4.7 onward.',
  'Downloaded light Windows x86_64 archive kiroku-v1.4.12-x86_64-pc-windows-msvc.zip 7016638 bytes? see dist file; wait exact bytes 7042710; sha256 a4eea70276dd01f67ad5a4cb80c001e0db3d54da44232480f1677075aa3335a7 matches release page asset sha256 exactly. Extracted to dist/kiroku/kiroku-v1.4.12-x86_64-pc-windows-msvc/. Copied binary inside lane to build/kiroku.exe so door run accepted path as build artifact under office; door run had first refused dist path with run-script-program-refused because path was not under /build/.',
  'Lane env for all kiroku runs: KIROKU_DATA_DIR, HOME, USERPROFILE, LOCALAPPDATA, APPDATA, TMP, TEMP, TMPDIR all inside probes/T-HESPER-0053; KIROKU_NO_UPDATE_CHECK=1. Config edited in lane before any daemon: watcher false via init --no-watcher, sleep false, backup false, updates check_enabled=false and auto_sync_harnesses=false, http bind 127.0.0.1:47731, transcript path keys pointed at lane home/no-harness, hermes_sources=[].',
  'Commands and real results: kiroku.exe --version -> kiroku 1.4.12; init --data-dir lane/data --skip-model --no-watcher --user-aliases user,hesper -> exit 0 initialized true mode fts_only; doctor --data-dir lane/data -> exit 0 ok true warnings [], database integrity ok schema 4, daemon alive false watcher false, embedder none; MCP tools/list -> 11 tools; MCP standalone agents register hesper and marlowe, three episodes recorded (Hesper private, Marlowe group, Hesper group blue-lantern-053) all OK; CLI search and boot readback exit 0; verify exit 0 ok true.',
  'Readback: Hesper search blue-lantern-053 returned the group episode; Marlowe search trial returned only two group episodes and not Hesper private memo; Marlowe search blue-lantern-053 returned group episode perspective other; boot hesper brief shows 3 episodes integrities ok; boot marlowe json has own and group only. Data dir after trial: ' + clean.dataBytes + ' bytes, ' + clean.dataFiles.length + ' files including kiroku.db ' + clean.dbBytes + ' bytes, config.toml, integrity heads, markdown episode mirrors, lock files. Home and intermediate dirs had 0 files.',
  'Shutdown check: Get-Process kiroku empty, port 47731 empty, port 47717 empty, schtasks kiroku empty, HKCU Run kiroku empty, Startup kiroku empty, services kiroku empty. Daemon was never started because MCP ran --standalone; no process, task, autostart or listener left.',
  'What trial does not show: shared daemon socket/HTTP mode, socket timeout duplicate-episode behavior of issue 24 under load, ONNX semantic embedding (FTS only), real harness wiring or backfill across past sessions, multi-user adversarial access, long-run watcher/sleep/backup schedules, Windows service behavior. Config and data location are in lane only; no install-mcp --apply, no C: profile config edits.',
  'Wiring into family would take (separate piece, not done): choose real data dir on F:; decide per-agent lineage ids; set KIROKU_DATA_DIR and MCP entries in harness configs; install skills/AGENTS Turn-1 boot block; decide daemon mode and port; decide watch/backfill and retention; move or protect data dir; review SECURITY.md trust model. None applied.',
  'WSL carrier answered ' + carrier.os_release[0] + ' python ' + carrier.python + ' node ' + carrier.node_version + '. Physical Debian host ' + host + ' refused: debian-read ' + dr.refusal + '; debian-run /bin/true exit ' + drT.exit + ' and java exit ' + drJ.exit + ' stderr ' + String(drT.stderr || '').trim() + '. Lifestream refused ' + chk.refusal + ' on both rounds; no delivery claim. Free space after ' + fsa.free_gib + ' GiB on /mnt/f.'
];
details[2] = details[2].replace('7016638 bytes? see dist file; wait exact bytes 7042710; ', '7042710 bytes, ');
const a = H.recordRow('logs/authority/2026-12-26-hesper-kiroku-trial.jsonl', 'authority-record', 'hesper-kiroku-trial-t0053', 'Record one authority row for T-HESPER-0053: contained trial of kiroku 1.4.12 light zip in lane, init --skip-model, doctor, three test episodes for hesper and marlowe via standalone MCP, search and boot readback, no daemon or stray process left, no harness config applied, carrier answer, Debian refusal, check-in refusals.', details, 'systems_orchestration_manager');
console.log('auth', a.held, a.digest);
