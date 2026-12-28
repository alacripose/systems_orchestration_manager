// T-BUFFY-0043: scan every tracked file on every branch head for secrets and personal data.
// Output is redacted metadata only: path, line, kind and branch names. No matched text is stored or printed.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const OUT = 'probes/T-BUFFY-0043/scan.json';
const DEFAULT = 'origin/fbdh-002-desk-session-collab-origin';
const git = (args, opts = {}) => spawnSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 512 * 1024 * 1024, ...opts });

const patterns = [
  ['private-key', /-----BEGIN [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----/],
  ['aws-access-key', /\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/],
  ['github-token', /\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b/],
  ['gitlab-token', /\bglpat-[A-Za-z0-9_-]{20,}\b/],
  ['slack-token', /\bxox[baprs]-[A-Za-z0-9-]{10,}\b/],
  ['api-key-sk', /\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}\b/],
  ['stripe-key', /\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b/],
  ['google-api-key', /\bAIza[0-9A-Za-z_-]{35}\b/],
  ['jwt', /\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b/],
  ['bearer-token', /\bBearer\s+[A-Za-z0-9._~+/=-]{16,}/i],
  ['url-credentials', /\b(?:https?|ftp|ssh|git):\/\/[^/\s:@]+:[^/\s@]+@/i],
  ['connection-string', /\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp|mssql):\/\/[^\s"'`<>)]+/i],
  ['cookie-header', /(?:^|[^A-Za-z-])(?:Set-Cookie|Cookie)\s*:\s*[^\r\n]{6,}/i],
  ['session-token', /(?:["']session["']\s*:\s*["'][A-Za-z0-9._~+/=-]{12,}|(?:^|[?&;\s])(?:session|connect\.sid|sid)=[A-Za-z0-9._~+/=-]{12,})/i],
  ['password-assignment', /\b(?:password|passwd|pwd)\s*[:=]\s*["']?[^\s"'`,;]{6,}/i],
  ['secret-assignment', /\b(?:api[_-]?key|secret|token|access[_-]?key|auth[_-]?token|private[_-]?key)\s*[:=]\s*["']?[A-Za-z0-9._~+/=-]{12,}/i],
  ['env-secret', /^\s*(?:export\s+)?[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASS|COOKIE|SESSION)[A-Z0-9_]*\s*=\s*[^\s#]+/],
  ['personal-email', /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/],
  ['personal-phone', /(?:\+?61\s?4\d{2}\s?\d{3}\s?\d{3}|\b04\d{2}\s?\d{3}\s?\d{3}\b|\+?1[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b)/],
  ['personal-address', /\b\d{1,5}\s+[A-Z][A-Za-z]+\s+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr|Court|Ct|Way|Place|Pl|Boulevard|Blvd)\b/],
  ['local-user-path', /(?:C:\\Users\\[A-Za-z0-9_.-]+|\/home\/[A-Za-z0-9_.-]+)/],
  ['private-ip', /\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b/]
];

const secretPathPatterns = [
  [/release-[ab]\.key$/i, 'release-key-file'],
  [/(^|\/)keys\//i, 'key-folder-file'],
  [/(^|\/)(?:\.env(?:\.[^/]+)?|\.npmrc|\.netrc|\.pgpass|id_rsa|id_ed25519|known_hosts)$/i, 'credential-file'],
  [/(^|\/)[^/]*(?:tokenrouter|private|secret|credential|cookie|session)[^/]*$/i, 'secret-named-file'],
  [/\.(?:pem|p12|pfx|jks|kdbx)$/i, 'key-extension-file']
];

function pathKinds(p) {
  const out = [];
  for (const [re, kind] of secretPathPatterns) if (re.test(p)) out.push(kind);
  if (/pwa-account\.json$/i.test(p)) out.push('account-file');
  return [...new Set(out)];
}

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
const headShas = [...heads.keys()];
const labels = (sha) => [...heads.get(sha)].sort();
const defaultSha = [...heads.entries()].find(([, set]) => set.has(DEFAULT))?.[0];

function parseTree(sha) {
  const r = git(['ls-tree', '-r', '-z', sha]);
  const entries = [];
  for (const rec of r.stdout.split('\0')) {
    if (!rec) continue;
    const tab = rec.indexOf('\t');
    if (tab < 0) continue;
    const meta = rec.slice(0, tab).split(' ');
    const type = meta[1];
    const hash = meta[2];
    const p = rec.slice(tab + 1);
    if (type === 'blob') entries.push([p, hash]);
  }
  return entries;
}

const trees = new Map();
const allBlobs = new Set();
const hashPaths = new Map();
const hashPathHeads = new Map();
const pathHeads = new Map();
for (const sha of headShas) {
  const entries = parseTree(sha);
  trees.set(sha, entries);
  for (const [p, hash] of entries) {
    allBlobs.add(hash);
    if (!hashPaths.has(hash)) hashPaths.set(hash, new Set());
    hashPaths.get(hash).add(p);
    const k = hash + '\0' + p;
    if (!hashPathHeads.has(k)) hashPathHeads.set(k, new Set());
    hashPathHeads.get(k).add(sha);
    if (!pathHeads.has(p)) pathHeads.set(p, new Set());
    pathHeads.get(p).add(sha);
  }
}
console.log('refs=' + [...heads.values()].reduce((a, s) => a + s.size, 0) + ' unique_heads=' + headShas.length + ' unique_blobs=' + allBlobs.size);

const blobHits = new Map();
const skippedLarge = [];
const skippedBinary = [];
const MAX_SCAN = 8 * 1024 * 1024;
const lineRe = [];
for (const [kind, re] of patterns) lineRe.push([kind, re]);

function scanBuffer(hash, buf) {
  if (buf.length > MAX_SCAN) { skippedLarge.push(hash); return; }
  if (buf.includes(0)) { skippedBinary.push(hash); return; }
  let text;
  try { text = buf.toString('utf8'); } catch { skippedBinary.push(hash); return; }
  if (text.includes('\uFFFD')) {
    // still scan lossy text; only mark binary when NUL was present
  }
  const lines = text.split(/\r?\n/);
  const hits = [];
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line) continue;
    for (const [kind, re] of lineRe) {
      if (re.test(line)) hits.push({ line: i + 1, kind });
    }
  }
  if (hits.length) blobHits.set(hash, hits);
}

const hashes = [...allBlobs];
const child = spawn('git', ['cat-file', '--batch'], { cwd: ROOT });
let buf = Buffer.alloc(0);
let scanned = 0;
let hdr = null;

function processBuffer() {
  while (true) {
    if (!hdr) {
      const nl = buf.indexOf(10);
      if (nl < 0) return;
      const line = buf.subarray(0, nl).toString('utf8');
      buf = buf.subarray(nl + 1);
      if (line.endsWith(' missing')) { processed(); continue; }
      const parts = line.split(' ');
      if (parts.length < 3) { processed(); continue; }
      const hash = parts[0];
      const size = Number(parts[2]);
      hdr = { hash, size };
    }
    if (buf.length < hdr.size + 1) return;
    const content = buf.subarray(0, hdr.size);
    buf = buf.subarray(hdr.size + 1);
    const h = hdr.hash;
    hdr = null;
    scanBuffer(h, content);
    processed();
  }
}
let processedCount = 0;
function processed() {
  processedCount++;
  if (processedCount % 2000 === 0) console.log('scanned=' + processedCount + '/' + hashes.length);
  if (processedCount === hashes.length) finish();
}
child.stdout.on('data', (chunk) => { buf = Buffer.concat([buf, chunk]); processBuffer(); });
child.stderr.on('data', (c) => process.stderr.write(c));
child.on('error', (e) => { console.error('CAT_FILE_ERROR ' + e.message); process.exit(1); });
child.stdin.write(hashes.join('\n') + '\n');
child.stdin.end();

function finish() {
  const hits = [];
  const hitIndex = new Map();
  const addHit = (p, line, kind, branchSet) => {
    const key = p + '|' + line + '|' + kind;
    if (hitIndex.has(key)) {
      const h = hitIndex.get(key);
      for (const b of branchSet) h.branches.add(b);
      return;
    }
    const h = { path: p, line, kind, branches: new Set(branchSet) };
    hitIndex.set(key, h);
    hits.push(h);
  };
  for (const [hash, hlist] of blobHits) {
    const paths = hashPaths.get(hash) || new Set();
    for (const p of paths) {
      const hs = hashPathHeads.get(hash + '\0' + p) || new Set();
      const bl = new Set();
      for (const sha of hs) for (const label of labels(sha)) bl.add(label);
      for (const hit of hlist) addHit(p, hit.line, hit.kind, bl);
    }
  }
  // Path-level findings for credential-like filenames.
  const pathHits = [];
  for (const [p, hset] of pathHeads) {
    const kinds = pathKinds(p);
    if (!kinds.length) continue;
    const bl = new Set();
    for (const sha of hset) for (const label of labels(sha)) bl.add(label);
    for (const kind of kinds) pathHits.push({ path: p, line: 0, kind, branches: [...bl].sort() });
  }
  const allHits = hits.map((h) => ({ path: h.path, line: h.line, kind: h.kind, branches: [...h.branches].sort() })).concat(pathHits);
  allHits.sort((a, b) => a.path.localeCompare(b.path) || a.line - b.line || a.kind.localeCompare(b.kind));

  // Per-branch summary.
  const branchSummary = [];
  for (const sha of headShas) {
    const entries = trees.get(sha);
    const kinds = {};
    let total = 0;
    const paths = new Set();
    for (const [p, hash] of entries) {
      const ph = pathKinds(p);
      for (const kind of ph) { kinds[kind] = (kinds[kind] || 0) + 1; total++; paths.add(p); }
      const hlist = blobHits.get(hash) || [];
      for (const hit of hlist) {
        kinds[hit.kind] = (kinds[hit.kind] || 0) + 1;
        total++;
        paths.add(p);
      }
    }
    branchSummary.push({ labels: labels(sha), head: sha, files: entries.length, hits: total, kinds, hitPaths: paths.size, isDefault: sha === defaultSha });
  }
  branchSummary.sort((a, b) => b.hits - a.hits || a.labels[0].localeCompare(b.labels[0]));

  // Folder sweep.
  const folders = ['logs', 'runlogs', 'evidence', 'artifacts', 'reports', 'probes', 'projects'];
  const folderStats = {};
  for (const f of folders) folderStats[f] = { hits: 0, kinds: {}, examples: {}, paths: new Set(), defaultHits: 0, defaultKinds: {} };
  for (const h of allHits) {
    const first = h.path.split('/')[0];
    if (!folderStats[first]) continue;
    const fs = folderStats[first];
    fs.hits++; fs.kinds[h.kind] = (fs.kinds[h.kind] || 0) + 1; fs.paths.add(h.path);
    if (!fs.examples[h.kind]) fs.examples[h.kind] = { path: h.path, line: h.line, kind: h.kind };
    if (h.branches.includes(DEFAULT)) {
      fs.defaultHits++; fs.defaultKinds[h.kind] = (fs.defaultKinds[h.kind] || 0) + 1;
    }
  }
  const folderOut = {};
  for (const f of folders) {
    const s = folderStats[f];
    folderOut[f] = { hits: s.hits, paths: s.paths.size, kinds: s.kinds, examples: s.examples, defaultHits: s.defaultHits, defaultKinds: s.defaultKinds };
  }

  const skipPaths = (arr) => arr.slice(0, 200).map((hash) => ({ hash, paths: [...(hashPaths.get(hash) || [])].slice(0, 5) }));
  const out = {
    scannedAt: new Date().toISOString(),
    defaultBranch: DEFAULT,
    defaultHead: defaultSha,
    uniqueHeads: headShas.length,
    refs: [...heads.values()].reduce((a, s) => a + s.size, 0),
    uniqueBlobs: allBlobs.size,
    scannedBlobs: processedCount,
    skippedLarge: skippedLarge.length,
    skippedBinary: skippedBinary.length,
    hitCount: allHits.length,
    hitKinds: allHits.reduce((a, h) => { a[h.kind] = (a[h.kind] || 0) + 1; return a; }, {}),
    folderSweep: folderOut,
    branches: branchSummary,
    hits: allHits,
    skippedLargeExamples: skipPaths(skippedLarge),
    skippedBinaryExamples: skipPaths(skippedBinary)
  };
  writeFileSync(OUT, JSON.stringify(out, null, 1));
  console.log('DONE scanned=' + processedCount + ' hits=' + allHits.length + ' kinds=' + JSON.stringify(out.hitKinds));
  console.log('TOP_BRANCHES ' + branchSummary.slice(0, 20).map((b) => b.labels.join('|') + ':' + b.hits).join(' , '));
  for (const f of folders) console.log('FOLDER ' + f + ' hits=' + folderOut[f].hits + ' default=' + folderOut[f].defaultHits + ' kinds=' + JSON.stringify(folderOut[f].kinds));
  process.exit(0);
}
