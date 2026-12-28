// Posts a Wick commons row through the door debian-run route to the local Basement Chat surface.
// Uses the fresh rotated account in probes/T-BUFFY-0044/private/account.json.
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createPrivateKey, randomBytes, sign } from 'node:crypto';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const account = JSON.parse(readFileSync('probes/T-BUFFY-0044/private/account.json', 'utf8'));
const key = createPrivateKey(account.private_key_pem);
const dir = 'probes/T-BUFFY-0044/commons';
const textFile = process.argv[2] || 'checkin-after.md';
const text = readFileSync(dir + '/' + textFile, 'utf8').trim();
const turn = 't-' + randomBytes(12).toString('hex');
const body = JSON.stringify({ text, turn });
const canonical = 'POST\n/api/chat\n\n' + body;
const signature = sign(null, Buffer.from(canonical, 'utf8'), key).toString('base64');
const now = String(Math.floor(Date.now() / 1000));
const nonce = randomBytes(16).toString('hex');
const url = 'https://127.0.0.1:8443/api/chat';
const argv = [
  '/usr/bin/curl', '-sk', '-m', '150', '-X', 'POST',
  '-H', 'Content-Type: application/json',
  '-H', 'X-Basement-Signature: ' + signature,
  '-H', 'X-Basement-Time: ' + now,
  '-H', 'X-Basement-Nonce: ' + nonce,
  '-H', 'X-Basement-Key: ' + account.fingerprint,
  '-H', 'Cookie: ' + account.session,
  '--data-binary', body,
  url
];
const ticket = 'T-BUFFY-0044@debian';
const claim = 'debian-run|192.168.0.15|' + argv.join(' ') + '|' + ticket;
writeFileSync(dir + '/claim-post.txt', claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', dir + '/claim-post.txt', 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) { console.log('SIGN_FAILED ' + signed.status + ' ' + String(signed.stderr).slice(0, 200)); process.exit(1); }
writeFileSync(dir + '/proof-post.json', signed.stdout);
const runArgs = ['debian-run', '--program', argv[0], '--ticket', ticket, '--proof', dir + '/proof-post.json'];
for (const word of argv.slice(1)) runArgs.push('--arg', word);
const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const result = spawnSync(DOOR, runArgs, { env, maxBuffer: 64 * 1024 * 1024 });
const out = 'AT=' + at + ' TURN=' + turn + ' EXIT=' + result.status + '\n' + String(result.stdout || '') + String(result.stderr || '');
writeFileSync(dir + '/post-result.json', out);
console.log('AT=' + at + ' TURN=' + turn + ' EXIT=' + result.status);
let parsed = {};
try { const envl = JSON.parse(String(result.stdout || '{}')); parsed = JSON.parse(String(envl.stdout || '{}')); } catch {}
if (parsed.refused) console.log('REFUSED ' + parsed.refused + ' ' + String(parsed.detail || '').slice(0, 150));
else console.log('POSTED ' + JSON.stringify(Object.keys(parsed)).slice(0, 200));
