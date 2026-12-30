// Writes one local file to the Debian host through the door's debian-write route.
// Usage: node probes/T-BUFFY-0042/dw.mjs <label> <local file> <absolute remote path>
import { readFileSync, writeFileSync, statSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const dir = 'probes/T-BUFFY-0042/evidence';
const label = process.argv[2];
const local = process.argv[3];
const remote = process.argv[4];
const ticket = 'T-BUFFY-0042@debian';
const bytes = readFileSync(local);
const size = statSync(local).size;
const hashed = spawnSync(DOOR, ['hash', local], { env, maxBuffer: 1024 * 1024 });
const digest = String(hashed.stdout || '').trim().split(/\s+/)[0];
if (!/^blake3:[0-9a-f]{64}$/.test(digest)) {
  console.log('HASH_FAILED ' + hashed.status + ' ' + String(hashed.stdout) + String(hashed.stderr));
  process.exit(1);
}
const claim = 'debian-write|192.168.0.15|' + remote + '|' + digest + '|' + size + '|' + ticket;
const claimPath = dir + '/' + label + '.claim.txt';
const proofPath = dir + '/' + label + '.proof.json';
writeFileSync(claimPath, claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', claimPath, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) {
  console.log('SIGN_FAILED ' + signed.status + ' ' + String(signed.stderr));
  process.exit(1);
}
writeFileSync(proofPath, signed.stdout);
const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const result = spawnSync(DOOR, ['debian-write', '--path', remote, '--ticket', ticket, '--proof', proofPath], { env, input: bytes, maxBuffer: 64 * 1024 * 1024 });
const out = 'AT=' + at + ' REMOTE=' + remote + ' DIGEST=' + digest + ' BYTES=' + size + ' EXIT=' + result.status + '\n' + String(result.stdout || '') + String(result.stderr || '');
writeFileSync(dir + '/' + label + '.result.json', out);
let parsed = {};
try { parsed = JSON.parse(String(result.stdout || '{}')); } catch {}
console.log('label=' + label + ' at=' + at + ' held=' + parsed.held + ' remote=' + remote + ' bytes=' + parsed.bytes + ' digest=' + parsed.digest + ' refusal=' + (parsed.refusal || '') + (parsed.detail ? ' detail=' + parsed.detail : ''));
if (parsed.held !== true) console.log(out.slice(0, 1200));
