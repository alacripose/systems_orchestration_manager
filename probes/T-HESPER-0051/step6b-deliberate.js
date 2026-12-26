const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const lane = H.lane;
const exe = H.root + '/lives/hesper/build/hesper-store.exe';

// deliberate break: change f1 NOW timestamp in the cases input; status lines stay OK,
// the written journal file must differ from oracle expectation by the timestamp byte.
let cases = fs.readFileSync(lane + '/cases.txt', 'utf8');
cases = cases.replace('CASE f1|F\nNAME Fresh\nNOW 2026-12-26T00:00:00.000Z', 'CASE f1|F\nNAME Fresh\nNOW 2026-12-26T00:00:01.000Z');
fs.writeFileSync(lane + '/deliberate-diff-cases.txt', cases, 'utf8');
// fresh copy of fixtures as port-delib-root
fs.rmSync(lane + '/port-delib-root', { recursive: true, force: true });
fs.cpSync(lane + '/fixtures/cases', lane + '/port-delib-root', { recursive: true });

const j = H.runProgram(exe, 'port-deliberate', H.T51(), [lane + '/port-delib-root', lane + '/deliberate-diff-cases.txt'], undefined, undefined, lane);
const out = j.stdout || '';
fs.writeFileSync(lane + '/port-deliberate.out', out, 'utf8');
console.log('port deliberate exit', j.exit, 'held', j.held, 'bytes', Buffer.byteLength(out), 'digest', H.hash(lane + '/port-deliberate.out'));

const expected = fs.readFileSync(lane + '/oracle-results/f1/run/residents/fresh/journal.jsonl', 'utf8').split('\n')[0];
const got = fs.readFileSync(lane + '/port-delib-root/f1/run/residents/fresh/journal.jsonl', 'utf8').split('\n')[0];
const expOut = fs.readFileSync(lane + '/oracle-cases.out', 'utf8').split('\n');
const delOut = out.split('\n');
const rowDiffs = [];
for (let i = 0; i < Math.max(expOut.length, delOut.length); i++) if (expOut[i] !== delOut[i]) rowDiffs.push({ row: i + 1, expected: expOut[i], got: delOut[i] });
let filesDiff = 0;
for (const id of fs.readdirSync(lane + '/oracle-results')) {
  const a = lane + '/oracle-results/' + id + '/run';
  const b = lane + '/port-delib-root/' + id + '/run';
  const walk = (dir, base, acc) => { if (!fs.existsSync(dir)) return acc; for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const p = dir + '/' + e.name; const rel = base ? base + '/' + e.name : e.name; if (e.isDirectory()) walk(p, rel, acc); else acc.push(rel); } return acc; };
  const A = walk(a, '', []), B = walk(b, '', []);
  for (const n of new Set([...A, ...B])) { const fa = a + '/' + n, fb = b + '/' + n; if (!fs.existsSync(fa) || !fs.existsSync(fb) || !fs.readFileSync(fa).equals(fs.readFileSync(fb))) filesDiff++; }
}
const rec = { label: 'deliberate', change: 'f1 NOW timestamp 2026-12-26T00:00:00.000Z -> 2026-12-26T00:00:01.000Z', status_row_diffs: rowDiffs, files_diff: filesDiff, expected_first_journal_line: expected, got_first_journal_line: got, expected_matches: expected === got };
fs.writeFileSync(lane + '/deliberate-deliberate-vs-oracle.json', JSON.stringify(rec, null, 2));
console.log('deliberate expected journal:', expected); console.log('deliberate got journal     :', got);
console.log('deliberate status row diffs', rowDiffs.length, 'files diff', filesDiff);
