// T-BUFFY-0043: classify branch heads for working notes and sensitive files.
// Redacted metadata only. No branch is changed.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
const ROOT = 'F:/Documents/systems_orchestration_manager';
const S = JSON.parse(readFileSync('probes/T-BUFFY-0043/scan2.json', 'utf8'));
const D = S.defaultBranch;
const git = (args) => spawnSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 512 * 1024 * 1024 });
const refsRaw = git(['for-each-ref', '--format=%(objectname)\t%(refname)', 'refs/heads', 'refs/remotes']).stdout;
const heads = new Map();
for (const line of refsRaw.split(/\r?\n/)) {
  if (!line.trim()) continue;
  const [sha, ref] = line.split('\t');
  if (!ref || ref.endsWith('/HEAD')) continue;
  const short = ref.replace(/^refs\/heads\//, '').replace(/^refs\/remotes\//, '');
  if (!heads.has(sha)) heads.set(sha, new Set());
  heads.get(sha).add(short);
}
const defaultSha = [...heads.entries()].find(([, set]) => set.has(D))?.[0];
const noteRe = /(^|\/)(?:notes?|handoff|handoffs|memory|continuity|journal|diary|scratch|worklog|working[-_]?notes|session[-_]?notes|turns|owner[-_]?turns|commons|ledger|record|records|life|private|secret[s]?|session[-_]?archive|sessions?)(\/|\.|$)|(?:NOTE|NOTES|HANDOFF|MEMORY|CONTINUITY|JOURNAL|DIARY|WORKLOG|SESSION|PRIVATE)/i;
const sensitiveRe = /(^|\/)(?:\.env(?:\.[^/]+)?|\.npmrc|\.netrc|id_rsa|id_ed25519|[^/]*\.key|[^/]*\.pem|[^/]*\.p12|[^/]*\.pfx|[^/]*\.jks|[^/]*account[^/]*|[^/]*token[^/]*|[^/]*session[^/]*|[^/]*capture[^/]*|[^/]*phone[^/]*|[^/]*password[^/]*|[^/]*cookie[^/]*)$/i;
function classify(labels) {
  const l = labels.join(' ');
  if (/^(?:origin\/)?life\//.test(l)) return 'life-notes';
  if (/^(?:origin\/)?emb\//.test(l) || /^ember\//.test(l)) return 'ember-notes';
  if (/^(?:origin\/)?wick\//.test(l)) return 'wick-work';
  if (/^(?:origin\/)?ruan\//.test(l)) return 'ruan-work';
  if (/^(?:origin\/)?sable\//.test(l)) return 'sable-work';
  if (/^(?:origin\/)?(?:hesper|nell|orla|perrin|maren|mira|tamsin|wren)\//.test(l)) return 'resident-work';
  if (l.includes(D) || /^(?:origin\/)?main(?:\s|$)/.test(l)) return 'default-main';
  if (/ve-balance-mode|lattice-office|basement-chat-publish/.test(l)) return 'feature-private';
  return 'other';
}
const out = [];
for (const [sha, set] of heads) {
  const labels = [...set].sort();
  const base = git(['merge-base', D, sha]).stdout.trim();
  const diff = git(['diff', '--name-status', base + '..' + sha]).stdout;
  const changed = diff.split(/\r?\n/).filter(Boolean).map((x) => x.split('\t')).map((p) => ({ status: p[0], path: p.slice(1).join('\t') }));
  const notePaths = changed.filter((c) => noteRe.test(c.path)).map((c) => c.path);
  const sensitivePaths = changed.filter((c) => sensitiveRe.test(c.path)).map((c) => c.path);
  const subject = git(['log', '-1', '--format=%ad %s', '--date=short', sha]).stdout.trim();
  const ahead = Number(git(['rev-list', '--count', D + '..' + sha]).stdout.trim() || 0);
  const hits = S.hits.filter((h) => h.branches.some((b) => set.has(b)));
  const kinds = {};
  for (const h of hits) kinds[h.kind] = (kinds[h.kind] || 0) + 1;
  const severityHits = hits.filter((h) => ['private-key', 'key-file', 'keystore-file', 'pem-file', 'basement-session-cookie', 'cookie-literal', 'api-key-sk', 'aws-access-key', 'github-token', 'jwt', 'secret-literal'].includes(h.kind));
  out.push({
    labels, head: sha, category: classify(labels), subject, ahead,
    filesChanged: changed.length, noteCount: notePaths.length,
    noteSamples: [...new Set(notePaths)].slice(0, 8),
    sensitiveCount: [...new Set(sensitivePaths)].length,
    sensitiveSamples: [...new Set(sensitivePaths)].slice(0, 8),
    hitCount: hits.length, kinds,
    severe: severityHits.slice(0, 12).map((h) => ({ path: h.path, line: h.line, kind: h.kind }))
  });
}
out.sort((a, b) => b.noteCount - a.noteCount || a.labels[0].localeCompare(b.labels[0]));
writeFileSync('probes/T-BUFFY-0043/branches.json', JSON.stringify({ defaultBranch: D, defaultHead: defaultSha, heads: out.length, branches: out }, null, 1));
const byCat = {};
for (const b of out) {
  const c = byCat[b.category] ||= { heads: 0, noteHeads: 0, severeHeads: 0 };
  c.heads++; if (b.noteCount > 0) c.noteHeads++; if (b.severe.length) c.severeHeads++;
}
console.log('CATEGORIES ' + JSON.stringify(byCat));
console.log('TOP_NOTES');
for (const b of out.filter((x) => x.noteCount > 0).slice(0, 40)) console.log(b.labels.join('|') + ' cat=' + b.category + ' ahead=' + b.ahead + ' changed=' + b.filesChanged + ' notes=' + b.noteCount + ' hits=' + b.hitCount + ' severe=' + b.severe.length + ' sample=' + (b.noteSamples[0] || '') + ' :: ' + b.subject);
console.log('SEVERE_BRANCHES');
for (const b of out.filter((x) => x.severe.length)) console.log(b.labels.join('|') + ' cat=' + b.category + ' severe=' + b.severe.map((h) => h.path + ':' + h.line + ':' + h.kind).join(' , '));
