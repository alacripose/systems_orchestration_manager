// Proves buffy-route on a test instance with a probe key fingerprint.
// The live route stays pinned to Buffy's fingerprint; this probe only overrides it by env.
import { generateKeyPairSync, createHash, createPublicKey } from 'node:crypto';
import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';

const office = 'F:/Documents/systems_orchestration_manager';
const dir = 'probes/T-BUFFY-0035/route-test';
mkdirSync(dir, { recursive: true });
const exe = 'F:/agent_god_build/targets/office/release/buffy-route.exe';
const client = 'route/client/buffy-read.mjs';

function sshString(buf) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(buf.length, 0);
  return Buffer.concat([len, buf]);
}
function makeKey(name) {
  const { privateKey, publicKey } = generateKeyPairSync('ed25519');
  const pem = privateKey.export({ format: 'pem', type: 'pkcs8' }).toString();
  const spki = publicKey.export({ format: 'der', type: 'spki' });
  const raw = spki.subarray(spki.length - 32);
  const blob = Buffer.concat([sshString(Buffer.from('ssh-ed25519', 'ascii')), sshString(raw)]);
  const fingerprint = 'SHA256:' + createHash('sha256').update(blob).digest('base64').replace(/=+$/, '');
  const publicLine = 'ssh-ed25519 ' + blob.toString('base64') + ' ' + name;
  writeFileSync(`${dir}/${name}.pem`, pem);
  writeFileSync(`${dir}/${name}.pub`, publicLine + '\n');
  return { name, fingerprint, publicLine };
}
const test = makeKey('probe-test-key');
const other = makeKey('probe-other-key');
writeFileSync(`${dir}/probe-fingerprint.txt`, test.fingerprint + '\n');

const env = {
  ...process.env,
  DEVKIT_ROOT: office,
  BUFFY_ROUTE_FINGERPRINT: test.fingerprint,
  BUFFY_ROUTE_KEY_FILE: `${dir}/key-enrolled.pub`,
};
const route = spawn(exe, ['--port', '8766'], { cwd: office, env, stdio: ['ignore', 'pipe', 'pipe'] });
let routeErr = '';
route.stderr.on('data', (d) => { routeErr += d.toString(); });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function waitHealth() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch('http://127.0.0.1:8766/health');
      if (r.ok) return await r.json();
    } catch {}
    await sleep(250);
  }
  return null;
}
function runClient(args) {
  const r = spawnSync(process.execPath, [client, '--url', 'http://127.0.0.1:8766', ...args], { cwd: office, encoding: 'utf8', timeout: 60000 });
  return { exit: r.status, stdout: (r.stdout || '').trim(), stderr: (r.stderr || '').trim() };
}
const health = await waitHealth();
const results = { health };
if (health) {
  results.test_read = runClient(['--key', `${dir}/probe-test-key.pem`, 'tickets/T-BUFFY-0035.md']);
  results.wrong_key = runClient(['--key', `${dir}/probe-other-key.pem`, 'tickets/T-BUFFY-0035.md']);
  results.write_refused = runClient(['--key', `${dir}/probe-test-key.pem`, '--op', 'write', '--path', 'tickets/T-BUFFY-0035.md']);
  results.list = runClient(['--key', `${dir}/probe-test-key.pem`, '--op', 'list', '--path', 'route']);
  results.key_enrolled = existsSync(`${dir}/key-enrolled.pub`) ? new TextDecoder().decode(new Uint8Array(1)) : null;
}
route.kill();
await sleep(300);
results.route_stderr = routeErr.trim().slice(0, 2000);
writeFileSync(`${dir}/probe-result.json`, JSON.stringify(results, null, 2) + '\n');
console.log(JSON.stringify({
  health: results.health,
  test_read_exit: results.test_read?.exit,
  test_read_held: results.test_read?.stdout ? JSON.parse(results.test_read.stdout).held : null,
  test_read_digest: results.test_read?.stdout ? JSON.parse(results.test_read.stdout).digest : null,
  wrong_key_exit: results.wrong_key?.exit,
  wrong_key_refusal: results.wrong_key?.stdout ? JSON.parse(results.wrong_key.stdout).refusal : null,
  write_refused_exit: results.write_refused?.exit,
  write_refused_refusal: results.write_refused?.stdout ? JSON.parse(results.write_refused.stdout).refusal : null,
  list_exit: results.list?.exit,
  list_held: results.list?.stdout ? JSON.parse(results.list.stdout).held : null,
  route_stderr: results.route_stderr,
}, null, 2));
