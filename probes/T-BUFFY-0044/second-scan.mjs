// Second scan after cleanup: checks the named files and signed URL tokens at the cleanup head,
// every local/remote head, and reachable history paths. Redacted metadata only.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const out = { at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), cleanupHead: '', cleanupHeadClean: false, namedPaths: {}, remote: {}, history: {}, noteBranches: {} };
const named = {
  cookie: ['probes/T-BUFFY-0039/commons/proof-debian-commons.json'],
  key: ['runlogs/publish/devkit-example/world/state/dev.key'],
  cert: ['probes/build/tls/cert.pfx', 'probes/build/cert.pem', 'probes/build/tls/cert.pem', 'probes/build/cert.der'],
  gist: ['projects/basement-chat/contract/references/gist-llm-ui-smells.html', 'contract/references/gist-llm-ui-smells.html'],
  oldReports: [
    'reports/fwca-001-a/commit-message.txt', 'reports/fwca-001-a/coverage.json', 'reports/fwca-001-a/debian-kit-reproduce.txt',
    'reports/fwca-001-a/family-project-audit-check.txt', 'reports/fwca-001-a/mcp-stream-transcript.jsonl', 'reports/fwca-001-a/PROBE-REGISTER.md',
    'reports/fwca-001-a/README.md', 'reports/fwca-001-a/recovery-commit.txt', 'reports/fwca-001-a/root-inventory.tsv', 'reports/fwca-001-a/state-commit.txt'
  ]
};
const allPaths = Object.values(named).flat();

