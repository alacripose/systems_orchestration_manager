import { execFileSync } from 'node:child_process';
import { mkdirSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';

const root = resolve('F:/Documents/systems_orchestration_manager/lives/celandine/prose-register-0132');
const python = 'C:/Users/ala/.venv-html-to-docx/Scripts/python.exe';
const suffixes = new Set(['.py', '.mjs', '.js', '.ts', '.go', '.html', '.htm', '.json', '.md', '.txt']);
const prune = new Set(['node_modules', '.git', '.venv', 'venv', '__pycache__', 'dist', 'build', '.next', 'coverage', 'vendor', 'target', 'runlogs', '.cache', 'tmp', 'site-packages', '.mypy_cache', '.pytest_cache']);
const candidates = [];
function walk(dir) {
  const entries = readdirSync(dir, { withFileTypes: true });
  const dirs = [];
  for (const entry of entries) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) {
      if (!prune.has(entry.name.toLowerCase())) dirs.push(full);
      continue;
    }
    const dot = entry.name.lastIndexOf('.');
    const ext = dot >= 0 ? entry.name.slice(dot).toLowerCase() : '';
    if (!suffixes.has(ext)) continue;
    try {
      if (statSync(full).size > 200000) continue;
    } catch { continue; }
    candidates.push(relative(root, full).replaceAll('\\', '/'));
  }
  for (const sub of dirs) walk(sub);
}
walk(join(root, 'evidence'));
const first = candidates.slice(0, 333);
const rows = [];
let total = 0;
for (const rel of first) {
  let out;
  try {
    out = execFileSync(python, ['tools/prose_check.py', '--paths', rel], { cwd: root, encoding: 'utf8' });
  } catch (error) {
    out = error.stdout;
  }
  const report = JSON.parse(out);
  rows.push({ file: rel, findings: report.findings, sample: report.sample });
  total += report.findings;
}
mkdirSync(resolve(root, 'probes/T-BUFFY-0133/evidence'), { recursive: true });
writeFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/findings-by-record-file.json'), JSON.stringify({
  gate_pin: '77476e696bc6bdc3ec25877cd39534a2220542c2',
  gate_sha256: '14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7',
  evidence_candidates: candidates.length,
  scanned_record_files: first.length,
  findings: total,
  rows,
}, null, 2) + '\n');
writeFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/record-candidates-order.txt'), candidates.join('\n') + '\n');
for (const row of rows) if (row.findings) console.log(String(row.findings).padStart(4), row.file);
console.log('CANDIDATES', candidates.length, 'SCANNED', first.length, 'FINDINGS', total);
