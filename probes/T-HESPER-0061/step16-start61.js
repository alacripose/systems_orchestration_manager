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
const ms0 = Date.now();
const args = ['run', '--program', H.lane + '/build/kiroku.exe', '--ticket', H.T61('systems_orchestration_manager'), '--timeout-ms', '20000', '--', 'daemon', '--data-dir', data, '--http', '127.0.0.1:47731'];
const res = H.runDoor(args, undefined, H.lane, env);
const ms1 = Date.now();
const out = { command: 'devkit-example ' + args.join(' '), started_utc: t0.toISOString(), returned_utc: new Date().toISOString(), elapsed_ms: ms1 - ms0, exit: res.status, stdout: res.stdout, stderr: res.stderr };
fs.writeFileSync(H.lane + '/start-daemon61.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2).slice(0, 3000));
