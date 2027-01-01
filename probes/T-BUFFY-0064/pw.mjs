// Writes one project file through the office door's write route.
// Usage: node probes/T-BUFFY-0064/pw.mjs <label> <local file> <project-relative path>
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { resolve, join } from 'node:path';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const dir = 'probes/T-BUFFY-0064/evidence';
const label = process.argv[2];
const local = process.argv[3];
const rel = process.argv[4];
const abs = resolve(rel);
const ticket = 'T-BUFFY-0064 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager';
mkdirSync(dir, { recursive: true });
const bytes = readFileSync(local);
const hashed = spawnSync(DOOR, ['hash', local], { env, maxBuffer: 1024 * 1024 });
const digest = String(hashed.stdout || '').trim().split(/\s+/).find((w) => w.startsWith('blake3:'));
if (!digest) {
  console.log('HASH_FAILED ' + hashed.status + ' ' + String(hashed.stdout) + String(hashed.stderr));
  process.exit(1);
}
const claim = 'write|' + abs + '|' + digest + '|' + ticket;
const claimPath = join(dir, label + '.write-claim.txt');
const proofPath = join(dir, label + '.write-proof.json');
writeFileSync(claimPath, claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', claimPath, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) {
  console.log('SIGN_FAILED ' + signed.status + ' ' + String(signed.stderr));
  process.exit(1);
}
writeFileSync(proofPath, signed.stdout);
const result = spawnSync(DOOR, ['write', '--path', abs, '--ticket', ticket, '--proof', proofPath], { env, input: bytes, maxBuffer: 64 * 1024 * 1024 });
writeFileSync(join(dir, label + '.write-result.json'), String(result.stdout || '') + String(result.stderr || ''));
let parsed = {};
try { parsed = JSON.parse(String(result.stdout || '{}')); } catch {}
console.log('label=' + label + ' held=' + parsed.held + ' path=' + parsed.path + ' digest=' + parsed.digest + ' refusal=' + (parsed.refusal || '') + (parsed.detail ? ' detail=' + parsed.detail : ''));
if (parsed.held !== true) console.log(String(result.stdout || '').slice(0, 1200));
