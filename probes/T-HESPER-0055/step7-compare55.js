const fs = require('fs');
const cp = require('child_process');
const H = require('./door55.js');
const lane = H.lane;
const exe = 'F:/Documents/systems_orchestration_manager/lives/hesper/build/hesper-frame.exe';
const cases = JSON.parse(fs.readFileSync(lane + '/cases.json', 'utf8'));
const j = H.runProgram(exe, 'port-run', H.T55(), [lane + '/cases.json', lane + '/resources']);
fs.writeFileSync(lane + '/port-rows.txt', String(j.stdout || ''));
console.log('port exit', j.exit, 'held', j.held, 'stderr', String(j.stderr || '').slice(0, 1000));
const oRows = fs.readFileSync(lane + '/oracle-rows.txt', 'utf8').replace(/\n$/, '').split('\n');
const pRows = String(j.stdout || '').replace(/\n$/, '').split('\n');
const rows = [];
for (let i = 0; i < cases.length; i++) {
  rows.push({ id: cases[i].id, kind: cases[i].kind, op: cases[i].op, lib: cases[i].lib, exact: oRows[i] === pRows[i], oracle: oRows[i], port: pRows[i] });
}
const diffs = rows.filter(r => !r.exact);
const summary = { cases: cases.length, rows: rows.length, rows_exact: rows.length - diffs.length,
  real_R: cases.filter(c => c.kind === 'R').length, edge_F: cases.filter(c => c.kind === 'F').length, refusal_B: cases.filter(c => c.kind === 'B' || c.kind === 'B').length,
  oracle_lines: oRows.length, port_lines: pRows.length, diffs: diffs.length, exit: j.exit, held: j.held };
fs.writeFileSync(lane + '/compare-cases.json', JSON.stringify({ summary, rows }, null, 2));
console.log(JSON.stringify(summary));
if (diffs.length) { for (const d of diffs.slice(0, 15)) console.log('DIFF', d.id, '\n O:', d.oracle, '\n P:', d.port); }
