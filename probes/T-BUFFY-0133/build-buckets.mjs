import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = resolve('F:/Documents/systems_orchestration_manager/lives/celandine/prose-register-0132');
const prose = JSON.parse(readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/findings-by-file.json'), 'utf8'));
const record = JSON.parse(readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/findings-by-record-file.json'), 'utf8'));
const buckets = {
  1: { name: 'Family prose a reader is meant to read', files: [], findings: 0 },
  2: { name: 'Record and log material', files: [], findings: 0 },
  3: { name: 'Generated or pinned output', files: [], findings: 0 },
  4: { name: 'Prose that is not ours', files: [], findings: 0 },
};
function bucketFor(file) {
  if (file.startsWith('evidence/')) return 2;
  if (file.startsWith('devkit/') || file === 'AGENTS.md' || file === 'AGENTS-INDEX.md') return 3;
  if (file === 'docs/notes.txt' || file === 'docs/httpshuggingface.coappledStreamer.txt') return 4;
  return 1;
}
const zeros = [];
for (const row of [...prose.rows, ...record.rows]) {
  const n = bucketFor(row.file);
  if (row.findings > 0) {
    buckets[n].files.push({ file: row.file, findings: row.findings });
    buckets[n].findings += row.findings;
  } else {
    zeros.push({ file: row.file, bucket: n });
  }
}
for (const n of [1, 2, 3, 4]) buckets[n].files.sort((a, b) => a.file.localeCompare(b.file));
const total = [1, 2, 3, 4].reduce((sum, n) => sum + buckets[n].findings, 0);
const out = {
  gate_pin: prose.gate_pin,
  gate_sha256: prose.gate_sha256,
  total_findings: total,
  prose_files_with_findings: 1646,
  record_files_with_findings: 694,
  buckets,
  zero_finding_files: zeros,
};
writeFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/bucket-sort.json'), JSON.stringify(out, null, 2) + '\n');
for (const n of [1, 2, 3, 4]) console.log(n, buckets[n].findings, buckets[n].files.length);
console.log('TOTAL', total, 'ZERO_FILES', zeros.length);
