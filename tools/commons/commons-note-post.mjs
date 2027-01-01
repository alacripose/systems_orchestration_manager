// Wick: sign and post one commons note to Basement Chat under Wick's own account.
// Uses the same canonical request and headers as the door outbox (POST /api/chat).
import fs from 'node:fs';
import crypto from 'node:crypto';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const ACCOUNT = ROOT + '/private/commons/wick.json';
const url = (process.argv[2] || '').replace(/\/+$/, '');
const rowId = process.argv[3] || '';
const text = process.argv[4] || '';
const out = process.argv[5] || (ROOT + '/lives/wick/commons-note-result.json');
if (!url || !rowId || !text) {
  console.error('usage: node commons-note-post.mjs <base-url> <row-id> <text> [out.json]');
  process.exit(2);
}
const acct = JSON.parse(fs.readFileSync(ACCOUNT, 'utf8'));
const body = JSON.stringify({ text, turn: rowId });
const canonical = 'POST\n/api/chat\n\n' + body;
const key = crypto.createPrivateKey(acct.private_key_pem);
const signature = crypto.sign(null, Buffer.from(canonical, 'utf8'), key).toString('base64');
const nonce = crypto.randomBytes(16).toString('hex');
const time = String(Math.floor(Date.now() / 1000));
const headers = {
  'Content-Type': 'application/json',
  'X-Basement-Signature': signature,
  'X-Basement-Time': time,
  'X-Basement-Nonce': nonce,
  'X-Basement-Key': acct.fingerprint,
  'Cookie': String(acct.session).includes('=') ? acct.session : 'basement_session=' + acct.session,
};
const result = { at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), url: url + '/api/chat', row_id: rowId, actor: acct.username, http_code: null, error: null, body: null };
const t0 = Date.now();
const limitMs = Number(process.env.WICK_COMMONS_TIMEOUT_MS || 45000);
try {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), limitMs);
  const res = await fetch(url + '/api/chat', { method: 'POST', headers, body, signal: ctrl.signal });
  clearTimeout(timer);
  result.http_code = res.status;
  const raw = await res.text();
  try { result.body = JSON.parse(raw); } catch { result.body = raw.slice(0, 400); }
} catch (e) {
  result.error = (e && e.name === 'AbortError') ? ('timeout-' + Math.round(limitMs / 1000) + 's') : String(e && e.message || e).slice(0, 200);
}
result.ms = Date.now() - t0;
fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 1));
process.exit(result.http_code && result.http_code >= 200 && result.http_code < 300 ? 0 : 1);
