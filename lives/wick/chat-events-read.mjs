// Wick: signed GET /api/events read under Wick's own account.
// Canonical string is method + "\n" + path + "\n" + query + "\n" + body (server, basement_chat_posix.cpp).
// usage: node chat-events-read.mjs <base-url> [out.json]
import fs from 'node:fs';
import crypto from 'node:crypto';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const ACCOUNT = ROOT + '/private/commons/wick.json';
const url = (process.argv[2] || '').replace(/\/+$/, '');
const out = process.argv[3] || (ROOT + '/lives/wick/chat-events-read-result.json');
const query = process.argv[4] || 'after=0&limit=200';
if (!url) {
  console.error('usage: node chat-events-read.mjs <base-url> [out.json] [query]');
  process.exit(2);
}
const acct = JSON.parse(fs.readFileSync(ACCOUNT, 'utf8'));
const path = '/api/events';
const body = '';
const canonical = 'GET\n' + path + '\n' + query + '\n' + body;
const key = crypto.createPrivateKey(acct.private_key_pem);
const signature = crypto.sign(null, Buffer.from(canonical, 'utf8'), key).toString('base64');
const nonce = crypto.randomBytes(16).toString('hex');
const time = String(Math.floor(Date.now() / 1000));
const headers = {
  'X-Basement-Signature': signature,
  'X-Basement-Time': time,
  'X-Basement-Nonce': nonce,
  'X-Basement-Key': acct.fingerprint,
  'Cookie': acct.session,
};
const result = { at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), url: url + path + '?' + query, actor: acct.username, http_code: null, count: null, last_seq: null, error: null, body: null };
const t0 = Date.now();
const limitMs = Number(process.env.WICK_COMMONS_TIMEOUT_MS || 45000);
try {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), limitMs);
  const res = await fetch(url + path + '?' + query, { method: 'GET', headers, signal: ctrl.signal });
  clearTimeout(timer);
  result.http_code = res.status;
  const raw = await res.text();
  try {
    const parsed = JSON.parse(raw);
    result.body = parsed;
    result.count = Array.isArray(parsed.events) ? parsed.events.length : null;
    if (result.count) result.last_seq = parsed.events[result.count - 1].seq;
  } catch {
    result.body = raw.slice(0, 400);
  }
} catch (e) {
  result.error = (e && e.name === 'AbortError') ? ('timeout-' + Math.round(limitMs / 1000) + 's') : String(e && e.message || e).slice(0, 200);
}
result.ms = Date.now() - t0;
fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({ at: result.at, http_code: result.http_code, count: result.count, last_seq: result.last_seq, ms: result.ms, error: result.error }, null, 1));
process.exit(result.http_code && result.http_code >= 200 && result.http_code < 300 ? 0 : 1);
