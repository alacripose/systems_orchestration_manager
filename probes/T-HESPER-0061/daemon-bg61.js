const H = require('./door61.js');
const fs = require('fs');
const cp = require('child_process');
const data = H.root + '/lives/hesper/tools/kiroku/data-test';
for (const d of ['intermediate', 'home', 'home/AppData/Local', 'home/AppData/Roaming']) fs.mkdirSync(H.lane + '/' + d, { recursive: true });
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: data, KIROKU_NO_UPDATE_CHECK: '1',
  TMP: H.lane + '/intermediate', TEMP: H.lane + '/intermediate', TMPDIR: H.lane + '/intermediate',
  HOME: H.lane + '/home', USERPROFILE: H.lane + '/home',
  LOCALAPPDATA: H.lane + '/home/AppData/Local', APPDATA: H.lane + '/home/AppData/Roaming'
});
const t0 = new Date();
fs.writeFileSync(H.lane + '/start-dispatch61.json', JSON.stringify({ pid: process.pid, dispatched_utc: t0.toISOString(), dispatched_ms: Date.now() }));
const args = ['run', '--program', H.lane + '/build/kiroku.exe', '--ticket', H.T61('systems_orchestration_manager'), '--timeout-ms', '600000', '--', 'daemon', '--data-dir', data, '--http', '127.0.0.1:47731'];
const res = H.runDoor(args, undefined, H.lane, env);
const t1 = new Date();
fs.writeFileSync(H.lane + '/start-daemon61-return.json', JSON.stringify({ command: 'devkit-example ' + args.join(' '), dispatched_utc: t0.toISOString(), returned_utc: t1.toISOString(), elapsed_ms: t1 - t0, exit: res.status, stdout: res.stdout, stderr: res.stderr }, null, 2));
console.log('door run returned', res.status, 'after ms', t1 - t0);
console.log((res.stdout || '').slice(0, 2000));
