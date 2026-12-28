// T-BUFFY-0043: re-evaluate broad raw hits with tighter patterns; store redacted metadata only.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
const ROOT = 'F:/Documents/systems_orchestration_manager';
const RAW = JSON.parse(readFileSync('probes/T-BUFFY-0043/scan.json', 'utf8'));
const git = (args) => spawnSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });

const defs = [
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
  ['basement-session-cookie', /\bbasement_session=[A-Za-z0-9._~+/=-]{12,}/],
  ['cookie-literal', /(?:Set-Cookie|Cookie)\s*:\s*[^"\n]*?[A-Za-z0-9_-]+=[A-Za-z0-9._~+/=-]{12,}/i],
  ['session-identifier', /["'](?:session|external_session)["']\s*:\s*["'][A-Za-z0-9._~+/=-]{8,}["']/],
  ['password-literal', /\b(?:password|passwd|pwd)\s*[:=]\s*["'][^"']{6,}["']/i],
  ['secret-literal', /\b(?:api[_-]?key|secret|token|access[_-]?key|auth[_-]?token|private[_-]?key)\s*[:=]\s*["'][^"']{8,}["']/i],
  ['personal-email', /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/],
  ['personal-phone', /(?:\+61[\s.-]?4\d{2}[\s.-]?\d{3}[\s.-]?\d{3}|\b04\d{2}[\s.-]?\d{3}[\s.-]?\d{3}\b)/],
  ['personal-address', /\b\d{1,5}\s+[A-Z][A-Za-z]+\s+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr|Court|Ct|Way|Place|Pl|Boulevard|Blvd)\b/],
  ['local-user-path', /(?:C:\\Users\\[A-Za-z0-9_.-]+|\/home\/[A-Za-z0-9_.-]+)/],
  ['private-ip', /\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b/]
];
function envStatic(line) {
  const m = line.match(/^\s*(?:export\s+)?([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASS|COOKIE|SESSION)[A-Z0-9_]*)\s*=\s*(.+?)\s*$/);
  if (!m) return false;
  const name = m[1];
  let val = m[2].trim();
  if (/_(?:FILE|PATH|DIR|URL|NAME)$/.test(name)) return false;
  if (/^\$\{?[A-Za-z_]/.test(val)) return false;
  if (/^\$\(/.test(val) || /`/.test(val)) return false;
  val = val.replace(/^["']|["']$/g, '');
  if (!val || val.length < 6) return false;
  if (/^(?:true|false|null|none|0|1|\$\{.*\}|\$.*)$/i.test(val)) return false;
  if (/^[<$]/.test(val) || /\.\.\./.test(val)) return false;
  return true;
}

const broadKinds = new Set(['cookie-header', 'session-token', 'password-assignment', 'secret-assignment', 'env-secret', 'private-key', 'jwt', 'connection-string', 'personal-email', 'personal-phone', 'personal-address']);
const keepKinds = new Set(['local-user-path', 'private-ip', 'key-extension-file']);

// Group raw hits by path and line.
const byPath = new Map();
for (const h of RAW.hits) {
  if (!broadKinds.has(h.kind) && !keepKinds.has(h.kind)) continue;
  if (!byPath.has(h.path)) byPath.set(h.path, new Map());
  const m = byPath.get(h.path);
  if (!m.has(h.line)) m.set(h.line, { branches: new Set(), oldKinds: new Set() });
  const e = m.get(h.line);
  for (const b of h.branches) e.branches.add(b);
  e.oldKinds.add(h.kind);
}
console.log('paths=' + byPath.size);

const fileCache = new Map();
function getLines(path, branches) {
  if (fileCache.has(path)) return fileCache.get(path);
  let lines = null;
  const order = [...branches].sort((a, b) => (a === RAW.defaultBranch ? -1 : b === RAW.defaultBranch ? 1 : a.localeCompare(b)));
  for (const b of order) {
    const r = git(['show', b + ':' + path]);
    if (r.status === 0) { lines = r.stdout.split(/\r?\n/); break; }
  }
  fileCache.set(path, lines);
  return lines;
}

const outHits = [];
for (const [p, linesMap] of byPath) {
  const allBranches = [...new Set([...linesMap.values()].flatMap((v) => [...v.branches]))];
  const lines = getLines(p, new Set(allBranches));
  if (!lines) continue;
  for (const [lineNo, info] of linesMap) {
    if (lineNo === 0) {
      // key-extension-file path hit handled below
      continue;
    }
    const line = lines[lineNo - 1];
    if (line === undefined) continue;
    const kinds = new Set();
    for (const [kind, re] of defs) {
      if (re.test(line)) kinds.add(kind);
    }
    if (info.oldKinds.has('env-secret') && envStatic(line)) kinds.add('env-secret-static');
    // Clear the known license-text false positive for street addresses.
    if (kinds.has('personal-address') && /license|copyright|adobe|webkit|gnu/i.test(line)) kinds.delete('personal-address');
    // The private-key header in a source regex/constructor is not key material.
    if (kinds.has('private-key') && /text\.match|String::from|PRIVATE KEY-----/.test(line) && !/-----BEGIN .*PRIVATE KEY-----[A-Za-z0-9+/=\s]{20,}/.test(line)) {
      if (/String::from\("-----BEGIN|\.match\(\/-----BEGIN/.test(line)) kinds.delete('private-key');
    }
    for (const kind of kinds) outHits.push({ path: p, line: lineNo, kind, branches: [...info.branches].sort() });
  }
}
// Path-level findings from raw path hits.
for (const p of new Set(RAW.hits.map((h) => h.path))) {
  const branches = [...new Set(RAW.hits.filter((h) => h.path === p).flatMap((h) => h.branches))].sort();
  if (/release-[ab]\.key$/i.test(p)) outHits.push({ path: p, line: 0, kind: 'release-key-file', branches });
  else if (/(^|\/)keys\//i.test(p)) outHits.push({ path: p, line: 0, kind: 'key-folder-file', branches });
  else if (/\.key$/i.test(p)) outHits.push({ path: p, line: 0, kind: 'key-file', branches });
  else if (/\.pem$/i.test(p)) outHits.push({ path: p, line: 0, kind: 'pem-file', branches });
  else if (/\.(?:p12|pfx|jks|kdbx)$/i.test(p)) outHits.push({ path: p, line: 0, kind: 'keystore-file', branches });
  else if (/pwa-account\.json$/i.test(p)) outHits.push({ path: p, line: 0, kind: 'account-file', branches });
}
// Deduplicate by path|line|kind and merge branches.
const merged = new Map();
for (const h of outHits) {
  const k = h.path + '|' + h.line + '|' + h.kind;
  if (!merged.has(k)) merged.set(k, { ...h, branches: new Set(h.branches) });
  else for (const b of h.branches) merged.get(k).branches.add(b);
}
const hits = [...merged.values()].map((h) => ({ ...h, branches: [...h.branches].sort() }))
  .sort((a, b) => a.path.localeCompare(b.path) || a.line - b.line || a.kind.localeCompare(b.kind));
const hitKinds = {};
for (const h of hits) hitKinds[h.kind] = (hitKinds[h.kind] || 0) + 1;
const defHits = hits.filter((h) => h.branches.includes(RAW.defaultBranch));
const defKinds = {};
for (const h of defHits) defKinds[h.kind] = (defKinds[h.kind] || 0) + 1;
// Folder sweep (all branches and default).
const folders = ['logs', 'runlogs', 'evidence', 'artifacts', 'reports', 'probes', 'projects'];
const folderSweep = {};
for (const f of folders) {
  const fh = hits.filter((h) => h.path.split('/')[0] === f);
  const fd = fh.filter((h) => h.branches.includes(RAW.defaultBranch));
  const kinds = {}; const dk = {}; const ex = {};
  for (const h of fh) { kinds[h.kind] = (kinds[h.kind] || 0) + 1; if (!ex[h.kind]) ex[h.kind] = { path: h.path, line: h.line, kind: h.kind }; }
  for (const h of fd) dk[h.kind] = (dk[h.kind] || 0) + 1;
  folderSweep[f] = { hits: fh.length, paths: new Set(fh.map((h) => h.path)).size, kinds, defaultHits: fd.length, defaultKinds: dk, examples: ex };
}
writeFileSync('probes/T-BUFFY-0043/scan2.json', JSON.stringify({ scannedAt: new Date().toISOString(), defaultBranch: RAW.defaultBranch, defaultHead: RAW.defaultHead, refs: RAW.refs, uniqueHeads: RAW.uniqueHeads, uniqueBlobs: RAW.uniqueBlobs, skippedLarge: RAW.skippedLarge, skippedBinary: RAW.skippedBinary, hitCount: hits.length, hitKinds, defaultHitCount: defHits.length, defaultHitKinds: defKinds, folderSweep, hits }, null, 1));
console.log('REFINED hits=' + hits.length + ' default=' + defHits.length + ' kinds=' + JSON.stringify(hitKinds));
console.log('DEFAULT_KINDS ' + JSON.stringify(defKinds));
for (const f of folders) console.log('FOLDER ' + f + ' hits=' + folderSweep[f].hits + ' default=' + folderSweep[f].defaultHits + ' kinds=' + JSON.stringify(folderSweep[f].kinds));
