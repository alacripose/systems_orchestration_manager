const fs = require('fs');
const cp = require('child_process');
const H = require('./door.js');
const root = H.root, lane = H.lane;
const exe = root + '/lives/hesper/build/hesper-observation.exe';
const base = lane + '/port-out';
fs.rmSync(base, { recursive: true, force: true });
fs.mkdirSync(base, { recursive: true });
const j = H.runProgram(exe, 'port-run', H.T52(), [base, lane + '/cases.json']);
console.log('port exit', j.exit, 'held', j.held, String(j.stdout || '').slice(0, 300), String(j.stderr || '').slice(0, 500));
if (j.exit !== 0) process.exit(1);
const rows = String(j.stdout || '');
fs.writeFileSync(lane + '/port-cases.out', rows);
const oRows = fs.readFileSync(lane + '/oracle-out/oracle-rows.txt', 'utf8');
const cases = JSON.parse(fs.readFileSync(lane + '/cases.json', 'utf8'));
const oLines = oRows.split('\n'), pLines = rows.split('\n');
const rowCmp = [];
for (let i = 0; i < cases.length; i++) {
  const c = cases[i];
  rowCmp.push({ id: c.id, kind: c.kind, oracle: oLines[i], port: pLines[i], exact: oLines[i] === pLines[i] });
}
let files = 0, exact = 0; const fcmp = [];
for (const c of cases) {
  const o = lane + '/oracle-out/' + c.id + '/' + c.directory + '/' + c.name + '.client.jsonl';
  const p = lane + '/port-out/' + c.id + '/' + c.directory + '/' + c.name + '.client.jsonl';
  const oe = fs.existsSync(o), pe = fs.existsSync(p);
  files++;
  let eq = false, ob = 0, pb = 0;
  if (oe && pe) { const a = fs.readFileSync(o), b = fs.readFileSync(p); ob = a.length; pb = b.length; eq = a.equals(b); }
  if (eq) exact++;
  fcmp.push({ id: c.id, oracle_exists: oe, port_exists: pe, oracle_bytes: ob, port_bytes: pb, exact: eq, file: c.name + '.client.jsonl', type: c.kind });
}
const summary = { cases: cases.length, rows: rowCmp.length, rows_exact: rowCmp.filter(r => r.exact).length,
  real_R: cases.filter(c => c.kind === 'R').length, edge_F: cases.filter(c => c.kind === 'F').length, refusal_B: cases.filter(c => c.kind === 'B').length,
  real_R_exact: rowCmp.filter(r => r.kind === 'R' && r.exact).length, edge_F_exact: rowCmp.filter(r => r.kind === 'F' && r.exact).length, refusal_B_exact: rowCmp.filter(r => r.kind === 'B' && r.exact).length,
  files_compared: files, files_exact: exact, rows_detail: rowCmp, files_detail: fcmp };
fs.writeFileSync(lane + '/compare-cases.json', JSON.stringify(summary, null, 2));
console.log('rows', summary.rows, 'exact', summary.rows_exact, 'R', summary.real_R_exact + '/' + summary.real_R, 'F', summary.edge_F_exact + '/' + summary.edge_F, 'B', summary.refusal_B_exact + '/' + summary.refusal_B, 'files', exact + '/' + files);
for (const f of fcmp.filter(x => !x.exact)) console.log('DIFF FILE', f.id, f.oracle_bytes, f.port_bytes, f.oracle_exists, f.port_exists);
for (const r of rowCmp.filter(x => !x.exact)) console.log('DIFF ROW', r.id, '\nO:', r.oracle, '\nP:', r.port);
