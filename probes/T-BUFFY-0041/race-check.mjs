// Checks expired invite refusal and two concurrent sign-ups on one invite across the tunnel.
// Usage: node probes/T-BUFFY-0041/race-check.mjs <base-url> <expired-token> <race-token> <out.json>
import https from 'node:https';
import { writeFileSync } from 'node:fs';

const [base, expiredToken, raceToken, outPath] = process.argv.slice(2);
if (!base || !expiredToken || !raceToken || !outPath) {
  console.log('usage: race-check.mjs <base-url> <expired-token> <race-token> <out.json>');
  process.exit(1);
}
const baseUrl = new URL(base);
function req(method, path, { body = null, headers = {} } = {}) {
  return new Promise((resolve, reject) => {
    const payload = body == null ? null : Buffer.from(body, 'utf8');
    const h = { ...headers };
    if (payload) h['Content-Length'] = payload.length;
    const started = Date.now();
    const r = https.request({
      hostname: baseUrl.hostname, port: 443, path, method, headers: h, rejectUnauthorized: false, timeout: 30000
    }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolve({
        status: res.statusCode, ms: Date.now() - started, headers: res.headers,
        body: Buffer.concat(chunks).toString('utf8')
      }));
    });
    r.on('timeout', () => r.destroy(new Error('timeout')));
    r.on('error', reject);
    if (payload) r.write(payload);
    r.end();
  });
}
const report = { base, at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), checks: [] };
try {
  const expiredForm = 'invite=' + encodeURIComponent(expiredToken) + '&username=invite-expired&password=CorrectHorseBattery1!&confirm=CorrectHorseBattery1!';
  const expired = await req('POST', '/sign-up', {
    body: expiredForm, headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  });
  report.checks.push({
    name: 'sign-up-expired', status: expired.status, ms: expired.ms,
    refusal: (expired.body.match(/invite-(required|used|expired)[^<]*/) || [''])[0],
    location: expired.headers.location || ''
  });
  const formA = 'invite=' + encodeURIComponent(raceToken) + '&username=invite-race&password=RacePasswordA1!&confirm=RacePasswordA1!';
  const formB = 'invite=' + encodeURIComponent(raceToken) + '&username=invite-race&password=RacePasswordB2!&confirm=RacePasswordB2!';
  const headers = { 'Content-Type': 'application/x-www-form-urlencoded' };
  const [a, b] = await Promise.all([
    req('POST', '/sign-up', { body: formA, headers }),
    req('POST', '/sign-up', { body: formB, headers })
  ]);
  for (const [name, r] of [['race-a', a], ['race-b', b]]) {
    report.checks.push({
      name, status: r.status, ms: r.ms, location: r.headers.location || '',
      session_cookie: Boolean((r.headers['set-cookie'] || []).find((c) => c.startsWith('hearth_session='))),
      refusal: (r.body.match(/invite-(required|used|expired)|username-taken|password-[a-z-]+/) || [''])[0],
      body_excerpt: String(r.body || '').slice(0, 300)
    });
  }
} catch (e) {
  report.error = String(e && e.stack || e);
}
writeFileSync(outPath, JSON.stringify(report, null, 2));
for (const c of report.checks) console.log(c.name + ' status=' + c.status + ' ms=' + c.ms + ' location=' + c.location + ' refusal=' + (c.refusal || '') + ' cookie=' + (c.session_cookie === undefined ? '' : c.session_cookie));
if (report.error) console.log('ERROR ' + report.error);
