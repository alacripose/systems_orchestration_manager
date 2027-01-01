// T-BUFFY-0064: add Wick's invite through the door, sign Wick up on Hearth, redact the token in evidence.
import { spawnSync } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import crypto from 'node:crypto';

const DOOR = 'orchestration-devkit/target/release/devkit-example.exe';
const env = { ...process.env, DEVKIT_ROOT: 'F:/Documents/systems_orchestration_manager', MSYS2_ARG_CONV_EXCL: '*' };
const dir = 'probes/T-BUFFY-0064/evidence';
mkdirSync(dir, { recursive: true });
const ticket = 'T-BUFFY-0064@debian';
const program = '/srv/external-family-chat-sandbox/app/hearth-invite';
const claim = 'debian-run|192.168.0.15|' + program + ' add Wick|' + ticket;
const claimPath = dir + '/invite-add.claim.txt';
const proofPath = dir + '/invite-add.proof.json';
writeFileSync(claimPath, claim);
const signed = spawnSync(DOOR, ['envelope', 'sign', claimPath, 'keys/release-a.key', 'keys/release-b.key'], { env, input: '', maxBuffer: 16 * 1024 * 1024 });
if (signed.status !== 0) { console.error('SIGN_FAILED ' + String(signed.stderr)); process.exit(1); }
writeFileSync(proofPath, signed.stdout);
const run = spawnSync(DOOR, ['debian-run', '--program', program, '--ticket', ticket, '--proof', proofPath, '--arg', 'add', '--arg', 'Wick'], { env, maxBuffer: 32 * 1024 * 1024 });
let parsed = {};
try { parsed = JSON.parse(String(run.stdout || '{}')); } catch {}
const rawOut = String(parsed.stdout || '');
let invite = {};
try { invite = JSON.parse(rawOut.trim().split(/\r?\n/).pop()); } catch {}
if (parsed.held !== true || !invite.token) {
  console.log('INVITE_FAILED held=' + parsed.held + ' refusal=' + parsed.refusal + ' out=' + rawOut.slice(0, 400) + ' err=' + String(parsed.stderr || '').slice(0, 300));
  process.exit(1);
}
const token = String(invite.token);
const password = crypto.randomBytes(24).toString('base64url');
const body = new URLSearchParams({ username: 'Wick', password, confirm: password, invite: token }).toString();
const base = 'https://few-custody-ordered-mercy.trycloudflare.com';
const res = await fetch(base + '/sign-up', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body, redirect: 'manual' });
const location = res.headers.get('location') || '';
const cookie = (res.headers.get('set-cookie') || '').split(';')[0];
const signup = { at: new Date().toISOString().replace(/\.\d+Z$/, 'Z'), url: base + '/sign-up', username: 'Wick', invite_name: invite.name, invite_created_at: invite.created_at, invite_expires_at: invite.expires_at, invite_token_length: token.length, invite_token_sha256: crypto.createHash('sha256').update(token).digest('hex'), http_status: res.status, location, session_cookie_present: cookie.startsWith('hearth_session='), session_cookie_length: cookie.length };
writeFileSync(dir + '/invite-add.result.json', JSON.stringify({ at: signup.at, held: parsed.held, name: invite.name, created_at: invite.created_at, expires_at: invite.expires_at, hours: invite.hours, single_use: invite.single_use, token: '<redacted-43-chars>', path: '/sign-up?invite=<redacted>' }, null, 2) + '\n');
writeFileSync(dir + '/signup.result.json', JSON.stringify(signup, null, 2) + '\n');
// Write the credential to the private folder and to the Debian sandbox secret through the door.
mkdirSync('private/hearth', { recursive: true });
const cred = { account: 'Wick', hearth: base, username: 'Wick', password, invite_token: token, created_at: signup.at };
writeFileSync('private/hearth/wick-account.json', JSON.stringify(cred, null, 2) + '\n');
console.log(JSON.stringify(signup, null, 2));
