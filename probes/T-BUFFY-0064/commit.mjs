// Commits only T-BUFFY-0064 paths through the office door with a dual-signed claim.
import { spawnSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const root = 'F:/Documents/systems_orchestration_manager';
const env = { ...process.env, DEVKIT_ROOT: root, MSYS2_ARG_CONV_EXCL: '*' };
const message = 'T-BUFFY-0064: Hearth live link, Wick civilian account and way in';
const ticket = 'T-BUFFY-0064';
const dir = 'probes/T-BUFFY-0064';
const paths = [
  'tickets/T-BUFFY-0064.md',
  'projects/external-family-chat/README.md',
  'logs/authority/2027-01-01-aveline-name-row.jsonl',
  'probes/T-BUFFY-0064/drun.mjs',
  'probes/T-BUFFY-0064/pw.mjs',
  'probes/T-BUFFY-0064/signup.mjs',
  'probes/T-BUFFY-0064/commit.mjs',
  'probes/T-BUFFY-0064/evidence/check-units.result.json',
  'probes/T-BUFFY-0064/evidence/addr.result.json',
  'probes/T-BUFFY-0064/evidence/health.json',
  'probes/T-BUFFY-0064/evidence/invite-add.result.json',
  'probes/T-BUFFY-0064/evidence/signup.result.json',
  'probes/T-BUFFY-0064/evidence/db-role.result.json',
  'probes/T-BUFFY-0064/evidence/invite-list.result.json',
];
const stageArgs = [];
for (const p of paths) stageArgs.push('--stage', p);
const base = ['commit', '--path', root, '--ticket', ticket, '--message', message, '--name', 'Aveline', '--email', 'aveline@family', ...stageArgs];
const first = spawnSync(DOOR, base, { cwd: root, env, encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
let parsed = {};
try { parsed = JSON.parse(first.stdout || '{}'); } catch {}
const claim = parsed.claim || '';
if (!claim) { console.log('NO_CLAIM ' + String(first.stdout || '').slice(0, 800) + String(first.stderr || '').slice(0, 400)); process.exit(1); }
writeFileSync(`${dir}/evidence/commit.claim.txt`, claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', `${dir}/evidence/commit.claim.txt`, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) { console.log('SIGN_FAILED ' + String(signed.stderr)); process.exit(1); }
writeFileSync(`${dir}/evidence/commit.proof.json`, signed.stdout);
const final = spawnSync(DOOR, [...base, '--proof', `${dir}/evidence/commit.proof.json`], { cwd: root, env, encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
writeFileSync(`${dir}/evidence/commit-result.json`, String(final.stdout || ''));
let out = {};
try { out = JSON.parse(final.stdout || '{}'); } catch {}
console.log(JSON.stringify({ held: out.held, refusal: out.refusal, head: out.head, staged: out.staged, detail: out.detail }, null, 2));
process.exit(final.status === 0 && out.held === true ? 0 : 1);
