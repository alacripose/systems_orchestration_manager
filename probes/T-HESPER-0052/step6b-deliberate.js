const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const root = H.root, lane = H.lane;
const cases = JSON.parse(fs.readFileSync(lane + '/cases.json', 'utf8'));
const broken = JSON.parse(JSON.stringify(cases));
broken.find(c => c.id === 'r1').now = '2026-12-26T00:00:01.000Z';
fs.writeFileSync(lane + '/deliberate-cases.json', JSON.stringify(broken, null, 2));
const base = lane + '/deliberate-out';
fs.rmSync(base, { recursive: true, force: true });
fs.mkdirSync(base, { recursive: true });
const exe = root + '/lives/hesper/build/hesper-observation.exe';
const j = H.runProgram(exe, 'port-deliberate', H.T52(), [base, lane + '/deliberate-cases.json']);
fs.writeFileSync(lane + '/port-deliberate.out', String(j.stdout || ''));
const r1 = broken.find(c => c.id === 'r1');
const pfile = base + '/' + r1.id + '/' + r1.directory + '/' + r1.name + '.client.jsonl';
const ofile = lane + '/oracle-out/' + r1.id + '/' + r1.directory + '/' + r1.name + '.client.jsonl';
const exp = JSON.parse(fs.readFileSync(ofile, 'utf8').split('\n')[0]);
const got = JSON.parse(fs.readFileSync(pfile, 'utf8').split('\n')[0]);
const diffCount = fs.readFileSync(ofile, 'utf8') === fs.readFileSync(pfile, 'utf8') ? 0 : 1;
const rec = {
  changed_case: 'r1', field: 'now', before: '2026-12-26T00:00:00.000Z', after: '2026-12-26T00:00:01.000Z',
  expected_first_journal_line: JSON.stringify(exp), got_first_journal_line: JSON.stringify(got),
  expected_at: exp.at, got_at: got.at, journal_file_diff_caught: diffCount,
  status_rows_unchanged: String(j.stdout || '') === fs.readFileSync(lane + '/port-cases.out', 'utf8'),
  oracle_file: 'oracle-out/r1/residents/ash/ash.client.jsonl', port_file: 'deliberate-out/r1/residents/ash/ash.client.jsonl',
  receipt_exit: j.exit
};
fs.writeFileSync(lane + '/deliberate-deliberate-vs-oracle.json', JSON.stringify(rec, null, 2));
console.log('deliberate exit', j.exit, 'expected', rec.expected_at, 'got', rec.got_at, 'file diff', rec.journal_file_diff_caught, 'rows unchanged', rec.status_rows_unchanged);
