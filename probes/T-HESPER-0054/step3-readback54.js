const fs = require('fs');
const cp = require('child_process');
const H = require('./door54.js');
const lane = H.lane;
const T = H.T54('systems_orchestration_manager');
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: lane + '/data', TMP: lane + '/intermediate', TEMP: lane + '/intermediate', TMPDIR: lane + '/intermediate',
  KIROKU_NO_UPDATE_CHECK: '1', HOME: lane + '/home', USERPROFILE: lane + '/home',
  LOCALAPPDATA: lane + '/home/AppData/Local', APPDATA: lane + '/home/AppData/Roaming'
});
const exe = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053/build/kiroku.exe';
const cmds = [
  ['search-hesper-private-54', ['search', 'sealed-otter-054', '--data-dir', lane + '/data', '--mode', 'fts', '--agent', 'hesper', '--limit', '5']],
  ['search-marlowe-private-54', ['search', 'sealed-otter-054', '--data-dir', lane + '/data', '--mode', 'fts', '--agent', 'marlowe', '--limit', '5']],
  ['boot-hesper-54', ['boot', '--data-dir', lane + '/data', '--agent', 'hesper']],
  ['boot-marlowe-54', ['boot', '--data-dir', lane + '/data', '--agent', 'marlowe', '--format', 'json']]
];
const log = [];
for (const [name, args] of cmds) {
  const j = H.runProgram(exe, name, T, args, undefined, env);
  log.push({ name, exit: j.exit, held: j.held, refusal: j.refusal, stdout: (j.stdout || '').slice(0, 1800) });
}
fs.writeFileSync(lane + '/daemon-cli-readback-54.json', JSON.stringify(log, null, 2));
const two = JSON.parse(fs.readFileSync(lane + '/daemon-two-clients-log.json', 'utf8'));
const mboot = two.log.find(x => x.who === 'marlowe' && x.tool === 'kiroku_boot');
const hboot = two.log.find(x => x.who === 'hesper' && x.tool === 'kiroku_boot');
const mtl = two.log.find(x => x.who === 'marlowe' && x.tool === 'kiroku_timeline');
fs.writeFileSync(lane + '/daemon-privacy-check-54.json', JSON.stringify({
  marlowe_boot_contains_private_token: /sealed-otter-054/.test(mboot.text),
  marlowe_boot_contains_private_id: /b53661/.test(mboot.text),
  marlowe_timeline_contains_private_token: /sealed-otter-054/.test(mtl.text),
  marlowe_timeline_contains_private_id: /b53661/.test(mtl.text),
  hesper_boot_contains_private_token: /sealed-otter-054/.test(hboot.text),
  hesper_boot_contains_private_id: /b53661/.test(hboot.text),
  marlowe_search_private_count_line: (two.log.find(x => x.who === 'marlowe' && x.tool === 'kiroku_search' && /sealed-otter-054/.test(x.args.query)) || {}).text
}, null, 2));
console.log('privacy check', fs.readFileSync(lane + '/daemon-privacy-check-54.json', 'utf8').slice(0, 900));
