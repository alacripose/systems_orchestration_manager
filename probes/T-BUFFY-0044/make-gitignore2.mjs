import { readFileSync, writeFileSync } from 'node:fs';
let t = readFileSync('.gitignore', 'utf8');
const eol = t.includes('\r\n') ? '\r\n' : '\n';
const lines = t.split(/\r?\n/);
if (!lines.includes('probes/build/*')) {
  const i = lines.indexOf('probes/build/');
  if (i < 0) throw new Error('probes/build/ absent');
  lines.splice(i, 1,
    'probes/build/*',
    '!/probes/build/cert.der',
    '!/probes/build/cert.pem',
    '!/probes/build/tls/',
    '/probes/build/tls/*',
    '!/probes/build/tls/cert.pem',
    '!/probes/build/tls/cert.pfx'
  );
}
if (!lines.includes('!/reports/fwca-001-a/')) {
  const i = lines.indexOf('/reports/*');
  if (i < 0) throw new Error('/reports/* absent');
  const add = [
    '!/reports/fwca-001-a/',
    '/reports/fwca-001-a/*',
    '!/reports/fwca-001-a/commit-message.txt',
    '!/reports/fwca-001-a/coverage.json',
    '!/reports/fwca-001-a/debian-kit-reproduce.txt',
    '!/reports/fwca-001-a/family-project-audit-check.txt',
    '!/reports/fwca-001-a/mcp-stream-transcript.jsonl',
    '!/reports/fwca-001-a/PROBE-REGISTER.md',
    '!/reports/fwca-001-a/README.md',
    '!/reports/fwca-001-a/recovery-commit.txt',
    '!/reports/fwca-001-a/root-inventory.tsv',
    '!/reports/fwca-001-a/state-commit.txt'
  ];
  lines.splice(i + 1, 0, ...add);
}
writeFileSync('.gitignore', lines.join(eol));
if (!t.endsWith(eol) && !lines.join(eol).endsWith(eol)) writeFileSync('.gitignore', lines.join(eol) + eol);
writeFileSync('probes/T-BUFFY-0044/gitignore-draft2', readFileSync('.gitignore'));
