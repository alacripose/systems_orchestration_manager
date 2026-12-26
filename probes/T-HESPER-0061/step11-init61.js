const H = require('./door61.js');
const fs = require('fs');
const cp = require('child_process');
for (const d of ['intermediate', 'home', 'home/AppData/Local', 'home/AppData/Roaming']) fs.mkdirSync(H.lane + '/' + d, { recursive: true });
const data = H.root + '/lives/hesper/tools/kiroku/data-test';
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: data,
  KIROKU_NO_UPDATE_CHECK: '1',
  TMP: H.lane + '/intermediate', TEMP: H.lane + '/intermediate', TMPDIR: H.lane + '/intermediate',
  HOME: H.lane + '/home', USERPROFILE: H.lane + '/home',
  LOCALAPPDATA: H.lane + '/home/AppData/Local', APPDATA: H.lane + '/home/AppData/Roaming'
});
H.runProgram(H.lane + '/build/kiroku.exe', 'init-61', H.T61('systems_orchestration_manager'), ['init', '--data-dir', data, '--skip-model', '--no-watcher', '--user-aliases', 'user,hesper'], null, env, H.lane);
H.doorList(data, 'list-data61-after-init', 'systems_orchestration_manager');
H.doorRead(data + '/config.toml', 'read-config61-after-init', 'systems_orchestration_manager');
const r = cp.spawnSync(H.D, ['hash', H.lane + '/build/kiroku.exe'], { encoding: 'utf8' });
console.log('lane-build-digest', (r.stdout || '').trim());
