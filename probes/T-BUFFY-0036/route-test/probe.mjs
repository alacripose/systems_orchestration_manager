// Proves the signed lane write on a probe route instance with a test key fingerprint.
// The live route stays pinned to Buffy's fingerprint. This probe uses env overrides only.
import { readFileSync, writeFileSync, existsSync, unlinkSync, mkdirSync } from 'node:fs';
import { createHash, generateKeyPairSync, createPublicKey } from 'node:crypto';
import { spawn, spawnSync } from 'node:child_process';
import { isDeepStrictEqual } from 'node:util';

const office = 'F:/Documents/systems_orchestration_manager';
const dir = 'probes/T-BUFFY-0036/route-test';
const exe = 'route/bin/buffy-route-test.exe';
const client = 'route/client/buffy-read.mjs';
const door = 'orchestration-devkit/target/release/devkit-example.exe';
const testKey = `${dir}/probe-test-key.pem`;
const otherKey = `${dir}/probe-other-key.pem`;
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
  const fp = 'SHA256:' + createHash('sha256').update(blob).digest('base64').replace(/=+$/, '');
  writeFileSync(`${dir}/${name}.pem`, pem);
  writeFileSync(`${dir}/${name}.pub`, 'ssh-ed25519 ' + blob.toString('base64') + ' ' + name + '\n');
  return fp;
}
const fingerprint = makeKey('probe-test-key');
makeKey('probe-other-key');
writeFileSync(`${dir}/probe-fingerprint.txt`, fingerprint + '\n');
const lane = 'lives/buffy/tree';
const probePath = 'lives/buffy/tree/probes/T-BUFFY-0036/route-write-probe.txt';
const tempPath = 'lives/buffy/tree/temp/route-refusal-probe.txt';
const created = `${dir}/created.json`;
mkdirSync(dir, { recursive: true });
for (const f of [created, `${dir}/key-enrolled.pub`]) {
  try { unlinkSync(f); } catch {}
}
const env = {
  ...process.env,
  DEVKIT_ROOT: office,
  BUFFY_ROUTE_FINGERPRINT: fingerprint,
  BUFFY_ROUTE_KEY_FILE: `${dir}/key-enrolled.pub`,
  BUFFY_ROUTE_CREATED_FILE: created,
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
function runClient(args, key = testKey) {
  const r = spawnSync(process.execPath, [client, '--url', 'http://127.0.0.1:8766', '--key', key, ...args], {
    cwd: office, encoding: 'utf8', timeout: 60000,
  });
  const stdout = (r.stdout || '').trim();
  let json = null;
  try { json = JSON.parse(stdout); } catch {}
  return { exit: r.status, stdout, stderr: (r.stderr || '').trim(), json };
}
function directDoorTemp() {
  const ticket = 'T-BUFFY-0006 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a';
  const r = spawnSync(door, ['prove-write', '--path', tempPath, '--ticket', ticket,
    '--key-a', 'keys/release-a.key', '--key-b', 'keys/release-b.key', '--encoding', 'base64'],
    { cwd: office, env, input: Buffer.from('x').toString('base64'), encoding: 'utf8', maxBuffer: 16 * 1024 * 1024 });
  let json = null;
  try { json = JSON.parse((r.stdout || '').trim()); } catch {}
  return { exit: r.status, json };
}
const health = await waitHealth();
const results = { fingerprint, health };
if (health) {
  const agentsBefore = createHash('sha256').update(readFileSync(`${lane}/AGENTS.md`)).digest('hex');
  results.read_existing = runClient(['tickets/T-BUFFY-0035.md']);
  results.read_wrong_ticket = runClient(['--ticket', 'T-BUFFY-9999', 'tickets/T-BUFFY-0035.md']);
  results.read_wrong_key = runClient(['tickets/T-BUFFY-0035.md'], otherKey);
  results.list = runClient(['--op', 'list', '--path', 'tickets', '--ticket', 'T-BUFFY-0035']);
  results.search = runClient(['--op', 'search', '--path', 'tickets', '--query', 'route', '--ticket', 'T-BUFFY-0035']);
  results.write_no_ticket = runClient(['--op', 'write', '--path', probePath, '--content', 'no ticket']);
  results.write_outside_lane = runClient(['--op', 'write', '--ticket', 'T-BUFFY-0006', '--path', 'tickets/T-BUFFY-0006.md', '--content', 'x']);
  results.write_wrong_ticket = runClient(['--op', 'write', '--ticket', 'T-BUFFY-0035', '--path', probePath, '--content', 'x']);
  results.write_overwrite_existing = runClient(['--op', 'write', '--ticket', 'T-BUFFY-0006', '--path', 'lives/buffy/tree/AGENTS.md', '--content', 'x']);
  results.write_temp_path = runClient(['--op', 'write', '--ticket', 'T-BUFFY-0006', '--path', tempPath, '--content', 'x']);
  results.door_temp_refusal = directDoorTemp();
  results.temp_path_absent = !existsSync(`${lane}/temp/route-refusal-probe.txt`);
  results.write_first = runClient(['--op', 'write', '--ticket', 'T-BUFFY-0006', '--path', probePath, '--content', 'probe write one\n']);
  results.read_lane_file = runClient(['--ticket', 'T-BUFFY-0036', probePath]);
  results.write_second = runClient(['--op', 'write', '--ticket', 'T-BUFFY-0006', '--path', probePath, '--content', 'probe write two\n']);
  results.read_lane_file_after = runClient(['--ticket', 'T-BUFFY-0036', probePath]);
  results.other_op = runClient(['--op', 'remove', '--ticket', 'T-BUFFY-0006', '--path', probePath]);
  results.agents_unchanged = agentsBefore === createHash('sha256').update(readFileSync(`${lane}/AGENTS.md`)).digest('hex');
  results.created_state = existsSync(created) ? JSON.parse(readFileSync(created, 'utf8')) : null;
  results.key_enrolled = existsSync(`${dir}/key-enrolled.pub`);
  results.door_temp_same = isDeepStrictEqual(results.write_temp_path.json, results.door_temp_refusal.json);
  results.first_held = results.write_first.json?.held === true;
  results.first_digest = results.write_first.json?.digest || null;
  results.second_held = results.write_second.json?.held === true;
  results.second_digest = results.write_second.json?.digest || null;
  results.read_after_content = results.read_lane_file_after.json?.content || null;
}
route.kill();
await sleep(300);
results.route_stderr = routeErr.trim().slice(0, 2000);
writeFileSync(`${dir}/probe-result.json`, JSON.stringify(results, null, 2) + '\n');

function summary(name, expectHeld, expectRefusal, extra) {
  const r = results[name];
  const j = r?.json || {};
  return {
    name,
    exit: r?.exit,
    held: j.held,
    refusal: j.refusal ?? null,
    digest: j.digest ?? null,
    path: j.path ?? null,
    stage: j.stage ?? null,
    claim: j.receipt?.claim ?? null,
    ok: expectHeld !== null ? j.held === expectHeld && (expectRefusal === null || j.refusal === expectRefusal) : null,
    extra: extra || null,
  };
}
const report = {
  health_write_routes: health?.write_routes,
  lane_valid: health?.lane_valid,
  lane_ticket: health?.lane_ticket,
  read_existing: summary('read_existing', true, null),
  read_wrong_ticket: summary('read_wrong_ticket', false, 'route-ticket-refused'),
  read_wrong_key: summary('read_wrong_key', false, 'route-key-refused'),
  write_no_ticket: summary('write_no_ticket', false, 'route-write-ticket-absent'),
  write_outside_lane: summary('write_outside_lane', false, 'route-write-lane-refused'),
  write_wrong_ticket: summary('write_wrong_ticket', false, 'route-write-ticket-refused'),
  write_overwrite_existing: summary('write_overwrite_existing', false, 'route-write-overwrite-refused'),
  write_temp_path: summary('write_temp_path', false, 'temp-path-refused'),
  door_temp_same: results.door_temp_same,
  temp_path_absent: results.temp_path_absent,
  write_first: summary('write_first', true, null),
  write_second: summary('write_second', true, null),
  read_lane_file_after: summary('read_lane_file_after', true, null),
  other_op: summary('other_op', false, 'route-op-refused'),
  list: summary('list', true, null),
  search: summary('search', true, null),
  agents_unchanged: results.agents_unchanged,
  key_enrolled: results.key_enrolled,
  read_after_content: results.read_after_content,
  created_state: results.created_state,
};
writeFileSync(`${dir}/probe-summary.json`, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));
