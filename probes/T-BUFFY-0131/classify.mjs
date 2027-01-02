// T-BUFFY-0131: classify all 99 CI gitleaks hits and write table.md + counts.json.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const GIT = ROOT + '/probes/T-BUFFY-0131/evidence/ci-bare.git';
const report = JSON.parse(fs.readFileSync(ROOT + '/probes/T-BUFFY-0131/evidence/gitleaks-ci-bare-redacted.json', 'utf8'));
const sha = (s) => crypto.createHash('sha256').update(s).digest('hex');

const cache = {};
function fileAt(commit, file) {
  const key = commit + ':' + file;
  if (key in cache) return cache[key];
  try { cache[key] = execFileSync('git', ['--git-dir=' + GIT, 'show', key], { maxBuffer: 512 * 1024 * 1024 }).toString('utf8'); }
  catch { cache[key] = ''; }
  return cache[key];
}
function regionOf(h) {
  const text = fileAt(h.Commit, h.File);
  const lines = text.split('\n');
  const start = lines.slice(0, h.StartLine - 1).join('\n').length + (h.StartLine > 1 ? 1 : 0) + h.StartColumn - 1;
  const end = lines.slice(0, h.EndLine - 1).join('\n').length + (h.EndLine > 1 ? 1 : 0) + h.EndColumn;
  return text.slice(start, end);
}

const CLASSES = {
  PK: { kind: 'Rust source line with the OpenSSH private key header string literal', verdict: 'false positive',
        why: 'span is the ssh_keypair() code between the PEM header and footer string literals; no key bytes' },
  OLD_TIP: { kind: 'git commit id (40 hex) in field old_tip_still_carries_secret', verdict: 'false positive',
        why: 'a commit hash, not key material; the field names an old main tip' },
  INVITE_SHA: { kind: 'SHA-256 digest in field invite_token_sha256', verdict: 'false positive',
        why: 'one-way digest of an invite token, not the token' },
  KEX: { kind: 'TLS key-exchange algorithm name (key_exchange=X25519MLKEM768)', verdict: 'false positive',
        why: 'algorithm label in a cloudflared log line' },
  FINGERPRINT: { kind: 'SSH public-key fingerprint (SHA256:...)', verdict: 'false positive',
        why: 'public fingerprint of a key, not secret material' },
  SPARROW: { kind: 'third-party web embed key (Sparrow-Source-Key, 32 hex)', verdict: 'false positive for family secrets',
        why: 'public client-side key of Cloudflare error-page feedback script copied from a fetched error page; grants no family resource' },
  CLAIM: { kind: 'claim token (claim- + 32 hex)', verdict: 'test value',
        why: 'issue-comment self-check token for the throwaway store (selftest:// URL); matches only that local row, grants nothing' },
  IDEM: { kind: 'idempotency key string (t05x-hesper-private-1)', verdict: 'test value',
        why: 'fixed idempotency key in MCP daemon trial scripts and logs; grants nothing' },
  DIGEST: { kind: 'blake3 file digest of a key file (+ byte size)', verdict: 'false positive',
        why: 'digest of ca.key / desktop.key / desk-client.key, not the key bytes' },
  EXTKEY: { kind: 'Chrome extension public key (base64 DER RSA)', verdict: 'false positive',
        why: 'public signing key embedded in manifest.json; public by design' },
  PREF_TOKEN: { kind: 'Chrome Preferences hash token (receiver_id_hash_token)', verdict: 'false positive',
        why: 'browser profile hash value, not a credential' },
  UNITKEY: { kind: 'cargo/kache build unit hash (unit_key)', verdict: 'false positive',
        why: 'build-cache directory key, not a secret' },
};

function classify(h) {
  if (h.RuleID === 'private-key') return 'PK';
  const f = h.File;
  if (f.includes('cursor-review-fixes/report.json')) return 'OLD_TIP';
  if (f.includes('T-BUFFY-0064/evidence/signup.result.json')) return 'INVITE_SHA';
  if (f.includes('chat-tunnel-cloudflared.log')) return 'KEX';
  if (f.includes('T-BUFFY-0051/')) return 'FINGERPRINT';
  if (f.includes('T-BUFFY-0037/public-health-after-recovery.json')) return 'SPARROW';
  if (f.includes('probes/T-RUAN-0074/') || f.includes('probes/github/issue-comments.json')) return 'CLAIM';
  if (f.includes('T-HESPER-')) return 'IDEM';
  if (f.includes('ruan-stream-across-machines/evidence.jsonl') || f.includes('desk-ca-keyusage-repair.md')) return 'DIGEST';
  if (f.includes('browser-profile-accounts') && f.endsWith('manifest.json')) return 'EXTKEY';
  if (f.includes('browser-profile-accounts') && f.endsWith('Preferences')) return 'PREF_TOKEN';
  if (f.endsWith('state.json')) return 'UNITKEY';
  return 'UNKNOWN';
}

