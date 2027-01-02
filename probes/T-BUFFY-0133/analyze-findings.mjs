import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = resolve('F:/Documents/systems_orchestration_manager/lives/celandine/prose-register-0132');
const python = 'C:/Users/ala/.venv-html-to-docx/Scripts/python.exe';
const tracked = execFileSync('git', ['-C', root, 'ls-files', '-z']).toString('utf8').split('\x00').filter(Boolean);
const prose = tracked
  .filter((p) => p === 'README.md' || p === 'AGENTS.md' || p === 'AGENTS-INDEX.md' || p.startsWith('devkit/') || p.startsWith('docs/'))
  .filter((p) => /\.(md|txt|html?|pins\.json)$/i.test(p))
  .sort();

const rows = [];
let total = 0;
for (const rel of prose) {
  let out;
  try {
    out = execFileSync(python, ['tools/prose_check.py', '--paths', rel], { cwd: root, encoding: 'utf8' });
  } catch (error) {
    out = error.stdout;
  }
  const report = JSON.parse(out);
  rows.push({ file: rel, findings: report.findings, prose_strings: report.prose_strings, sample: report.sample });
  total += report.findings;
}

mkdirSync(resolve(root, 'probes/T-BUFFY-0133/evidence'), { recursive: true });
const body = {
  gate_pin: '77476e696bc6bdc3ec25877cd39534a2220542c2',
  gate_sha256: '14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7',
  files: rows.length,
  findings: total,
  rows,
};
writeFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/findings-by-file.json'), JSON.stringify(body, null, 2) + '\n');
for (const row of rows) console.log(String(row.findings).padStart(5), String(row.prose_strings).padStart(5), row.file);
console.log('FILES', rows.length, 'FINDINGS', total);
