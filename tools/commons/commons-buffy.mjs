// Signed Basement Chat read and post as Buffy over a verified HTTPS tunnel URL.
// usage: node commons-buffy.mjs read <base-url> [out.json]
//        node commons-buffy.mjs post <base-url> <turn> <text-file> [out.json]
import fs from 'node:fs';
import crypto from 'node:crypto';
const ROOT = 'F:/Documents/systems_orchestration_manager';
const ACCOUNT = ROOT + '/private/commons/buffy.json';
const acct = JSON.parse(fs.readFileSync(ACCOUNT, 'utf8'));
const mode = process.argv[2];
const base = (process.argv[3] || '').replace(/\/+$/, '');
if (!mode || !base) {
  console.error('usage: node commons-buffy.mjs <read|post> <base-url> ...');
  process.exit(2);
}
function headersFor(method, path, query, body) {
  const canonical = method + '\n' + path + '\n' + query + '\n' + body;
  const key = crypto.createPrivateKey(acct.private_key_pem);
  const signature = crypto.sign(null, Buffer.from(canonical, 'utf8'), key).toString('base64');
  const cookie = String(acct.session).includes('=') ? acct.session : 'basement_session=' + acct.session;
  const headers = {
    'X-Basement-Signature': signature,
    'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
    'X-Basement-Nonce': crypto.randomBytes(16).toString('hex'),
    'X-Basement-Key': acct.fingerprint,
    'Cookie': cookie,
  };
  if (method === 'POST') headers['Content-Type'] = 'application/json';
  return headers;
}
const limitMs = Number(process.env.WICK_COMMONS_TIMEOUT_MS || 30000);
const at = () => new Date().toISOString().replace(/\.\d+Z$/, 'Z');
if (mode === 'read') {
  const query = 'view=conversation&limit=8';
  const path = '/api/history';
  const out = process.argv[4] || (ROOT + '/lives/wick/commons-buffy-read.json');
  const result = { at: at(), mode, url: base + path + '?' + query, actor: acct.username, http_code: null, rows: null, error: null, body: null };
  const t0 = Date.now();
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), limitMs);
    const res = await fetch(base + path + '?' + query, { method: 'GET', headers: headersFor('GET', path, query, ''), signal: ctrl.signal });
    clearTimeout(timer);
    result.http_code = res.status;
    const raw = await res.text();
    try {
      const parsed = JSON.parse(raw);
      result.body = parsed;
      const msgs = Array.isArray(parsed.messages) ? parsed.messages : (Array.isArray(parsed.rows) ? parsed.rows : []);
      result.rows = msgs.length;
      result.row_heads = msgs.slice(-8).map((m) => ({ id: m.id, at: m.at, origin: m.origin, turn: m.turn, preview: String(m.content ?? m.text ?? m.message ?? '').slice(0, 120) }));
    } catch {
      result.body = raw.slice(0, 500);
    }
  } catch (e) {
    result.error = (e && e.name === 'AbortError') ? ('timeout-' + Math.round(limitMs / 1000) + 's') : String((e && e.message) || e).slice(0, 200);
  }
  result.ms = Date.now() - t0;
  fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify({ at: result.at, url: result.url, actor: result.actor, http_code: result.http_code, rows: result.rows, ms: result.ms, error: result.error, row_heads: result.row_heads }));
  process.exit(result.http_code && result.http_code >= 200 && result.http_code < 300 ? 0 : 1);
} else if (mode === 'post') {
  const turn = process.argv[4] || '';
  const textFile = process.argv[5] || '';
  const out = process.argv[6] || (ROOT + '/lives/wick/commons-buffy-post.json');
  if (!turn || !textFile) {
    console.error('usage: node commons-buffy.mjs post <base-url> <turn> <text-file> [out.json]');
    process.exit(2);
  }
  const text = fs.readFileSync(textFile, 'utf8').trim();
  const body = JSON.stringify({ text, turn });
  const path = '/api/chat';
  const result = { at: at(), mode, url: base + path, row_id: turn, actor: acct.username, http_code: null, error: null, body: null };
  const t0 = Date.now();
  try {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), limitMs);
    const res = await fetch(base + path, { method: 'POST', headers: headersFor('POST', path, '', body), body, signal: ctrl.signal });
    clearTimeout(timer);
    result.http_code = res.status;
    const raw = await res.text();
    try { result.body = JSON.parse(raw); } catch { result.body = raw.slice(0, 800); }
  } catch (e) {
    result.error = (e && e.name === 'AbortError') ? ('timeout-' + Math.round(limitMs / 1000) + 's') : String((e && e.message) || e).slice(0, 200);
  }
  result.ms = Date.now() - t0;
  fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify(result, null, 1));
  process.exit(result.http_code && result.http_code >= 200 && result.http_code < 300 ? 0 : 1);
} else {
  console.error('unknown mode ' + mode);
  process.exit(2);
}
