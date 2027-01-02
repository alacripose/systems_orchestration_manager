// T-BUFFY-0128: writes one local file to the Debian host through the door's debian-write route.
// Usage: node probes/T-BUFFY-0128/dw.mjs <label> <local file> <absolute remote path>
import { readFileSync, writeFileSync, statSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const DOOR = ROOT + '/orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: ROOT, MSYS2_ARG_CONV_EXCL: '*' };
const dir = ROOT + '/probes/T-BUFFY-0128/claims';
mkdirSync(dir, { recursive: true });
const label = process.argv[2];
const local = process.argv[3];
const remote = process.argv[4];
const token = 'T-BUFFY-0128 agents=blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6@systems_orchestration_manager';
const bytes = readFileSync(local);
const size = statSync(local).size;
const hashed = spawnSync(DOOR, ['hash', local], { env, maxBuffer: 1024 * 1024 });
const digest = String(hashed.stdout || '').trim().split(/\s+/)[0];
if (!/^blake3:[0-9a-f]{64}$/.test(digest)) {
  console.log('HASH_FAILED ' + hashed.status + ' ' + String(hashed.stdout) + String(hashed.stderr));
  process.exit(1);
}
const claim = 'debian-write|192.168.0.15|' + remote + '|' + digest + '|' + size + '|' + token;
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
const result = spawnSync(DOOR, ['debian-write', '--path', remote, '--ticket', token, '--proof', proofPath], { env, input: bytes, maxBuffer: 64 * 1024 * 1024 });
const out = 'AT=' + at + ' REMOTE=' + remote + ' DIGEST=' + digest + ' BYTES=' + size + ' EXIT=' + result.status + '\n' + String(result.stdout || '') + String(result.stderr || '');
writeFileSync(ROOT + '/probes/T-BUFFY-0128/evidence/' + label + '.result.json', out);
let parsed = {};
try { parsed = JSON.parse(String(result.stdout || '{}')); } catch {}
console.log('label=' + label + ' at=' + at + ' held=' + parsed.held + ' remote=' + remote + ' bytes=' + parsed.bytes + ' digest=' + parsed.digest + ' refusal=' + (parsed.refusal || '') + (parsed.detail ? ' detail=' + parsed.detail : ''));
if (parsed.held !== true) console.log(out.slice(0, 1200));
process.exit(parsed.held === true ? 0 : 1);
