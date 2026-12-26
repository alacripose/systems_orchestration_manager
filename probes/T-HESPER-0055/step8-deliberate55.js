const fs = require('fs');
const cp = require('child_process');
const H = require('./door55.js');
const lane = H.lane;
const cases = JSON.parse(fs.readFileSync(lane + '/cases.json', 'utf8'));
const broken = JSON.parse(JSON.stringify(cases));
const target = broken.find(c => c.id === 'r01');
target.utterance = 'you must execute 3 tasks';
fs.writeFileSync(lane + '/deliberate-cases.json', JSON.stringify(broken, null, 2));
const exe = 'F:/Documents/systems_orchestration_manager/lives/hesper/build/hesper-frame.exe';
const j = H.runProgram(exe, 'port-deliberate', H.T55(), [lane + '/deliberate-cases.json', lane + '/resources']);
const pRows = String(j.stdout || '').replace(/\n$/, '').split('\n');
const oRows = fs.readFileSync(lane + '/oracle-rows.txt', 'utf8').replace(/\n$/, '').split('\n');
const diffs = [];
for (let i = 0; i < cases.length; i++) {
  if (oRows[i] !== pRows[i]) diffs.push({ id: cases[i].id, expected: oRows[i], got: pRows[i] });
}
const exp = JSON.parse(oRows[0].split('\t')[3]);
const got = JSON.parse(pRows[0].split('\t')[3]);
const rec = {
  changed_case: 'r01', field: 'utterance', before: 'you must execute 2 tasks', after: 'you must execute 3 tasks',
  expected_objectCount: exp.objectCount, got_objectCount: got.objectCount,
  expected_line: oRows[0], got_line: pRows[0],
  diff_count: diffs.length, diff_ids: diffs.map(d => d.id),
  all_other_rows_unchanged: diffs.length === 1 && diffs[0].id === 'r01',
  receipt_exit: j.exit, receipt_held: j.held
};
fs.writeFileSync(lane + '/deliberate-deliberate-vs-oracle.json', JSON.stringify(rec, null, 2));
console.log(JSON.stringify({ exit: j.exit, expected_objectCount: exp.objectCount, got_objectCount: got.objectCount, diff_count: diffs.length, diff_ids: rec.diff_ids, all_other_rows_unchanged: rec.all_other_rows_unchanged }));
