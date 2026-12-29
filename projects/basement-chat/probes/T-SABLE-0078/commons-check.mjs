import fs from 'node:fs';
import https from 'node:https';
import crypto from 'node:crypto';
const ACC = 'F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0052/sable-basement-account';
const HOST = process.env.COMMONS_HOST || 'date-continuously-wage-climb.trycloudflare.com';
const sayIdx = process.argv.indexOf('--say');
const TEXT = sayIdx >= 0 ? process.argv[sayIdx + 1] : null;
const creds = JSON.parse(fs.readFileSync(ACC + '/credentials.json', 'utf8'));
const key = crypto.createPrivateKey(fs.readFileSync(ACC + '/signing-key.pem', 'utf8'));
function raw(method, pathAndQuery, { headers = {}, body = '' } = {}) {
  return new Promise((resolve, reject) => {
    const h = { ...headers };
    if (body && !h['Content-Length']) h['Content-Length'] = Buffer.byteLength(body);
    const req = https.request({ host: HOST, port: 443, path: pathAndQuery, method, headers: h, rejectUnauthorized: true, timeout: 60000 }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: Buffer.concat(chunks).toString('utf8') }));
    });
    req.on('error', reject);
    req.on('timeout', () => req.destroy(new Error('timeout')));
    if (body) req.write(body);
    req.end();
  });
}
function cookie(headers, name) {
  for (const line of headers['set-cookie'] || []) {
    const m = new RegExp('(?:^|;\s*)' + name + '=([^;]+)').exec(line);
    if (m) return m[1];
  }
  return '';
}
function signed(method, pathWithQuery, body, token) {
  const q = pathWithQuery.indexOf('?');
  const p = q < 0 ? pathWithQuery : pathWithQuery.slice(0, q);
  const query = q < 0 ? '' : pathWithQuery.slice(q + 1);
  const sig = crypto.sign(null, Buffer.from(`${method}\n${p}\n${query}\n${body}`), key).toString('base64');
  const h = {
    'X-Basement-Signature': sig,
    'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
    'X-Basement-Nonce': crypto.randomBytes(16).toString('hex'),
    'X-Basement-Key': creds.fingerprint,
    'Accept': 'application/json',
  };
  if (token) h['Cookie'] = `basement_session=${token}`;
  if (body) h['Content-Type'] = 'application/json';
  return h;
}
const form = `username=${encodeURIComponent(creds.username)}&password=${encodeURIComponent(creds.password)}`;
const si = await raw('POST', '/sign-in', { headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: form });
const token = cookie(si.headers, 'basement_session');
const out = { at: new Date().toISOString(), host: HOST, signInStatus: si.status };
if (!token) { console.log(JSON.stringify(out)); process.exit(1); }
if (TEXT) {
  const chatBody = JSON.stringify({ text: TEXT });
  const chat = await raw('POST', '/api/chat', { headers: signed('POST', '/api/chat', chatBody, token), body: chatBody });
  out.chatStatus = chat.status; out.chatBody = chat.body.slice(0, 300);
}
const HP = process.env.HIST_PATH || '/api/history?view=conversation';
const hist = await raw('GET', HP, { headers: signed('GET', HP, '', token) });
out.historyStatus = hist.status;
try {
  const hj = JSON.parse(hist.body);
  const rows = hj.messages || [];
  out.total = rows.length;
  out.firstId = rows[0] && rows[0].id; out.lastId = rows[rows.length - 1] && rows[rows.length - 1].id;
  out.keys = Object.keys(hj); out.page = hj.page || hj.next || hj.next_before || null; out.older = hj.older || null; out.has_older = hj.has_older === true;
  const RL = Number(process.env.ROWS_LIMIT || 5);
  const last = rows.slice(-RL).map((m) => ({ id: m.id, origin: m.origin, role: m.role, at: m.at, text: String(m.text ?? m.content ?? m.body ?? m.reply ?? '') }));
  out.rows = last.filter((m) => process.env.KEEP_ALL === '1' || /sable|debian|marlowe|oriel|cursor|44916/i.test(m.text)).map((m) => ({ id: m.id, origin: m.origin, role: m.role, at: m.at, text: m.text.slice(0, 500) }));
} catch { out.historyBody = hist.body.slice(0, 300); }
console.log(JSON.stringify(out, null, 2));
