// Runs one read-only command on the Debian host through the office door's debian-run route.
// Usage: node probes/T-BUFFY-0035/drun.mjs <label> <program> [args...]
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { randomBytes } from 'node:crypto';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const dir = 'probes/T-BUFFY-0035/evidence';
mkdirSync(dir, { recursive: true });
const label = process.argv[2] || ('run-' + randomBytes(4).toString('hex'));
const program = process.argv[3];
const words = process.argv.slice(4);
const ticket = process.env.TICKET || 'T-BUFFY-0035@debian';
const claim = 'debian-run|192.168.0.15|' + [program, ...words].join(' ') + '|' + ticket;
const claimPath = dir + '/' + label + '.claim.txt';
const proofPath = dir + '/' + label + '.proof.json';
writeFileSync(claimPath, claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', claimPath, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) {
  console.error('SIGN_FAILED ' + signed.status + ' ' + String(signed.stderr));
  process.exit(1);
}
writeFileSync(proofPath, signed.stdout);
const runArgs = ['debian-run', '--program', program, '--ticket', ticket, '--proof', proofPath];
for (const word of words) runArgs.push('--arg', word);
const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const result = spawnSync(DOOR, runArgs, { env, maxBuffer: 64 * 1024 * 1024 });
const out = 'AT=' + at + ' EXIT=' + result.status + '\n' + String(result.stdout || '') + String(result.stderr || '');
const outPath = dir + '/' + label + '.result.json';
writeFileSync(outPath, out);
const parsed = JSON.parse(String(result.stdout || '{}'));
console.log('label=' + label + ' at=' + at + ' held=' + parsed.held + ' exit=' + parsed.exit + ' refusal=' + (parsed.refusal || '') + ' bytes=' + (parsed.returned_bytes || 0));
if (parsed.stdout) console.log(String(parsed.stdout).slice(0, 4000));
if (parsed.stderr) console.error('STDERR: ' + String(parsed.stderr).slice(0, 1000));
