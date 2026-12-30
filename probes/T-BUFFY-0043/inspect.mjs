// T-BUFFY-0043: inspect scan hits with every matched secret span redacted.
// Never prints a secret value. Reads selected blob lines from the first branch that has the hit.
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
const ROOT = 'F:/Documents/systems_orchestration_manager';
const SCAN = JSON.parse(readFileSync('probes/T-BUFFY-0043/scan.json', 'utf8'));
const git = (args, opts = {}) => spawnSync('git', args, { cwd: ROOT, maxBuffer: 64 * 1024 * 1024, ...opts });

const redactors = [
  [/-----BEGIN [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----/g, '[REDACTED_PRIVATE_KEY_HEADER]'],
  [/\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/g, '[REDACTED]'],
  [/\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b/g, '[REDACTED]'],
  [/\bglpat-[A-Za-z0-9_-]{20,}\b/g, '[REDACTED]'],
  [/\bxox[baprs]-[A-Za-z0-9-]{10,}\b/g, '[REDACTED]'],
  [/\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}\b/g, '[REDACTED]'],
  [/\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b/g, '[REDACTED]'],
  [/\bAIza[0-9A-Za-z_-]{35}\b/g, '[REDACTED]'],
  [/\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b/g, '[REDACTED]'],
  [/\bBearer\s+[A-Za-z0-9._~+/=-]{16,}/gi, 'Bearer [REDACTED]'],
  [/\b((?:https?|ftp|ssh|git):\/\/)[^/\s:@]+:[^/\s@]+@/gi, '$1[REDACTED]@'],
  [/\b((?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp|mssql):\/\/)[^\s"'`<>)]+/gi, '$1[REDACTED]'],
  [/((?:^|[^A-Za-z-])(?:Set-Cookie|Cookie)\s*:\s*)[^\r\n]{6,}/gi, '$1[REDACTED]'],
  [/(["']session["']\s*:\s*["'])[A-Za-z0-9._~+/=-]{12,}(["'])/gi, '$1[REDACTED]$2'],
  [/((?:^|[?&;\s])(?:session|connect\.sid|sid)=)[A-Za-z0-9._~+/=-]{12,}/gi, '$1[REDACTED]'],
  [/(\b(?:password|passwd|pwd)\s*[:=]\s*["']?)[^\s"'`,;]{6,}/gi, '$1[REDACTED]'],
  [/(\b(?:api[_-]?key|secret|token|access[_-]?key|auth[_-]?token|private[_-]?key)\s*[:=]\s*["']?)[A-Za-z0-9._~+/=-]{12,}/gi, '$1[REDACTED]'],
  [/^(\s*(?:export\s+)?[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASS|COOKIE|SESSION)[A-Z0-9_]*\s*=\s*).*/g, '$1[REDACTED]'],
  [/\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g, '[REDACTED_EMAIL]'],
  [/(?:\+?61\s?4\d{2}\s?\d{3}\s?\d{3}|\b04\d{2}\s?\d{3}\s?\d{3}\b)/g, '[REDACTED_PHONE]'],
  [/(?:C:\\Users\\[A-Za-z0-9_.-]+|\/home\/[A-Za-z0-9_.-]+)/g, '[USER_PATH]'],
  [/\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b/g, '[PRIVATE_IP]']
];
function redact(s) {
  let out = s;
  for (const [re, rep] of redactors) out = out.replace(re, rep);
  // Remove any remaining long opaque runs so an unknown token cannot leak through a context gap.
  out = out.replace(/[A-Za-z0-9_\-+/=]{28,}/g, '[LONG_RUN]');
  return out;
}
function lineFor(path, lineNo, branches) {
  const order = branches && branches.length ? branches : [];
  for (const b of order) {
    const r = git(['show', b + ':' + path]);
    if (r.status !== 0) continue;
    const lines = r.stdout.toString('utf8').split(/\r?\n/);
    if (lineNo > 0 && lineNo <= lines.length) return lines[lineNo - 1];
  }
  return null;
}
const args = process.argv.slice(2);
const kind = args[0];
const limit = Number(args[1] || 12);
const pathFilter = args[2] || '';
const arr = SCAN.hits.filter((h) => h.kind === kind && (!pathFilter || h.path === pathFilter));
console.log('KIND ' + kind + ' TOTAL ' + arr.length);
for (const h of arr.slice(0, limit)) {
  if (h.line === 0) { console.log(h.path + ':0 [' + h.kind + ']'); continue; }
  const raw = lineFor(h.path, h.line, h.branches);
  if (raw === null) { console.log(h.path + ':' + h.line + ' [line unavailable]'); continue; }
  const red = redact(raw);
  const marker = red.search(/\[(?:REDACTED|USER_PATH|PRIVATE_IP)/);
  const view = red.length <= 240 ? red : (marker < 0 ? red.slice(0, 200) : red.slice(Math.max(0, marker - 110), Math.min(red.length, marker + 130)));
  console.log(h.path + ':' + h.line + ' :: ' + view);
}
