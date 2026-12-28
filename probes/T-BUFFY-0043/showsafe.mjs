// T-BUFFY-0043: display redacted context for selected refined hits. Never prints a secret value.
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
const ROOT = 'F:/Documents/systems_orchestration_manager';
const S = JSON.parse(readFileSync('probes/T-BUFFY-0043/scan2.json', 'utf8'));
const git = (args) => spawnSync('git', args, { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
function redact(line) {
  let o = line;
  o = o.replace(/((?:Set-Cookie|Cookie)\s*:\s*)[^\r\n]*/gi, '$1[REDACTED_COOKIE_HEADER]');
  o = o.replace(/((?:basement_session|external_session|session|token|password|passwd|pwd|secret|api[_-]?key|access[_-]?key|auth[_-]?token|private[_-]?key)\s*[:=]\s*["']?)[^\s"'`,;]{6,}/gi, '$1[REDACTED]');
  o = o.replace(/\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{8,}\b/gi, '[REDACTED]');
  o = o.replace(/\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{8,}\b/g, '[REDACTED]');
  o = o.replace(/\b[A-Za-z0-9._~+/=-]{20,}\b/g, '[LONG]');
  o = o.replace(/\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g, '[EMAIL]');
  o = o.replace(/(?:C:\\Users\\[A-Za-z0-9_.-]+|\/home\/[A-Za-z0-9_.-]+)/g, '[USER_PATH]');
  o = o.replace(/\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b/g, '[PRIVATE_IP]');
  return o;
}
export function lineAt(path, line, branches) {
  const order = [S.defaultBranch, ...branches.filter((b) => b !== S.defaultBranch)];
  for (const b of order) {
    const r = git(['show', b + ':' + path]);
    if (r.status !== 0) continue;
    const ls = r.stdout.split(/\r?\n/);
    if (line > 0 && line <= ls.length) return ls[line - 1];
  }
  return null;
}
const kind = process.argv[2];
const limit = Number(process.argv[3] || 12);
const arr = S.hits.filter((h) => h.kind === kind);
console.log('KIND ' + kind + ' TOTAL ' + arr.length);
for (const h of arr.slice(0, limit)) {
  if (h.line === 0) { console.log(h.path + ':0'); continue; }
  const l = lineAt(h.path, h.line, h.branches);
  if (l === null) { console.log(h.path + ':' + h.line + ' unavailable'); continue; }
  const r = redact(l);
  console.log(h.path + ':' + h.line + ' :: ' + r.slice(0, 260));
}
