import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = resolve('F:/Documents/systems_orchestration_manager/lives/celandine/prose-register-0132');
const data = JSON.parse(readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/bucket-sort.json'), 'utf8'));
const lines = [];
for (const n of [1, 2, 3, 4]) {
  const b = data.buckets[n];
  lines.push(`### Bucket ${n}: ${b.name} (${b.findings} findings, ${b.files.length} files with findings)`, '');
  lines.push('| File | Findings |', '|---|---:|');
  for (const row of b.files) lines.push(`| \`${row.file}\` | ${row.findings} |`);
  lines.push('');
  const zeros = data.zero_finding_files.filter((z) => z.bucket === n);
  if (zeros.length) {
    lines.push('Zero-finding files in this bucket: ' + zeros.map((z) => '`' + z.file + '`').join(', ') + '.', '');
  }
}
const ticketPath = resolve(root, 'tickets/T-BUFFY-0133.md');
const ticket = readFileSync(ticketPath, 'utf8');
writeFileSync(ticketPath, ticket.replace('<!-- BUCKET_LISTS -->', lines.join('\n')));
