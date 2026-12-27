import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import https from 'node:https';

const DIR = path.resolve('probes/T-SABLE-0052/sable-basement-account');
const HOST = '192.168.0.15';
const PORT = 8443;
const limit = Number(process.argv[2] || 30);
const creds = JSON.parse(fs.readFileSync(path.join(DIR, 'credentials.json'), 'utf8'));
const privateKey = crypto.createPrivateKey(fs.readFileSync(path.join(DIR, 'signing-key.pem'), 'utf8'));
const fingerprint = creds.fingerprint;

function localRaw(method, pathAndQuery, { headers = {}, body = '' } = {}) {
  return new Promise((resolve, reject) => {
    const finalHeaders = { ...headers };
    if (body && !finalHeaders['Content-Length']) finalHeaders['Content-Length'] = Buffer.byteLength(body);
    const req = https.request({ host: HOST, port: PORT, path: pathAndQuery, method, headers: finalHeaders, rejectUnauthorized: false, timeout: 120000 }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body: Buffer.concat(chunks).toString('utf8') }));
    });
    req.on('error', reject);
    req.setTimeout(120000, () => req.destroy(new Error('request-timeout')));
    if (body) req.write(body);
    req.end();
  });
}

function cookieValue(headers, name) {
  for (const raw of headers['set-cookie'] || []) {
    const m = new RegExp('(?:^|;\\s*)' + name + '=([^;]+)').exec(raw);
    if (m) return m[1];
  }
  return '';
}

function signedHeaders(method, pathWithQuery, body, sessionToken) {
  const qAt = pathWithQuery.indexOf('?');
  const apiPath = qAt < 0 ? pathWithQuery : pathWithQuery.slice(0, qAt);
  const query = qAt < 0 ? '' : pathWithQuery.slice(qAt + 1);
  const canonical = `${method}\n${apiPath}\n${query}\n${body}`;
  const signature = crypto.sign(null, Buffer.from(canonical), privateKey).toString('base64');
  const headers = {
    'X-Basement-Signature': signature,
    'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
    'X-Basement-Nonce': crypto.randomBytes(16).toString('hex'),
    'X-Basement-Key': fingerprint,
    'Accept': 'application/json'
  };
  if (sessionToken) headers['Cookie'] = `basement_session=${sessionToken}`;
  if (body) headers['Content-Type'] = 'application/json';
  return headers;
}

async function signIn(username, password) {
  const body = `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`;
  const res = await localRaw('POST', '/sign-in', { headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body });
  const token = cookieValue(res.headers, 'basement_session');
  if (res.status !== 303 || !token) throw new Error(`sign-in failed status=${res.status} body=${res.body.slice(0, 300)}`);
  return token;
}

const sessionToken = await signIn(creds.username, creds.password);
const historyRes = await localRaw('GET', '/api/history?view=conversation', {
  headers: signedHeaders('GET', '/api/history?view=conversation', '', sessionToken)
});
const hist = JSON.parse(historyRes.body);
console.log('history', historyRes.status, 'keys', Object.keys(hist), 'messages', (hist.messages || []).length);
for (const m of (hist.messages || []).slice(-limit)) {
  const text = (m.content || m.text || '').replace(/\s+/g, ' ').slice(0, Number(process.env.BASEMENT_READ_CHARS || 700));
  console.log(`${m.id}|${m.at || m.created_at || ''}|${m.origin || m.role || ''}|${text}`);
}
