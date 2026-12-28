// Send one signed /api/chat request to the local stand-in with a deliberately broken signature, to prove
// the stand-in refuses it with the real server's 401 signature-invalid shape. Test-only; never prints the key.
import { readFileSync } from 'node:fs';
import { createHash, createPrivateKey, sign } from 'node:crypto';

const [url, accountPath, bodyJson] = process.argv.slice(2);
if (!url || !accountPath || !bodyJson) {
  console.error('usage: node outbox-bad-signature.mjs <url> <account.json> <body-json>');
  process.exit(2);
}
const account = JSON.parse(readFileSync(accountPath, 'utf8'));
const privateKey = createPrivateKey(account.private_key_pem);
const spki = createHash('sha256').update(
  (await import('node:crypto')).createPublicKey(privateKey).export({ type: 'spki', format: 'der' }),
).digest('hex');
const canonical = 'POST\n/api/chat\n\n' + bodyJson;
const good = sign(null, Buffer.from(canonical, 'utf8'), privateKey).toString('base64');
// Flip the first base64 character so the signature is well formed but wrong.
const tampered = (good[0] === 'A' ? 'B' : 'A') + good.slice(1);
const response = await fetch(url, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Cookie: account.session,
    'X-Basement-Signature': tampered,
    'X-Basement-Time': String(Math.floor(Date.now() / 1000)),
    'X-Basement-Nonce': (await import('node:crypto')).randomBytes(16).toString('hex'),
    'X-Basement-Key': spki,
  },
  body: bodyJson,
});
console.log(JSON.stringify({ status: response.status, body: await response.text() }));
