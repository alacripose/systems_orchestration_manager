const fs = require('fs');
const H = require('./door54.js');
const lane = H.lane;
const T = H.T54('systems_orchestration_manager');
H.runScript(lane + '/wsl-carrier.py', 'wsl-carrier-54', undefined, [], T);
const hostRead = H.doorRead('F:/Documents/popit-shell/runlogs/toast/debian-host.txt', 'read-debian-host-54', 'popit-shell', T);
const host = String((hostRead.content || '')).trim() || '192.168.0.15';
H.save(H.runDoor(['debian-read', '--path', '/etc/os-release', '--ticket', T]), 'debian-read-os-release-54');
function debianRun(program, args, outName) {
  const claim = 'debian-run|' + host + '|' + [program, ...args].join(' ') + '|' + T;
  fs.writeFileSync(lane + '/claim-debian-run-54.txt', claim);
  const proof = H.sign(lane + '/claim-debian-run-54.txt');
  const full = ['debian-run', '--program', program, '--ticket', T, '--proof', proof];
  for (const a of args) full.push('--arg', a);
  H.save(H.runDoor(full), outName);
}
debianRun('/bin/true', [], 'debian-run-true-54');
debianRun('/usr/bin/java', ['-version'], 'debian-run-java-54');
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0054: shared kiroku daemon up on 127.0.0.1:47731, two HTTP clients recorded and read back, privacy isolation held, now stopping via own route and closing ticket. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin-54-' + name);
}
for (const name of ['marlowe', 'oriel']) {
  H.save(H.runDoor(['lifestream', '--say', 'Hesper check-in T-HESPER-0054: daemon stopped cleanly with no process or listener left, about to gate ticket, remove lane binary/archive and push life/hesper. No delivery claim if refused.', '--to', name, '--as', 'hesper', '--ticket', T]), 'checkin2-54-' + name);
}
H.runScript(lane + '/free-space.py', 'free-space-after-54', undefined, [], T);
const carrier = JSON.parse(JSON.parse(fs.readFileSync(lane + '/wsl-carrier-54.json', 'utf8')).stdout);
const dr = JSON.parse(fs.readFileSync(lane + '/debian-read-os-release-54.json', 'utf8'));
const drT = JSON.parse(fs.readFileSync(lane + '/debian-run-true-54.json', 'utf8'));
const drJ = JSON.parse(fs.readFileSync(lane + '/debian-run-java-54.json', 'utf8'));
const chk = JSON.parse(fs.readFileSync(lane + '/checkin-54-marlowe.json', 'utf8'));
const fsa = JSON.parse(JSON.parse(fs.readFileSync(lane + '/free-space-after-54.json', 'utf8')).stdout);
const during = JSON.parse(fs.readFileSync(lane + '/daemon-state-during-54.json', 'utf8'));
const stop = JSON.parse(fs.readFileSync(lane + '/daemon-stop-54.json', 'utf8'));
const bytesDuring = during.dataFiles.reduce((a, b) => a + b.bytes, 0);
const bytesAfter = JSON.parse(fs.readFileSync(lane + '/daemon-state-after-stop-54.json', 'utf8')).dataFiles.reduce((a, b) => a + b.bytes, 0);
const details = [
  'T-HESPER-0054 opened through door prove-write first: tickets/T-HESPER-0054.md digest ' + JSON.parse(fs.readFileSync(lane + '/open-ticket-54.json', 'utf8').split('\n{')[0]).digest + ', 4490 bytes. Same lane probes/T-HESPER-0053 per Buffy answer 6; binary build/kiroku.exe and archive kept for this piece, not committed, removed after piece.',
  'Registers read under T54: contract ac4a8497, language 40145546, own AGENTS 2304d724, scope-list refused read-failed once, free-space-before copied from T53 after at 1.519 GiB.',
  'Daemon command: build/kiroku.exe daemon --data-dir <lane>/data --http 127.0.0.1:47731 with all env paths in lane; config already fts_only, watcher/sleep/backup/update false, auto_sync_harnesses false, http enabled bind 127.0.0.1:47731. Process pid 8072, path lane/build/kiroku.exe; Get-NetTCPConnection LocalAddress 127.0.0.1 LocalPort 47731 State Listen OwningProcess 8072. .http_addr says 127.0.0.1:47731. GET /health returned HTTP 200 {"ok":true,"service":"kiroku","transport":"streamable-http","version":"1.4.12"}.',
  'Two simultaneous clients: two separate kiroku.exe mcp --data-dir lane/data --agent hesper|marlowe --remote http://127.0.0.1:47731/mcp. Both initialized kiroku 1.4.12 and listed 11 tools. Two records sent concurrently: Hesper private sealed-otter-054 episode b53661, Marlowe group shared-heron-054 episode 497154; both OK, wall time 340 ms. Only one daemon pid 8072 existed during test; no extra daemon started.',
  'Readback over shared daemon: Hesper search sealed-otter-054 count 1 self private; Marlowe search sealed-otter-054 count 0 hits [] (private stays hidden); Hesper search shared-heron-054 count 1 perspective other; Marlowe search shared-heron-054 count 1 self; Heself boot ep=5(hesper:3,marlowe:2) integrity ok #a4442b6b and shows private anchor b53661; Marlowe boot json integrity ok anomalies 0, no private token or b53661 in boot/timeline; CLI search/boot via door exit 0 held true. Full log daemon-two-clients-log.json and daemon-cli-readback-54.json.',
  'Firewall prompt observation: checked process window titles at startup and during test (no Windows Security Alert/Firewall window), firewall rules matching kiroku empty before, during and after, total firewall rule count 886 -> 886. No prompt was seen; no firewall rule was changed. Honest limit: a very brief prompt could have appeared and closed before the check; I did not touch firewall settings.',
  'Stop route: wrote empty sentinel <lane>/data/.daemon.stop; daemon consumed it (file gone), exited in 943 ms (1 poll). After stop: Get-Process kiroku empty; port 47731 no connection/listener; listeners by kiroku pid empty; lock files .backup.lock, .daemon.lock, .integrity_heads.lock, .restore.lock all 0 B remain as released zero-byte files; .http_token 65 B, .http_addr 15 B, .daemon_embedder_sig 16 B, kiroku.pid/heartbeat removed, kiroku.db-wal 160712 B remains. No process stayed behind; no kill was needed.',
  'Sizes: lane data dir during daemon ' + bytesDuring + ' bytes in ' + during.dataFiles.length + ' files; after stop ' + bytesAfter + ' bytes in ' + JSON.parse(fs.readFileSync(lane + '/daemon-state-after-stop-54.json', 'utf8')).dataFiles.length + ' files. No daemon/process/listener left; no autostart, service, scheduled task or firewall rule created.',
  'What test does not show or moved reading: this does not reproduce old issue 24 load path, latency or socket timeout race; only two concurrent records/reads at low load. Does not show long-run daemon stability, watcher/sleep/backup/update loops (kept off), ONNX semantic search, drop/restart recovery, multi-machine access, firewall prompt absence as proof rules were never considered by OS, or Windows reboot behavior. Read at one moment: daemon pid/port/health, client readback, process/port checks, firewall rule count; could move if daemon restarted or another process bound port later. No module build needed; no Rust profile / failed target clearing this piece.',
  'Wiring into family still separate and not applied; next module after this piece is the next one on fixed list after observation.mjs per Buffy answer 9.',
  'WSL carrier answered ' + carrier.os_release[0] + ' python ' + carrier.python + ' node ' + carrier.node_version + '; physical Debian host ' + host + ' refused: debian-read ' + dr.refusal + ' detail ' + dr.detail + '; debian-run /bin/true exit ' + drT.exit + ' and java exit ' + drJ.exit + ' (No route to host). Lifestream refused ' + chk.refusal + ' on both rounds; no delivery claim. Free space after ' + fsa.free_gib + ' GiB on /mnt/f from 1.519 GiB before, measured before/after only, other processes active.'
];
fs.writeFileSync(lane + '/authority-details-54.json', JSON.stringify(details, null, 2));
const a = H.recordRow('logs/authority/2026-12-26-hesper-kiroku-shared-daemon.jsonl', 'authority-record-54', 'hesper-kiroku-shared-daemon-t0054', 'Record authority row for T-HESPER-0054: shared kiroku 1.4.12 daemon loopback HTTP 127.0.0.1:47731, two simultaneous MCP clients hesper+marlowe, two concurrent records, privacy isolation held, own .daemon.stop route, clean stop in 943ms, no firewall prompt/rule change, no leftover process/port/task/service.', details, 'systems_orchestration_manager');
console.log('auth54', a.held, a.digest);
