const fs = require('fs');
const cp = require('child_process');
const H = require('./door60.js');
const root = H.root, lane = H.lane;
const T = H.T60('systems_orchestration_manager');
const mirror = root + '/lives/hesper/tree/probes/T-HESPER-';
const old = root + '/probes/T-HESPER-';
const exes = {
  axis: 'hesper-axis-gate.exe', corpus: 'hesper-corpus.exe', frame: 'hesper-frame.exe', observation: 'hesper-observation.exe',
  pathfinder: 'hesper-pathfinder.exe', perception: 'hesper-perception.exe', recipes: 'hesper-recipes.exe', store: 'hesper-store.exe', verbs: 'hesper-verbs.exe'
};
for (const [name, exe] of Object.entries(exes)) {
  H.doorRead(root + '/lives/hesper/build/' + exe, 'bin-' + name, 'systems_orchestration_manager');
}
fs.mkdirSync(lane + '/store-root', { recursive: true });
fs.mkdirSync(lane + '/obs-out', { recursive: true });
const runs = {
  axis: [mirror + '0042/cases.txt'],
  verbs: [old + '0046/oracle/root/src/main/resources/ensouled', old + '0046/oracle/fixtures/f1', mirror + '0046/cases.txt'],
  pathfinder: [old + '0047/manifest.tsv', mirror + '0047/cases.txt'],
  recipes: [old + '0048/data.tsv', mirror + '0048/cases.txt'],
  corpus: [old + '0049/resources-real', old + '0049', mirror + '0049/cases.txt'],
  perception: [mirror + '0050/cases.txt'],
  store: [lane + '/store-root', mirror + '0051/cases.txt'],
  observation: [lane + '/obs-out', mirror + '0052/cases.json'],
  frame: [mirror + '0055/cases.json', old + '0055/resources']
};
for (const [name, args] of Object.entries(runs)) {
  const j = H.runProgram(root + '/lives/hesper/build/' + exes[name], 'run-' + name, T, args, undefined, undefined, lane);
  fs.writeFileSync(lane + '/run-' + name + '.out', String(j.stdout || ''));
  fs.writeFileSync(lane + '/run-' + name + '.err', String(j.stderr || ''));
  console.log('RUN', name, 'exit', j.exit, 'held', j.held, 'state', j.state, 'refusal', j.refusal || '', 'stdout chars', String(j.stdout || '').length, 'stderr', String(j.stderr || '').slice(0, 100));
}
