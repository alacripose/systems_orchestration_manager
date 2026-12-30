const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0063';
const exe = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe';
const data = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live';
for (const d of ['envhome', 'envhome/AppData/Local', 'envhome/AppData/Roaming', 'envlocal', 'envscratch']) fs.mkdirSync(lane + '/' + d, { recursive: true });
const isolation = {
  HOME: lane + '/envhome', USERPROFILE: lane + '/envhome',
  LOCALAPPDATA: lane + '/envhome/AppData/Local', APPDATA: lane + '/envhome/AppData/Roaming',
  TMP: lane + '/envscratch', TEMP: lane + '/envscratch', TMPDIR: lane + '/envscratch'
};
const env = Object.assign({}, process.env, isolation, { KIROKU_DATA_DIR: data, KIROKU_AGENT_ID: 'hesper', KIROKU_BRIEF_BUDGET: '8192' });
const args = ['init', '--data-dir', data, '--skip-model', '--no-watcher', '--user-aliases', 'user,hesper'];
const started = new Date().toISOString();
const r = cp.spawnSync(exe, args, { cwd: lane, env, encoding: 'utf8', timeout: 60000, maxBuffer: 16 * 1024 * 1024 });
const rec = { method: 'lane node spawnSync of exact installed kiroku.exe (absolute path from live settings) with init args and config env; FTS-only --skip-model --no-watcher --user-aliases user,hesper', exe, args, env_values_from_settings: { KIROKU_DATA_DIR: data, KIROKU_AGENT_ID: 'hesper', KIROKU_BRIEF_BUDGET: '8192' }, isolation_env: isolation, started_utc: started, finished_utc: new Date().toISOString(), exit: r.status, signal: r.signal, stdout: r.stdout || '', stderr: r.stderr || '' };
fs.writeFileSync(lane + '/init-live63-result.json', JSON.stringify(rec, null, 2));
console.log(JSON.stringify(rec, null, 2));
if (r.status !== 0) process.exit(1);
