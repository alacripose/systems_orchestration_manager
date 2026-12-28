// Removes one named file through the office door's remove route.
// Usage: node probes/T-BUFFY-0044/remove.mjs <label> <project-relative path>
import { readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { resolve, join } from 'node:path';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const dir = 'probes/T-BUFFY-0044/evidence';
const label = process.argv[2];
const rel = process.argv[3];
const abs = resolve(rel);
const ticket = 'T-BUFFY-0044 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager';
const hashed = spawnSync(DOOR, ['hash', abs], { env, maxBuffer: 1024 * 1024 });
const digest = String(hashed.stdout || '').trim().split(/\s+/).find((w) => w.startsWith('blake3:'));
if (!digest) { console.log('HASH_FAILED ' + abs + ' ' + hashed.status + ' ' + String(hashed.stderr).slice(0, 200)); process.exit(1); }
const claim = 'remove|' + abs + '|' + digest + '|' + ticket;
const claimPath = join(dir, label + '.remove-claim.txt');
const proofPath = join(dir, label + '.remove-proof.json');
writeFileSync(claimPath, claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', claimPath, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) { console.log('SIGN_FAILED ' + signed.status + ' ' + String(signed.stderr).slice(0, 200)); process.exit(1); }
writeFileSync(proofPath, signed.stdout);
const result = spawnSync(DOOR, ['remove', '--path', abs, '--ticket', ticket, '--proof', proofPath], { env, maxBuffer: 16 * 1024 * 1024 });
writeFileSync(join(dir, label + '.remove-result.json'), String(result.stdout || '') + String(result.stderr || ''));
let parsed = {};
try { parsed = JSON.parse(String(result.stdout || '{}')); } catch {}
console.log('label=' + label + ' held=' + parsed.held + ' path=' + parsed.path + ' bytes=' + parsed.bytes + ' refusal=' + (parsed.refusal || '') + (parsed.detail ? ' detail=' + parsed.detail : ''));