function git(args) {
  const r = spawnSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  return { status: r.status, stdout: String(r.stdout || ''), stderr: String(r.stderr || '') };
}
function treeOf(rev) {
  const r = git(['ls-tree', '-r', '--name-only', rev]);
  return new Set(r.stdout.split(/\r?\n/).filter(Boolean));
}
function jwtCount(rev, path) {
  const r = spawnSync('git', ['show', rev + ':' + path], { cwd: ROOT, encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
  const s = String(r.stdout || '');
  return (s.match(/[?&]jwt=/g) || []).length;
}
const cache = new Map();
function scanRev(rev) {
  if (cache.has(rev)) return cache.get(rev);
  const tree = treeOf(rev);
  const res = { present: {}, jwt: {}, dirty: false };
  const presentList = [];
  for (const [k, paths] of Object.entries(named)) {
    const hit = paths.filter((p) => tree.has(p));
    res.present[k] = hit;
    if (hit.length) presentList.push(...hit);
    if (k !== 'gist' && hit.length) res.dirty = true;
  }
  for (const p of named.gist) {
    if (tree.has(p)) {
      const n = jwtCount(rev, p);
      res.jwt[p] = n;
      if (n > 0) res.dirty = true;
    }
  }
  res.presentList = presentList;
  cache.set(rev, res);
  return res;
}

const head = git(['rev-parse', 'HEAD']).stdout.trim();
out.cleanupHead = head;
const local = scanRev(head);
out.namedPaths = {
  cleanupHead: head,
  present: local.present,
  jwtCounts: local.jwt,
  oldReportPathsPresent: local.present.oldReports.length,
  cleanOnNamedItems: !local.dirty
};
out.cleanupHeadClean = !local.dirty;

// Local and remote heads (deduplicated by SHA for content checks, kept per ref).
const refs = [];
for (const line of git(['for-each-ref', '--format=%(refname)\t%(objectname)', 'refs/heads', 'refs/remotes/origin']).stdout.split(/\r?\n/).filter(Boolean)) {
  const [ref, sha] = line.split('\t');
  refs.push({ ref, sha });
}
const remoteLive = git(['ls-remote', '--heads', 'origin']).stdout.split(/\r?\n/).filter(Boolean).map((line) => {
  const [sha, ref] = line.split(/\t/);
  return { ref, name: String(ref || '').replace('refs/heads/', ''), sha };
});
const remoteDirty = { total: remoteLive.length, scanMissingObjects: 0, clean: 0, dirty: 0, withCookie: [], withKey: [], withCert: 0, withJwt: [], withOldReports: [] };
for (const r of remoteLive) {
  const track = git(['rev-parse', '--verify', 'refs/remotes/origin/' + r.name]).stdout.trim();
  const sha = track || r.sha;
  const exists = spawnSync('git', ['cat-file', '-e', sha + '^{commit}'], { cwd: ROOT, encoding: 'utf8' }).status === 0;
  if (!exists) { remoteDirty.scanMissingObjects++; continue; }
  const s = scanRev(sha);
  if (!s.dirty) { remoteDirty.clean++; continue; }
  remoteDirty.dirty++;
  if (s.present.cookie.length) remoteDirty.withCookie.push(r.name);
  if (s.present.key.length) remoteDirty.withKey.push(r.name);
  if (s.present.cert.length) remoteDirty.withCert++;
  if (Object.values(s.jwt).some((n) => n > 0)) remoteDirty.withJwt.push(r.name);
  if (s.present.oldReports.length) remoteDirty.withOldReports.push(r.name);
}
remoteDirty.withCookie.sort(); remoteDirty.withKey.sort(); remoteDirty.withJwt.sort(); remoteDirty.withOldReports.sort();
out.remote = remoteDirty;

// Local branches carrying named items (some are not pushed to origin).
const localDirty = { total: 0, withCookie: [], withKey: [], withCert: 0, withJwt: 0, withOldReports: 0 };
for (const r of refs.filter((x) => x.ref.startsWith('refs/heads/'))) {
  localDirty.total++;
  const s = scanRev(r.sha);
  const name = r.ref.replace('refs/heads/', '');
  if (s.present.cookie.length) localDirty.withCookie.push(name);
  if (s.present.key.length) localDirty.withKey.push(name);
  if (s.present.cert.length) localDirty.withCert++;
  if (Object.values(s.jwt).some((n) => n > 0)) localDirty.withJwt++;
  if (s.present.oldReports.length) localDirty.withOldReports++;
}
localDirty.withCookie.sort(); localDirty.withKey.sort();
out.local = localDirty;

// Reachable history still carrying named paths.
const hist = {};
const histCleanup = {};
for (const p of allPaths) {
  const c = git(['rev-list', '--all', '--', p]).stdout.split(/\r?\n/).filter(Boolean).length;
  const h = git(['rev-list', 'HEAD', '--', p]).stdout.split(/\r?\n/).filter(Boolean).length;
  if (c) hist[p] = c;
  if (h) histCleanup[p] = h;
}
out.history = {
  allRefsCommitsWithNamedPaths: Object.keys(hist).length,
  namedPathCommitCounts: hist,
  cleanupBranchHistoryCommitsWithNamedPaths: Object.keys(histCleanup).length,
  cleanupBranchHistory: histCleanup
};

// Note branches from the 0043 branch index.
const btsv = readFileSync('reports/2026-12-28-som-public-scan-branches.tsv', 'utf8').split(/\r?\n/).filter(Boolean);
const bheader = btsv.shift().split('\t');
const idx = Object.fromEntries(bheader.map((h, i) => [h, i]));
const noteRows = [];
const catCounts = {};
for (const line of btsv) {
  const c = line.split('\t');
  const labels = c[idx.labels] || '';
  const category = c[idx.category] || '';
  const rec = c[idx.recommendation] || '';
  const nf = Number(c[idx.note_files] || 0);
  if (nf > 0 && /archive/i.test(rec)) {
    noteRows.push({ labels, category, recommendation: rec, note_files: nf, severe: c[idx.severe] || '' });
    catCounts[category] = (catCounts[category] || 0) + 1;
  }
}
out.noteBranches = { count: noteRows.length, categoryCounts: catCounts };
writeFileSync('probes/T-BUFFY-0044/second-scan.json', JSON.stringify(out, null, 2) + '\n');
writeFileSync('probes/T-BUFFY-0044/note-branches.tsv', 'labels\tcategory\trecommendation\tnote_files\tsevere\n' + noteRows.map((r) => [r.labels, r.category, r.recommendation, r.note_files, r.severe].join('\t')).join('\n') + '\n');
// Blocker rows for the report appendix.
const blockers = [];
const add = (item, branchOrPath, detail) => blockers.push([item, branchOrPath, detail].join('\t'));
for (const b of remoteDirty.withCookie) add('basement-cookie-proof', 'origin/' + b, 'probes/T-BUFFY-0039/commons/proof-debian-commons.json');
for (const b of remoteDirty.withKey) add('private-key-file', 'origin/' + b, 'runlogs/publish/devkit-example/world/state/dev.key');
add('keystore-and-certificates', 'remote heads', String(remoteDirty.withCert) + ' remote heads still carry probes/build certificate or keystore paths');
for (const b of remoteDirty.withJwt) add('signed-image-urls', 'origin/' + b, 'gist-llm-ui-smells.html still carries jwt tokens');
add('old-reports-personal-data', 'remote heads', String(remoteDirty.withOldReports.length) + ' remote heads still carry old report files');
for (const b of localDirty.withKey) add('private-key-file-local-branch', b, 'runlogs/publish/devkit-example/world/state/dev.key');
for (const b of localDirty.withCookie) add('basement-cookie-proof-local-branch', b, 'probes/T-BUFFY-0039/commons/proof-debian-commons.json');
for (const [p, n] of Object.entries(out.history.namedPathCommitCounts)) add('reachable-history', p, String(n) + ' commits across refs');
for (const r of noteRows) add('note-branch', r.labels, r.category);
writeFileSync('probes/T-BUFFY-0044/blockers-draft.tsv', 'item\tbranch_or_path\tdetail\n' + blockers.join('\n') + '\n');
console.log(JSON.stringify(out, null, 2));
