// Proves the served PWA files and one real signed request after the tail/rank/sw fix.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import https from 'node:https';

const LANE = path.resolve('probes/T-SABLE-0052');
const ACCOUNT = path.join(LANE, 'sable-basement-account');
const OUT = path.join(LANE, 'pwa-paint-fix-proof.json');
const HOST = '192.168.0.15';
const PORT = 8443;
const creds = JSON.parse(fs.readFileSync(path.join(ACCOUNT, 'credentials.json'), 'utf8'));
const privateKey = crypto.createPrivateKey(fs.readFileSync(path.join(ACCOUNT, 'signing-key.pem'), 'utf8'));

function raw(method, pathAndQuery, { headers = {}, body = '', timeout = 30000 } = {}) {
  return new Promise((resolve, reject) => {
    const finalHeaders = { ...headers };
    if (body && !finalHeaders['Content-Length']) finalHeaders['Content-Length'] = Buffer.byteLength(body);
    const req = https.request({ host: HOST, port: PORT, path: pathAndQuery, method, headers: finalHeaders, rejectUnauthorized: false, timeout }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => {
        const buf = Buffer.concat(chunks);
        resolve({ status: res.statusCode, headers: res.headers, body: buf.toString('utf8') });
      });
    });
    req.on('error', reject);
    req.setTimeout(timeout, () => req.destroy(new Error('request-timeout')));
    if (body) req.write(body);
    req.end();
  });
}
function cookieValue(headers, name) {
  for (const rawCookie of headers['set-cookie'] || []) {
    const m = new RegExp('(?:^|;\\s*)' + name + '=([^;]+)').exec(rawCookie);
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
    'X-Basement-Key': creds.fingerprint,
    'Accept': '*/*'
  };
  if (sessionToken) headers['Cookie'] = `basement_session=${sessionToken}`;
  if (body) headers['Content-Type'] = 'application/json';
  return headers;
}
async function sget(p, token) {
  const res = await raw('GET', p, { headers: signedHeaders('GET', p, '', token) });
  const digest = 'sha256:' + crypto.createHash('sha256').update(Buffer.from(res.body, 'utf8')).digest('hex');
  return { status: res.status, headers: res.headers, body: res.body, digest };
}
async function signIn() {
  const body = `username=${encodeURIComponent(creds.username)}&password=${encodeURIComponent(creds.password)}`;
  const res = await raw('POST', '/sign-in', { headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body });
  const token = cookieValue(res.headers, 'basement_session');
  if (res.status !== 303 || !token) throw new Error('sign-in failed ' + res.status);
  return token;
}

const token = await signIn();
const me = await sget('/api/me', token);
const ranks = await sget('/ranks.json', token);
const app = await sget('/app.js', token);
const sw = await sget('/sw.js', token);
const hist = await sget('/api/history?view=conversation', token);
const histRows = hist.status === 200 ? (JSON.parse(hist.body).messages || []) : [];
const ranksJson = ranks.status === 200 ? JSON.parse(ranks.body) : {};
const meJson = me.status === 200 ? JSON.parse(me.body) : {};
const header = (h) => h['cache-control'] || '';
const checks = {
  signed_me_200_sable_private_officer: me.status === 200 && meJson.username === 'sable' && meJson.role === 'private officer',
  ranks_json_no_long_cache: ranks.status === 200 && /no-cache|no-store/i.test(header(ranks.headers)) && !/max-age/i.test(header(ranks.headers)),
  ranks_json_sable_private_officer: ranksJson && ranksJson.ranks && ranksJson.ranks.sable === 'Private Officer',
  app_js_no_long_cache: app.status === 200 && /no-cache|no-store/i.test(header(app.headers)) && !/max-age/i.test(header(app.headers)),
  app_js_fetches_ranks_and_calls_speaker_rank: app.body.includes("fetch('/ranks.json'") && app.body.includes('speakerRank(') && app.body.includes('function loadRanks'),
  app_js_tail_partner_only_while_busy: app.body.includes('const partnerOnly = busy || !!activeTurn;') && app.body.includes('if (partnerOnly && !isPartner) continue;'),
  app_js_tail_interval_runs_while_busy: !app.body.includes('if (!historyLoaded || busy || activeTurn) return;') && app.body.includes('if (!historyLoaded) return;'),
  app_js_sw_registration_update: app.body.includes('registration.update()'),
  sw_js_no_long_cache: sw.status === 200 && /no-cache|no-store/i.test(header(sw.headers)) && !/max-age/i.test(header(sw.headers)),
  sw_js_version_v28: sw.body.includes("const SHELL = 'basement-chat-v28';"),
  sw_js_skip_waiting_and_claim: sw.body.includes('self.skipWaiting();') && sw.body.includes('self.clients.claim();'),
  sw_js_never_cached: sw.body.includes("UNCACHED = ['/sw.js'"),
  history_has_signed_rows_25268_25281_25286: [25268, 25281, 25286].every((id) => histRows.some((m) => Number(m.id) === id)),
  served_app_matches_lane: app.digest === 'sha256:' + crypto.createHash('sha256').update(fs.readFileSync(path.join(LANE, 'identity-fix/app-live.js'))).digest('hex'),
  served_sw_matches_lane: sw.digest === 'sha256:' + crypto.createHash('sha256').update(fs.readFileSync(path.join(LANE, 'identity-fix/sw-live.js'))).digest('hex')
};
const result = {
  measured_at_utc: new Date().toISOString(),
  route: 'https://192.168.0.15:8443',
  signed_request: { method: 'GET', path: '/api/me', status: me.status, body: meJson },
  served: {
    ranks: { status: ranks.status, bytes: Buffer.byteLength(ranks.body), digest: ranks.digest, cache_control: header(ranks.headers), body: ranksJson },
    app: { status: app.status, bytes: Buffer.byteLength(app.body), digest: app.digest, cache_control: header(app.headers) },
    sw: { status: sw.status, bytes: Buffer.byteLength(sw.body), digest: sw.digest, cache_control: header(sw.headers), shell: (sw.body.match(/const SHELL = '[^']+'/) || [''])[0] },
    history: { status: hist.status, has_rows: [25268, 25281, 25286].map((id) => ({ id, present: histRows.some((m) => Number(m.id) === id) })) }
  },
  checks,
  held: Object.values(checks).every(Boolean)
};
fs.writeFileSync(OUT, JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
