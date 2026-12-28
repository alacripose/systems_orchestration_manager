import { readFileSync, writeFileSync } from 'node:fs';
const p = '.githooks/pre-commit';
const raw = readFileSync(p, 'utf8');
const eol = raw.includes('\r\n') ? '\r\n' : '\n';
const lines = raw.split(/\r?\n/);
let changed = false;
for (let i = 0; i < lines.length; i++) {
  if (lines[i].includes('prose=$(printf')) {
    lines[i] = '  prose=$(printf \'%s\\n\' "$staged" | grep -E \'\\.(md|txt|html?)$\' | grep -v -E \'(^|/)contract/references/gist-llm-ui-smells\\.html$\' || true)';
    changed = true;
    break;
  }
}
if (!changed) throw new Error('prose line not found');
// remove any duplicate comment we added on the earlier bad pass
const out = [];
for (let i = 0; i < lines.length; i++) {
  if (lines[i].includes('Third-party UI smells reference HTML') && out.some((l) => l.includes('Third-party UI smells reference HTML'))) continue;
  out.push(lines[i]);
}
writeFileSync('probes/T-BUFFY-0044/precommit-draft', out.join(eol));
