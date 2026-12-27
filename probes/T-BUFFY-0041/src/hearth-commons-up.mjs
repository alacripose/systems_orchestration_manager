// Posts one Hearth start row to the Basement Chat commons when Hearth's account file exists.
// Run from the Hearth unit as ExecStartPost. Absent account logs one line and exits 0.
import { existsSync, readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createPrivateKey, randomBytes, sign } from 'node:crypto';

const args = process.argv.slice(2);
function opt(name, fallback) {
  const at = args.indexOf(name);
  return at >= 0 && at + 1 < args.length ? args[at + 1] : fallback;
}
const secret = opt('--secret', '/srv/external-family-chat-sandbox/secret');
const port = opt('--port', '8444');
const accountPath = opt('--account', secret + '/commons-account.json');
if (!existsSync(accountPath)) {
  console.log('commons-account-absent ' + accountPath);
  process.exit(0);
}
let account;
try {
  account = JSON.parse(readFileSync(accountPath, 'utf8'));
} catch (e) {
  console.log('commons-account-unreadable ' + accountPath);
  process.exit(0);
}
if (!account.private_key_pem || !account.fingerprint || !account.session) {
  console.log('commons-account-incomplete ' + accountPath);
  process.exit(0);
}
const keyPresent = existsSync(secret + '/tokenrouter.key');
const text = 'Hearth is up on port ' + port + '. The TokenRouter key is ' + (keyPresent ? 'present.' : 'absent.');
const turn = 't-' + randomBytes(12).toString('hex');
const body = JSON.stringify({ text, turn });
const key = createPrivateKey(account.private_key_pem);
const signature = sign(null, Buffer.from('POST\n/api/chat\n\n' + body, 'utf8'), key).toString('base64');
const now = String(Math.floor(Date.now() / 1000));
const nonce = randomBytes(16).toString('hex');
const curl = spawnSync('/usr/bin/curl', [
  '-sk', '-m', '30', '-X', 'POST',
  '-H', 'Content-Type: application/json',
  '-H', 'X-Basement-Signature: ' + signature,
  '-H', 'X-Basement-Time: ' + now,
  '-H', 'X-Basement-Nonce: ' + nonce,
  '-H', 'X-Basement-Key: ' + account.fingerprint,
  '-H', 'Cookie: ' + account.session,
  '--data-binary', body,
  'https://127.0.0.1:8443/api/chat'
], { encoding: 'utf8', timeout: 40000 });
console.log('commons-up turn=' + turn + ' exit=' + curl.status + ' body=' + String(curl.stdout || '').slice(0, 300));
process.exit(0);
