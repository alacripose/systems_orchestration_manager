// Reads the Basement Chat history through the door debian-run route with Wick's signed session.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createPrivateKey, randomBytes, sign } from 'node:crypto';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const account = JSON.parse(readFileSync('probes/T-BUFFY-0024/pwa-account.json', 'utf8'));
const key = createPrivateKey(account.private_key_pem);
const dir = 'probes/T-BUFFY-0040/commons';
const outFile = process.argv[2] || 'history.txt';
const query = 'view=conversation&limit=' + (process.argv[3] || '30');
const canonical = 'GET\n/api/history\n' + query + '\n';
const signature = sign(null, Buffer.from(canonical, 'utf8'), key).toString('base64');
const now = String(Math.floor(Date.now() / 1000));
const nonce = randomBytes(16).toString('hex');
const url = 'https://127.0.0.1:8443/api/history?' + query;
const argv = [
  '/usr/bin/curl', '-sk', '-m', '150',
  '-H', 'X-Basement-Signature: ' + signature,
  '-H', 'X-Basement-Time: ' + now,
  '-H', 'X-Basement-Nonce: ' + nonce,
  '-H', 'X-Basement-Key: ' + account.fingerprint,
  '-H', 'Cookie: ' + account.session,
  url
];
const ticket = 'T-BUFFY-0040@debian';
const claim = 'debian-run|192.168.0.15|' + argv.join(' ') + '|' + ticket;
writeFileSync(dir + '/claim-history.txt', claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', dir + '/claim-history.txt', 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) { console.log('SIGN_FAILED ' + signed.status + ' ' + String(signed.stderr)); process.exit(1); }
writeFileSync(dir + '/proof-history.json', signed.stdout);
const runArgs = ['debian-run', '--program', argv[0], '--ticket', ticket, '--proof', dir + '/proof-history.json'];
for (const word of argv.slice(1)) runArgs.push('--arg', word);
const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const result = spawnSync(DOOR, runArgs, { env, maxBuffer: 64 * 1024 * 1024 });
let out = 'AT=' + at + ' EXIT=' + result.status + '\n' + String(result.stdout || '') + String(result.stderr || '');
// The door prints a JSON envelope whose stdout carries the curl body. Keep the raw envelope and
// also write the decoded body when present.
writeFileSync(dir + '/' + outFile, out);
try {
  const envl = JSON.parse(String(result.stdout || ''));
  const body = envl.stdout || '';
  writeFileSync(dir + '/' + outFile + '.body', body);
  const parsed = JSON.parse(body);
  const msgs = parsed.messages || [];
  console.log('HTTP ' + envl.exit + ' rows=' + msgs.length + ' at=' + at);
  for (const m of msgs.slice(-12)) console.log('#' + m.id + ' ' + m.at + ' origin=' + (m.origin || m.role) + ' role=' + m.role + ' turn=' + (m.turn || '') + ' :: ' + String(m.content || '').replace(/\s+/g, ' ').slice(0, 220));
} catch (e) {
  console.log(out.slice(0, 1000));
}
