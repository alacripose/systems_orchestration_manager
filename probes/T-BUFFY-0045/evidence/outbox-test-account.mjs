// Make one throwaway Ed25519 test account for the local outbox stand-in, in the real account shape:
// username, private_key_pem (PKCS#8), public_spki_b64, fingerprint (SHA-256 hex of the SPKI DER), and a
// test session cookie. Test-only. The caller passes the output path; the key is never printed.
import { createHash, generateKeyPairSync } from 'node:crypto';
import { writeFileSync } from 'node:fs';

const [output, username = 'Wick'] = process.argv.slice(2);
if (!output) {
  console.error('usage: node outbox-test-account.mjs <output.json> [username]');
  process.exit(2);
}
const { privateKey, publicKey } = generateKeyPairSync('ed25519');
const der = publicKey.export({ type: 'spki', format: 'der' });
const fingerprint = createHash('sha256').update(der).digest('hex');
const token = 'test-' + createHash('sha256').update(String(process.pid) + '|' + Date.now() + '|' + Math.random()).digest('hex').slice(0, 32);
const account = {
  username,
  password: 'test',
  private_key_pem: privateKey.export({ type: 'pkcs8', format: 'pem' }),
  public_spki_b64: der.toString('base64'),
  fingerprint,
  session: 'basement_session=' + token,
  created_at: '2026-12-28T00:00:00Z',
  rotated_at: '',
};
writeFileSync(output, JSON.stringify(account, null, 2));
console.log('test-account-written username=' + username + ' fingerprint_len=' + fingerprint.length);
