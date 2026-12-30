const H = require('./door61.js');
const fs = require('fs');
const cp = require('child_process');
const data = H.root + '/lives/hesper/tools/kiroku/data-test';
fs.writeFileSync(H.lane + '/empty-sentinel61.bin', Buffer.alloc(0));
const t0 = new Date();
const ms0 = Date.now();
const w = H.doorWrite(H.lane + '/empty-sentinel61.bin', data + '/.daemon.stop', 'write-stop-sentinel61', 'systems_orchestration_manager');
const wMs = Date.now();
let polls = 0, last = '';
while (Date.now() - ms0 < 30000) {
  polls++;
  const r = cp.spawnSync('powershell.exe', ['-NoProfile', '-Command', "$p=@(Get-Process kiroku -ErrorAction SilentlyContinue).Count; $c=@(Get-NetTCPConnection -LocalPort 47731 -State Listen -ErrorAction SilentlyContinue).Count; Write-Output \"$p,$c\""], { encoding: 'utf8', timeout: 15000 });
  last = (r.stdout || '').trim();
  if (last === '0,0') break;
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 100);
}
const ms1 = Date.now();
const receipt = { route: 'door write empty .daemon.stop sentinel inside data-test, then poll process and listener state', started_utc: t0.toISOString(), sentinel_write_utc: new Date(wMs).toISOString(), stopped_observed_utc: new Date(ms1).toISOString(), start_to_stopped_ms: ms1 - ms0, sentinel_write_ms: wMs - ms0, polls, last_state: last, sentinel_write: w, stop_file_exists_after: fs.existsSync(data + '/.daemon.stop') };
fs.writeFileSync(H.lane + '/stop-daemon61.json', JSON.stringify(receipt, null, 2));
console.log(JSON.stringify(receipt, null, 2).slice(0, 2500));
