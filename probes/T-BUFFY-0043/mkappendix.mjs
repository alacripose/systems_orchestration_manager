// T-BUFFY-0043: build redacted appendix TSVs for reports/. No secret values are included.
import { readFileSync, writeFileSync } from 'node:fs';
const S = JSON.parse(readFileSync('probes/T-BUFFY-0043/scan2.json', 'utf8'));
const B = JSON.parse(readFileSync('probes/T-BUFFY-0043/branches.json', 'utf8'));
const D = S.defaultBranch;
const knownSourceExcerpt = new Set([
  'evidence/authority/T-RUAN-0115/act-read-t115.json',
  'probes/T-HESPER-0053/devkit-act.json',
  'probes/T-HESPER-0053/read-devkit-act.json',
  'probes/T-RUAN-0116/evidence/act-read-t116.json',
  'probes/T-SABLE-0052/act-rs-read.json'
]);
function classify(h) {
  if (h.kind === 'env-secret-static' || h.kind === 'secret-literal' || h.kind === 'personal-address') return 'cleared-false-positive';
  if (h.kind === 'private-key' && knownSourceExcerpt.has(h.path)) return 'cleared-source-excerpt';
  if (h.kind === 'basement-session-cookie' || h.kind === 'cookie-literal') return 'active-critical';
  if (h.kind === 'key-file' || (h.kind === 'private-key' && h.path.endsWith('dev.key'))) return 'active-critical';
  if (h.kind === 'keystore-file' || h.kind === 'pem-file') return 'review-key-container';
  if (h.kind === 'jwt') return 'review-signed-url';
  if (h.kind === 'personal-email' || h.kind === 'local-user-path' || h.kind === 'private-ip') return 'active-personal-data';
  if (h.kind === 'session-identifier') return 'active-private-session-id';
  return 'review';
}
const rows = ['kind\tstatus\tpath\tline\tdefault_branch\tbranch_ref_count\tbranches'];
for (const h of S.hits) {
  const st = classify(h);
  const branches = h.branches.length <= 12 ? h.branches.join(',') : h.branches.slice(0, 6).join(',') + '...(+' + (h.branches.length - 6) + ')';
  rows.push([h.kind, st, h.path, h.line, h.branches.includes(D) ? 'yes' : 'no', h.branches.length, branches].join('\t'));
}
writeFileSync('probes/T-BUFFY-0043/out-hits.tsv', rows.join('\n') + '\n');

const brows = ['labels\thead\tcategory\trecommendation\tnote_files\tfiles_changed\thits\tsevere\tnote_samples\tsubject'];
for (const b of B.branches) {
  let rec = 'review';
  if (b.category === 'default-main' && b.labels.includes(D)) rec = 'keep-public-after-removals-and-history-clean';
  else if (b.category === 'default-main') rec = 'archive-or-private-facing';
  else if (b.category === 'life-notes' || b.category === 'ember-notes' || b.category === 'ruan-work' || b.category === 'sable-work' || b.category === 'wick-work' || b.category === 'resident-work' || b.category === 'feature-private') rec = 'archive-or-private-facing';
  else if (b.noteCount > 0) rec = 'archive-or-private-facing';
  const sev = b.severe.filter((h) => ['private-key', 'key-file', 'keystore-file', 'pem-file', 'basement-session-cookie', 'cookie-literal'].includes(h.kind)).map((h) => h.path + ':' + h.line + ':' + h.kind).join(' , ');
  brows.push([b.labels.join(','), b.head, b.category, rec, b.noteCount, b.filesChanged, b.hitCount, sev, (b.noteSamples || []).slice(0, 4).join(','), b.subject].map((x) => String(x).replace(/\t/g, ' ')).join('\t'));
}
writeFileSync('probes/T-BUFFY-0043/out-branches.tsv', brows.join('\n') + '\n');
console.log('hits_rows=' + (rows.length - 1) + ' branch_rows=' + (brows.length - 1));
const counts = {};
for (const h of S.hits) { const st = classify(h); counts[st] = (counts[st] || 0) + 1; }
console.log('STATUS ' + JSON.stringify(counts));
