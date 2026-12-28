import { readFileSync, writeFileSync } from 'node:fs';
let t = readFileSync('.gitignore', 'utf8');
const marker = '!/reports/2026-12-28-som-public-cleanup.md';
if (!t.includes(marker)) {
  const needle = '!/reports/2026-12-28-som-public-scan-branches.tsv';
  const i = t.indexOf(needle);
  const eol = t.includes('\r\n') ? '\r\n' : '\n';
  if (i < 0) throw new Error('needle absent');
  const after = t.indexOf('\n', i) + 1;
  const add = '!/reports/2026-12-28-som-public-cleanup.md' + eol + '!/reports/2026-12-28-som-public-cleanup-blockers.tsv' + eol;
  t = t.slice(0, after) + add + t.slice(after);
}
writeFileSync('probes/T-BUFFY-0044/gitignore-draft', t);
