// Generates Hearth's commons signing keypair inside the sandbox secret folder.
// Prints only the fingerprint and public key, never the private key.
import { generateKeyPairSync, createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';

const dir = '/srv/external-family-chat-sandbox/secret';
const { publicKey, privateKey } = generateKeyPairSync('ed25519');
const privatePem = privateKey.export({ type: 'pkcs8', format: 'pem' });
const publicPem = publicKey.export({ type: 'spki', format: 'pem' });
const spki = publicKey.export({ type: 'spki', format: 'der' });
const fingerprint = createHash('sha256').update(spki).digest('hex');
writeFileSync(dir + '/hearth-commons-private.pem', privatePem, { mode: 0o600 });
writeFileSync(dir + '/hearth-commons-public.pem', publicPem, { mode: 0o644 });
const account = { private_key_pem: privatePem, fingerprint, session: '' };
writeFileSync(dir + '/commons-account.json', JSON.stringify(account, null, 2) + '\n', { mode: 0o600 });
console.log(JSON.stringify({
  held: true,
  fingerprint,
  public_key_pem: publicPem,
  files: ['hearth-commons-private.pem', 'hearth-commons-public.pem', 'commons-account.json'],
  account_session_empty: true
}, null, 2));
