// Send one signed /api/chat request to the local stand-in with a chosen fault, to prove the stand-in's
// refusals. Modes: bad-signature (default), stale-time, replay. Test-only; never prints the key.
import { readFileSync } from 'node:fs';
import { createHash, createPrivateKey, createPublicKey, randomBytes, sign } from 'node:crypto';

const [url, accountPath, bodyJson, mode = 'bad-signature'] = process.argv.slice(2);
if (!url || !accountPath || !bodyJson) {
  console.error('usage: node outbox-bad-signature.mjs <url> <account.json> <body-json> [bad-signature|stale-time|replay]');
  process.exit(2);
}
const account = JSON.parse(readFileSync(accountPath, 'utf8'));
const privateKey = createPrivateKey(account.private_key_pem);
const spki = createHash('sha256').update(
  createPublicKey(privateKey).export({ type: 'spki', format: 'der' }),
).digest('hex');
const canonical = 'POST\n/api/chat\n\n' + bodyJson;
const good = sign(null, Buffer.from(canonical, 'utf8'), privateKey).toString('base64');
// Flip the first base64 character so the signature is well formed but wrong.
const tampered = (good[0] === 'A' ? 'B' : 'A') + good.slice(1);
const now = () => Math.floor(Date.now() / 1000);

async function send({ signature, time, nonce }) {
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Cookie: account.session,
      'X-Basement-Signature': signature,
      'X-Basement-Time': String(time),
      'X-Basement-Nonce': nonce,
      'X-Basement-Key': spki,
    },
    body: bodyJson,
  });
  return { status: response.status, body: await response.text() };
}

if (mode === 'stale-time') {
  const answer = await send({ signature: good, time: now() - 1000, nonce: randomBytes(16).toString('hex') });
  console.log(JSON.stringify(answer));
} else if (mode === 'replay') {
  const nonce = randomBytes(16).toString('hex');
  const first = await send({ signature: good, time: now(), nonce });
  const second = await send({ signature: good, time: now(), nonce });
  console.log(JSON.stringify({ ...second, first_status: first.status }));
} else if (mode === 'bad-signature') {
  const answer = await send({ signature: tampered, time: now(), nonce: randomBytes(16).toString('hex') });
  console.log(JSON.stringify(answer));
} else {
  console.error('unknown mode ' + mode);
  process.exit(2);
}
