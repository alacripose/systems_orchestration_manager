// Outside checks across the Hearth quick tunnel. Keeps cookies in memory only.
// Usage: node probes/T-BUFFY-0041/tunnel-check.mjs <base-url> <invite-token> <out.json>
import https from 'node:https';
import { writeFileSync } from 'node:fs';
import { createHash, createPrivateKey, generateKeyPairSync, randomBytes, sign } from 'node:crypto';

const [base, invite, outPath] = process.argv.slice(2);
if (!base || !invite || !outPath) {
  console.log('usage: tunnel-check.mjs <base-url> <invite-token> <out.json>');
  process.exit(1);
}
const baseUrl = new URL(base);
function req(method, path, { body = null, headers = {}, cookie = '' } = {}) {
  return new Promise((resolve, reject) => {
    const payload = body == null ? null : Buffer.from(body, 'utf8');
    const h = { ...headers };
    if (payload) h['Content-Length'] = payload.length;
    if (cookie) h['Cookie'] = cookie;
    const started = Date.now();
    const r = https.request({
      hostname: baseUrl.hostname, port: 443, path, method, headers: h, rejectUnauthorized: false, timeout: 30000
    }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => {
        const text = Buffer.concat(chunks).toString('utf8');
        resolve({ status: res.statusCode, ms: Date.now() - started, headers: res.headers, body: text });
      });
    });
    r.on('timeout', () => r.destroy(new Error('timeout')));
    r.on('error', reject);
    if (payload) r.write(payload);
    r.end();
  });
}
const report = { base, at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), checks: [] };
function add(name, res, extra = {}) {
  report.checks.push({
    name, status: res.status, ms: res.ms,
    content_type: res.headers['content-type'] || '',
    content_length: res.headers['content-length'] || '',
    transfer_encoding: res.headers['transfer-encoding'] || '',
    connection: res.headers['connection'] || '',
    set_cookie: res.headers['set-cookie'] ? res.headers['set-cookie'].map((c) => c.split(';')[0].split('=')[0]).join(',') : '',
    location: res.headers['location'] || '',
    body_excerpt: String(res.body || '').slice(0, 700), ...extra
  });
}
try {
  add('home', await req('GET', '/'));
  const signupPage = await req('GET', '/sign-up?invite=' + encodeURIComponent(invite));
  add('sign-up-prefill', signupPage, {
    token_prefilled: signupPage.body.includes('value="' + invite + '"'),
    relative_form_action: signupPage.body.includes('action="/sign-up"'),
    absolute_host_absent: !signupPage.body.includes(baseUrl.hostname)
  });
  const noInvite = await req('POST', '/sign-up', {
    body: 'username=peach&password=CorrectHorseBattery1!&confirm=CorrectHorseBattery1!',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  });
  add('sign-up-no-invite', noInvite);
  const form = 'invite=' + encodeURIComponent(invite) + '&username=invite-probe&password=CorrectHorseBattery1!&confirm=CorrectHorseBattery1!';
  const first = await req('POST', '/sign-up', {
    body: form, headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  });
  add('sign-up-with-invite', first);
  const setCookie = (first.headers['set-cookie'] || []).find((c) => c.startsWith('hearth_session=')) || '';
  const cookie = setCookie.split(';')[0];
  report.session_cookie_present = cookie.startsWith('hearth_session=');
  const replay = await req('POST', '/sign-up', {
    body: form, headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  });
  add('sign-up-replay', replay);
  if (report.session_cookie_present) {
    const { publicKey, privateKey } = generateKeyPairSync('ed25519');
    const spki = publicKey.export({ type: 'spki', format: 'der' });
    const signingKey = spki.toString('base64');
    const fingerprint = createHash('sha256').update(spki).digest('hex');
    const keyBody = JSON.stringify({ signing_key: signingKey });
    const keySig = sign(null, Buffer.from('POST\n/api/session/key\n\n' + keyBody, 'utf8'), privateKey).toString('base64');
    const keyRes = await req('POST', '/api/session/key', {
      body: keyBody, cookie,
      headers: {
        'Content-Type': 'application/json',
        'X-Basement-Signature': keySig,
        'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
        'X-Basement-Nonce': randomBytes(16).toString('hex'),
        'X-Basement-Key': fingerprint
      }
    });
    add('session-key', keyRes);
    const chatBody = JSON.stringify({ text: 'Tunnel streaming check.' });
    const chatSig = sign(null, Buffer.from('POST\n/api/chat\n\n' + chatBody, 'utf8'), privateKey).toString('base64');
    const chatRes = await req('POST', '/api/chat', {
      body: chatBody, cookie,
      headers: {
        'Content-Type': 'application/json',
        'X-Basement-Signature': chatSig,
        'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
        'X-Basement-Nonce': randomBytes(16).toString('hex'),
        'X-Basement-Key': fingerprint
      }
    });
    add('api-chat', chatRes, {
      sse_content_type: /text\/event-stream/i.test(chatRes.headers['content-type'] || ''),
      chunked_transfer: /chunked/i.test(chatRes.headers['transfer-encoding'] || '')
    });
  }
  add('health', await req('GET', '/health'));
} catch (e) {
  report.error = String(e && e.stack || e);
}
writeFileSync(outPath, JSON.stringify(report, null, 2));
for (const c of report.checks) {
  console.log(c.name + ' status=' + c.status + ' ms=' + c.ms + ' ct=' + c.content_type + ' cl=' + c.content_length + ' te=' + c.transfer_encoding + ' conn=' + c.connection + (c.token_prefilled !== undefined ? ' prefill=' + c.token_prefilled + ' relative=' + c.relative_form_action + ' host_absent=' + c.absolute_host_absent : '') + (c.sse_content_type !== undefined ? ' sse=' + c.sse_content_type + ' chunked=' + c.chunked_transfer : ''));
  console.log('  body: ' + c.body_excerpt.replace(/\s+/g, ' ').slice(0, 260));
}
if (report.error) console.log('ERROR ' + report.error);
