// Revokes Wick's old Basement Chat session at source, proves the old cookie is refused,
// signs in again for a fresh session and keeps all sensitive claim files in probes/T-BUFFY-0044/private/.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createPrivateKey, randomBytes, sign } from 'node:crypto';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const priv = 'probes/T-BUFFY-0044/private';
mkdirSync(priv, { recursive: true });
const old = JSON.parse(readFileSync('probes/T-BUFFY-0024/pwa-account.json', 'utf8'));
const oldCookie = old.session;
const key = createPrivateKey(old.private_key_pem);
const summary = { at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), steps: [] };
const sleep = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);

function run(label, argv, ticket) {
  const claim = 'debian-run|192.168.0.15|' + argv.join(' ') + '|' + ticket;
  const cp = priv + '/' + label + '.claim.txt';
  const pp = priv + '/' + label + '.proof.json';
  writeFileSync(cp, claim);
  const signed = spawnSync(DOOR, ['envelope', 'sign', cp, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
  if (signed.status !== 0) throw new Error('sign failed ' + label + ': ' + String(signed.stderr).slice(0, 200));
  writeFileSync(pp, signed.stdout);
  const args = ['debian-run', '--program', argv[0], '--ticket', ticket, '--proof', pp];
  for (const word of argv.slice(1)) args.push('--arg', word);
  const res = spawnSync(DOOR, args, { env, maxBuffer: 64 * 1024 * 1024 });
  writeFileSync(priv + '/' + label + '.result.json', String(res.stdout || '') + String(res.stderr || ''));
  let parsed = {};
  try { parsed = JSON.parse(String(res.stdout || '{}')); } catch {}
  return parsed;
}

function signedGetMe(cookie, nonce) {
  const canonical = 'GET\n/api/me\n\n';
  const signature = sign(null, Buffer.from(canonical, 'utf8'), key).toString('base64');
  const now = String(Math.floor(Date.now() / 1000));
  return [
    '/usr/bin/curl', '-sk', '-m', '60', '-i',
    '-H', 'X-Basement-Signature: ' + signature,
    '-H', 'X-Basement-Time: ' + now,
    '-H', 'X-Basement-Nonce: ' + nonce,
    '-H', 'X-Basement-Key: ' + old.fingerprint,
    '-H', 'Cookie: ' + cookie,
    'https://127.0.0.1:8443/api/me'
  ];
}

function parseCurl(out) {
  const text = String(out || '');
  const m = text.match(/HTTP\/[0-9.]+\s+(\d+)/);
  const status = m ? Number(m[1]) : 0;
  const split = text.search(/\r?\n\r?\n/);
  const body = split >= 0 ? text.slice(split).replace(/\r/g, '').trim() : '';
  let refusal = '';
  try { const j = JSON.parse(body.slice(body.indexOf('{'))); refusal = j.refused || ''; } catch {}
  return { status, refusal };
}

// 1. Revoke the old session at source. /api/signout needs no signature and revokes the cookie row by hash.
const so = run('cookie-signout', ['/usr/bin/curl', '-sk', '-m', '60', '-i', '-X', 'POST', '-H', 'Cookie: ' + oldCookie, 'https://127.0.0.1:8443/api/signout'], 'T-BUFFY-0044@debian');
const soHttp = parseCurl(so.stdout || '');
summary.steps.push({ name: 'signout', held: so.held === true, exit: so.exit ?? null, http: soHttp.status, refusal: so.refusal || null });

// 2. Prove the old cookie cannot sign an authenticated request now.
for (let attempt = 1; attempt <= 4; attempt++) {
  const oldCheck = parseCurl(run('cookie-old-me-' + attempt, signedGetMe(oldCookie, randomBytes(16).toString('hex')), 'T-BUFFY-0044@debian').stdout || '');
  summary.steps.push({ name: 'old-cookie-check', attempt, http: oldCheck.status, refusal: oldCheck.refusal || null, refused: oldCheck.status === 401 });
  if (oldCheck.status === 401) break;
  sleep(3000);
}
const oldStatus = summary.steps.filter((s) => s.name === 'old-cookie-check').map((s) => s.http).pop();

// 3. Sign in again for a new session cookie. The response header is parsed, never printed.
let cookieMatch = null;
let siStatus = 0;
for (let attempt = 1; attempt <= 5; attempt++) {
  const si = run('cookie-signin-' + attempt, [
    '/usr/bin/curl', '-sk', '-m', '60', '-i', '-X', 'POST',
    '--data-urlencode', 'username=' + old.username,
    '--data-urlencode', 'password=' + old.password,
    'https://127.0.0.1:8443/sign-in'
  ], 'T-BUFFY-0044@debian');
  const siText = String(si.stdout || '');
  const statusMatch = siText.match(/HTTP\/[0-9.]+\s+(\d+)/);
  siStatus = statusMatch ? Number(statusMatch[1]) : 0;
  cookieMatch = siText.match(/set-cookie:\s*(basement_session=[0-9a-f]+)/i);
  summary.steps.push({ name: 'signin', attempt, held: si.held === true, http: siStatus, newCookie: !!cookieMatch, cookieLen: cookieMatch ? cookieMatch[1].length : 0 });
  if (cookieMatch) break;
  sleep(3000);
}
if (!cookieMatch) {
  summary.ok = false;
  summary.detail = 'sign-in returned no new session cookie';
  writeFileSync('probes/T-BUFFY-0044/evidence/cookie-rotation-summary.json', JSON.stringify(summary, null, 2) + '\n');
  console.log(JSON.stringify(summary));
  process.exit(1);
}
const newSession = cookieMatch[1];
const newAccount = { ...old, session: newSession, rotated_at: summary.at };
writeFileSync(priv + '/account.json', JSON.stringify(newAccount, null, 2) + '\n');

// 4. Prove the new session works with a signed /api/me request.
const newCheck = parseCurl(run('cookie-new-me', signedGetMe(newSession, randomBytes(16).toString('hex')), 'T-BUFFY-0044@debian').stdout || '');
summary.steps.push({ name: 'new-cookie-check', http: newCheck.status, refusal: newCheck.refusal || null, works: newCheck.status === 200 });
summary.ok = oldStatus === 401 && newCheck.status === 200;
writeFileSync('probes/T-BUFFY-0044/evidence/cookie-rotation-summary.json', JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify(summary));
if (!summary.ok) process.exit(1);