const rows = report.map((h, i) => ({ i: i + 1, h, cls: classify(h) }));
const unknown = rows.filter(r => r.cls === 'UNKNOWN');
const counts = {};
for (const r of rows) counts[r.cls] = (counts[r.cls] || 0) + 1;

const verdictCount = {};
for (const r of rows) { const v = CLASSES[r.cls].verdict; verdictCount[v] = (verdictCount[v] || 0) + 1; }

// Family key / credential comparison: local keys/** and private/** files vs hit regions.
const knownFiles = [];
function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p);
    else if (e.isFile()) {
      try {
        if (fs.statSync(p).size <= 200000) knownFiles.push({ p: path.relative(ROOT, p).replace(/\\/g, '/'), text: fs.readFileSync(p, 'utf8') });
      } catch {}
    }
  }
}
for (const d of ['keys', 'private']) { try { walk(path.join(ROOT, d)); } catch {} }
const knownPieces = [];
for (const k of knownFiles) {
  const t = k.text.trim();
  if (t.length >= 16) knownPieces.push({ file: k.p, piece: t, sha: sha(t) });
  for (const line of t.split(/\r?\n/)) {
    const l = line.trim();
    if (l.length >= 24 && !l.startsWith('-----') && !l.includes(' ')) knownPieces.push({ file: k.p, piece: l, sha: sha(l) });
  }
}
const hitRegions = rows.map(r => ({ i: r.i, region: regionOf(r.h), file: r.h.File, commit: r.h.Commit.slice(0, 8) }));
const knownHits = [];
for (const kr of hitRegions) {
  for (const kp of knownPieces) {
    if (kr.region.includes(kp.piece)) knownHits.push({ hit: kr.i, file: kr.file, commit: kr.commit, keyFile: kp.file });
  }
}
// Also compare any long hex/base64 token inside hit regions to known piece hashes (by substring of key material).
const tokenMatch = [];
for (const kr of hitRegions) {
  const toks = kr.region.match(/[A-Za-z0-9+/=_-]{20,}/g) || [];
  for (const t of toks) {
    for (const kp of knownPieces) {
      if (t === kp.piece || kp.piece.includes(t) && t.length >= 24) tokenMatch.push({ hit: kr.i, file: kr.file, tokenLen: t.length, tokenSha16: sha(t).slice(0, 16), keyFile: kp.file });
    }
  }
}

// Markdown table
const out = [];
out.push('| # | gitleaks rule | kind of string | file:line | commit | judgement |');
out.push('|---|---|---|---|---|---|');
for (const r of rows) {
  const c = CLASSES[r.cls];
  out.push('| ' + r.i + ' | ' + r.h.RuleID + ' | ' + c.kind + ' | `' + r.h.File + ':' + r.h.StartLine + '` | `' + r.h.Commit.slice(0, 8) + '` | ' + c.verdict + ' - ' + c.why + ' |');
}
fs.writeFileSync(ROOT + '/probes/T-BUFFY-0131/table.md', out.join('\n') + '\n');

const summary = {
  total: rows.length,
  rules: rows.reduce((a, r) => { a[r.h.RuleID] = (a[r.h.RuleID] || 0) + 1; return a; }, {}),
  classes: counts,
  verdicts: verdictCount,
  unknown: unknown.map(r => r.h),
  commitsUnique: new Set(rows.map(r => r.h.Commit)).size,
  knownKeyFilesScanned: knownFiles.length,
  knownMatchesInHitRegions: knownHits,
  knownTokenMatches: tokenMatch,
  distinctCommits: [...new Set(rows.map(r => r.h.Commit))],
};
fs.writeFileSync(ROOT + '/probes/T-BUFFY-0131/evidence/classify-summary.json', JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
