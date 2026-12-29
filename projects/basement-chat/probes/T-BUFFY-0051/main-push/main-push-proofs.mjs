// Signed main-push proof runner for T-BUFFY-0051.
// Scratch bare origin plus scratch door clone. Probe key only. The real repo gets one read-only
// signed request with a deliberately wrong old sha; it never receives a push from this script.
import { createPrivateKey, createPublicKey, createHash, sign, randomBytes, generateKeyPairSync } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync, chmodSync } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';
import { join } from 'node:path';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const PROBE = join(ROOT, 'lives/wick/buffy-main-merge/probes/T-BUFFY-0051');
const EVID = join(PROBE, 'evidence/main-push');
const DOOR = 'F:/agent_god_build/targets/office/release/devkit-example.exe';
const ROUTE = 'F:/agent_god_build/targets/office/release/buffy-route.exe';
const CLIENT = join(ROOT, 'lives/wick/buffy-route-signed-merge/route/client/buffy-main-push.mjs');
const PROBE_KEY = join(PROBE, 'probe.key');
const PROBE_PUB = join(PROBE, 'probe.pub');
const PROBE_MARKER = join(PROBE, 'devkit-marker.json');
const PORT = 8767;
const BASE = `http://127.0.0.1:${PORT}`;
const ROUTE_PATH = '/door/main-push';
const TICKET = 'T-BUFFY-0051';
const STALE_TICKET = 'T-BUFFY-9999';
const THROW = join(PROBE, 'main-push-throwaway');
const ORIGIN = join(THROW, 'origin.git');
const DOOR_REPO = join(THROW, 'door');
const NONCE_DIR = join(PROBE, 'main-push-nonces');
const OUTBOX = join(PROBE, 'main-push-commons-outbox.jsonl');
const ROUTE_CREATED = join(PROBE, 'main-push-route-created.json');
const REAL_ORIGIN_EXPECTED = '196c49305ac8949c1893bffc2c9b8197f794c36c';
const EVIDENCE = [];

function save(name, value) { writeFileSync(join(EVID, name), JSON.stringify(value, null, 2) + '\n'); }
function note(name, value) {
  EVIDENCE.push({ name, ...value });
  console.log(`${EVIDENCE.length}. ${name}: ${value.expected || value.refusal || value.held || ''}`);
}
function fail(message) { console.error('PROOF FAILED: ' + message); process.exit(1); }
function assert(condition, message) { if (!condition) throw new Error(message); }
function git(cwd, args, opts = {}) {
  const r = spawnSync('git', ['-C', cwd, ...args], { encoding: 'utf8', ...opts });
  if (r.status !== 0 && !opts.allowFail) {
    throw new Error(`git ${args.join(' ')} in ${cwd} failed (${r.status}): ${r.stderr || r.stdout}`);
  }
  return r;
}
function gitOut(cwd, args, opts = {}) { return git(cwd, args, opts).stdout.trim(); }
function commitFile(repo, message, name, text) {
  writeFileSync(join(repo, name), text);
  git(repo, ['add', name]);
  git(repo, ['commit', '-q', '-m', message]);
  return gitOut(repo, ['rev-parse', 'HEAD']);
}
function writeHook(path, text) {
  writeFileSync(path, text);
  chmodSync(path, 0o755);
}
function removeHook(path) { rmSync(path, { force: true }); }

const probeKey = createPrivateKey(readFileSync(PROBE_KEY, 'utf8'));
const probePub = createPublicKey(probeKey);
const probeSpki = probePub.export({ format: 'der', type: 'spki' });
const probeRaw = probeSpki.subarray(probeSpki.length - 32);
function sshString(buf) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(buf.length, 0);
  return Buffer.concat([len, buf]);
}
const probeBlob = Buffer.concat([sshString(Buffer.from('ssh-ed25519', 'ascii')), sshString(probeRaw)]);
const probeFingerprint = 'SHA256:' + createHash('sha256').update(probeBlob).digest('base64').replace(/=+$/, '');
const probeSpkiB64 = probeSpki.toString('base64');

function signHeaders(body, opts = {}) {
  const time = String(opts.time ?? Math.floor(Date.now() / 1000));
  const nonce = opts.nonce || randomBytes(16).toString('hex');
  const canonical = `POST\n${ROUTE_PATH}\n\n${body}`;
  let sig = sign(null, Buffer.from(canonical, 'utf8'), opts.key || probeKey);
  if (opts.tamperSignature) {
    sig = Buffer.from(sig);
    sig[0] ^= 0x01;
  }
  return {
    'content-type': 'application/json',
    'x-buffy-public-key': opts.publicKey || probeSpkiB64,
    'x-buffy-time': time,
    'x-buffy-nonce': nonce,
    'x-buffy-signature': sig.toString('base64'),
  };
}
function makeDoc(body, headers) {
  return {
    method: 'POST',
    path: ROUTE_PATH,
    query: '',
    body,
    public_key: headers['x-buffy-public-key'],
    time: headers['x-buffy-time'],
    nonce: headers['x-buffy-nonce'],
    signature: headers['x-buffy-signature'],
  };
}
async function routeSend(body, headers) {
  const r = await fetch(BASE + ROUTE_PATH, {
    method: 'POST',
    headers,
    body,
    signal: AbortSignal.timeout(30000),
  });
  const text = await r.text();
  let json = null;
  try { json = JSON.parse(text); } catch { /* keep raw */ }
  return { status: r.status, text, json };
}
function doorSend(doc) {
  const env = {
    ...process.env,
    DEVKIT_ROOT: ROOT,
    DEVKIT_MARKER: PROBE_MARKER,
    BUFFY_MAIN_PUSH_PUBKEY: PROBE_PUB,
    DEVKIT_MAIN_PUSH_NONCE_DIR: NONCE_DIR,
    DEVKIT_OUTBOX_STATE: OUTBOX,
  };
  const r = spawnSync(DOOR, ['main-push', '--signed-request', '-'], {
    input: JSON.stringify(doc),
    encoding: 'utf8',
    env,
  });
  let json = null;
  try { json = JSON.parse(r.stdout); } catch { /* keep raw */ }
  return { status: r.status, stdout: r.stdout, stderr: r.stderr, json };
}
async function requestBody(body, opts = {}) {
  const headers = signHeaders(body, opts);
  const sent = await routeSend(body, headers);
  return { headers, ...sent };
}
function bodyFor(oldSha, newSha, ticket, repo, extra = {}) {
  const obj = { op: 'main-push', ticket, old: oldSha, new: newSha };
  if (repo) obj.repo = repo;
  return JSON.stringify({ ...obj, ...extra });
}
function runClient(args, timeout = 60000) {
  return spawnSync(process.execPath, [CLIENT, ...args], {
    encoding: 'utf8',
    timeout,
    env: { ...process.env, BUFFY_ROUTE_KEY: PROBE_KEY },
  });
}
async function waitHealth() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(BASE + '/health', { signal: AbortSignal.timeout(1000) });
      if (r.ok) {
        const j = await r.json();
        if (j.held === true) return j;
      }
    } catch { /* retry */ }
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error('probe route did not become healthy');
}
function readOutboxRows() {
  if (!existsSync(OUTBOX)) return [];
  return readFileSync(OUTBOX, 'utf8').split(/\r?\n/).filter(Boolean).map((line) => JSON.parse(line));
}
function resetScratch() {
  rmSync(THROW, { recursive: true, force: true });
  mkdirSync(ORIGIN, { recursive: true });
  git(ORIGIN, ['init', '-q', '--bare', '-b', 'main']);
  git(THROW, ['clone', '-q', ORIGIN, DOOR_REPO]);
  git(DOOR_REPO, ['config', 'user.name', 'Wick']);
  git(DOOR_REPO, ['config', 'user.email', 'wick@family']);
  git(DOOR_REPO, ['checkout', '-q', '-b', 'main']);
  const c0 = commitFile(DOOR_REPO, 'c0 base', 'base.txt', 'c0\n');
  git(DOOR_REPO, ['push', '-q', 'origin', 'refs/heads/main:refs/heads/main']);
  git(DOOR_REPO, ['checkout', '-q', '-b', 'other', c0]);
  const c2 = commitFile(DOOR_REPO, 'c2 divergent', 'other.txt', 'c2\n');
  git(DOOR_REPO, ['checkout', '-q', '-b', 'race', c0]);
  const c3 = commitFile(DOOR_REPO, 'c3 race', 'race.txt', 'c3\n');
  git(DOOR_REPO, ['push', '-q', 'origin', 'refs/heads/race:refs/heads/hold-c3']);
  git(DOOR_REPO, ['checkout', '-q', 'main']);
  const c1 = commitFile(DOOR_REPO, 'c1 fast-forward', 'next.txt', 'c1\n');
  assert(gitOut(DOOR_REPO, ['rev-parse', 'refs/heads/main']) === c1, 'local main is not c1');
  assert(gitOut(DOOR_REPO, ['rev-parse', 'origin/main']) === c0, 'scratch origin main is not c0');
  return { c0, c1, c2, c3 };
}
function setScratchOrigin(sha) {
  git(DOOR_REPO, ['push', '-q', '--force', 'origin', `${sha}:refs/heads/main`]);
}
function scratchRemoteMain() {
  return gitOut(ORIGIN, ['rev-parse', 'refs/heads/main']);
}

async function main() {
  rmSync(EVID, { recursive: true, force: true });
  mkdirSync(EVID, { recursive: true });
  rmSync(NONCE_DIR, { recursive: true, force: true });
  mkdirSync(NONCE_DIR, { recursive: true });
  writeFileSync(OUTBOX, '');
  writeFileSync(ROUTE_CREATED, JSON.stringify({ schema: 'buffy-route.created/1', files: [] }));

  const markerEmit = spawnSync(DOOR, [
    'drift', '--emit', '--path', PROBE_MARKER, '--ticket', TICKET,
    '--key-a', join(ROOT, 'keys/release-a.key'), '--key-b', join(ROOT, 'keys/release-b.key'),
  ], { encoding: 'utf8', env: { ...process.env, DEVKIT_ROOT: ROOT } });
  save('probe-marker-emit.json', { status: markerEmit.status, stdout: markerEmit.stdout, stderr: markerEmit.stderr });
  assert(markerEmit.status === 0, 'probe marker emit failed');

  const before = {
    real_local_main: gitOut(ROOT, ['rev-parse', 'refs/heads/main']),
    real_tracking_origin_main: gitOut(ROOT, ['rev-parse', 'refs/remotes/origin/main']),
    probe_fingerprint: probeFingerprint,
  };
  save('before.json', before);
  assert(before.real_local_main === 'defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c', 'real local main is not the expected sha before proof');
  assert(before.real_tracking_origin_main === REAL_ORIGIN_EXPECTED, 'real origin/main tracking ref is not the expected sha before proof');

  const routeEnv = {
    ...process.env,
    BUFFY_ROUTE_OFFICE: ROOT,
    BUFFY_ROUTE_DOOR: DOOR,
    BUFFY_ROUTE_FINGERPRINT: probeFingerprint,
    BUFFY_ROUTE_KEY_FILE: PROBE_PUB,
    BUFFY_ROUTE_CREATED_FILE: ROUTE_CREATED,
    BUFFY_MAIN_PUSH_PUBKEY: PROBE_PUB,
    DEVKIT_MAIN_PUSH_NONCE_DIR: NONCE_DIR,
    DEVKIT_OUTBOX_STATE: OUTBOX,
    DEVKIT_MARKER: PROBE_MARKER,
    DEVKIT_ROOT: ROOT,
  };
  const route = spawn(ROUTE, ['--port', String(PORT)], { env: routeEnv, stdio: ['ignore', 'pipe', 'pipe'] });
  let routeOut = '';
  let routeErr = '';
  route.stdout.on('data', (d) => { routeOut += d.toString(); });
  route.stderr.on('data', (d) => { routeErr += d.toString(); });

  try {
    const health = await waitHealth();
    save('route-health.json', health);
    assert(Array.isArray(health.main_push_routes) && health.main_push_routes.includes('main-push'), 'probe route health has no main-push route');
    note('probe route health', { expected: 'main_push_routes includes main-push', held: true });

    console.log('STEP 1: client self-test and safe signed refusals on scratch repos');
    const info = resetScratch();
    save('scratch-shas.json', info);

    const selfTest = runClient(['--self-test', '--url', BASE, '--key', PROBE_KEY, '--ticket', TICKET]);
    let selfTestJson = null;
    try { selfTestJson = JSON.parse(selfTest.stdout); } catch { /* checked below */ }
    save('step1-self-test.json', { status: selfTest.status, stdout: selfTest.stdout, stderr: selfTest.stderr });
    assert(selfTest.status === 0, 'client self-test did not exit 0');
    assert(selfTestJson && selfTestJson.held === false && selfTestJson.refusal === 'main-push-old-invalid', 'self-test did not show main-push-old-invalid');
    assert(selfTest.stderr.includes('refusal=main-push-old-invalid'), 'self-test stderr did not show refusal before push');
    assert(scratchRemoteMain() === info.c0, 'self-test moved scratch origin main');
    note('step1 client self-test', { expected: selfTestJson.refusal, held: selfTestJson.held });

    const badSigBody = bodyFor(info.c0, info.c1, TICKET, DOOR_REPO);
    const badSigRoute = await routeSend(badSigBody, signHeaders(badSigBody, { tamperSignature: true }));
    save('step1-bad-signature-route.json', badSigRoute);
    assert(badSigRoute.status === 401 && badSigRoute.json && badSigRoute.json.refusal === 'route-signature-invalid', `route bad signature did not refuse route-signature-invalid: ${badSigRoute.text}`);
    const badSigHeaders = signHeaders(badSigBody, { tamperSignature: true });
    const badSigDoor = doorSend(makeDoc(badSigBody, badSigHeaders));
    save('step1-bad-signature-door.json', { status: badSigDoor.status, answer: badSigDoor.json, stderr: badSigDoor.stderr });
    assert(badSigDoor.json && badSigDoor.json.held === false && badSigDoor.json.refusal === 'main-push-signature-invalid', `door bad signature did not refuse main-push-signature-invalid: ${badSigDoor.stdout}`);
    assert(scratchRemoteMain() === info.c0, 'bad signature moved scratch origin main');
    note('step1 bad signature route', { expected: badSigRoute.json.refusal, held: badSigRoute.json.held });
    note('step1 bad signature door', { expected: badSigDoor.json.refusal, held: badSigDoor.json.held });

    const oldTimeBody = bodyFor(info.c0, info.c1, TICKET, DOOR_REPO);
    const oldTimeRoute = await requestBody(oldTimeBody, { time: Math.floor(Date.now() / 1000) - 301 });
    save('step1-old-timestamp-route.json', oldTimeRoute);
    assert(oldTimeRoute.status === 401 && oldTimeRoute.json && oldTimeRoute.json.refusal === 'route-request-stale', `route old timestamp did not refuse route-request-stale: ${oldTimeRoute.text}`);
    const oldTimeHeaders = signHeaders(oldTimeBody, { time: Math.floor(Date.now() / 1000) - 301 });
    const oldTimeDoor = doorSend(makeDoc(oldTimeBody, oldTimeHeaders));
    save('step1-old-timestamp-door.json', { status: oldTimeDoor.status, answer: oldTimeDoor.json, stderr: oldTimeDoor.stderr });
    assert(oldTimeDoor.json && oldTimeDoor.json.refusal === 'main-push-request-stale', `door old timestamp did not refuse main-push-request-stale: ${oldTimeDoor.stdout}`);
    assert(scratchRemoteMain() === info.c0, 'old timestamp moved scratch origin main');
    note('step1 old timestamp route', { expected: oldTimeRoute.json.refusal, held: oldTimeRoute.json.held });
    note('step1 old timestamp door', { expected: oldTimeDoor.json.refusal, held: oldTimeDoor.json.held });

    const wrongKey = generateKeyPairSync('ed25519');
    const wrongSpki = wrongKey.publicKey.export({ format: 'der', type: 'spki' });
    const wrongBody = bodyFor(info.c0, info.c1, TICKET, DOOR_REPO);
    const wrongKeyRoute = await requestBody(wrongBody, {
      key: wrongKey.privateKey,
      publicKey: wrongSpki.toString('base64'),
    });
    save('step1-wrong-key.json', wrongKeyRoute);
    assert(wrongKeyRoute.status === 403 && wrongKeyRoute.json && wrongKeyRoute.json.refusal === 'route-key-refused', `wrong key did not refuse route-key-refused: ${wrongKeyRoute.text}`);
    assert(scratchRemoteMain() === info.c0, 'wrong key moved scratch origin main');
    note('step1 wrong key', { expected: wrongKeyRoute.json.refusal, held: wrongKeyRoute.json.held });

    const missingTicket = await requestBody(bodyFor(info.c0, info.c1, STALE_TICKET, DOOR_REPO));
    save('step1-missing-ticket.json', missingTicket);
    assert(missingTicket.status === 200 && missingTicket.json && missingTicket.json.refusal === 'main-push-ticket-absent', `missing ticket did not refuse main-push-ticket-absent: ${missingTicket.text}`);
    assert(scratchRemoteMain() === info.c0, 'missing ticket moved scratch origin main');
    note('step1 missing ticket', { expected: missingTicket.json.refusal, held: missingTicket.json.held });

    const oldMismatch = await requestBody(bodyFor(info.c2, info.c1, TICKET, DOOR_REPO));
    save('step1-old-mismatch.json', oldMismatch);
    assert(oldMismatch.status === 200 && oldMismatch.json && oldMismatch.json.refusal === 'main-push-old-mismatch', `old mismatch did not refuse main-push-old-mismatch: ${oldMismatch.text}`);
    assert(oldMismatch.json.remote_main === info.c0, 'old mismatch did not report actual remote main');
    assert(scratchRemoteMain() === info.c0, 'old mismatch moved scratch origin main');
    note('step1 old mismatch', { expected: oldMismatch.json.refusal, held: oldMismatch.json.held });

    const localMismatch = await requestBody(bodyFor(info.c0, info.c0, TICKET, DOOR_REPO));
    save('step1-local-main-mismatch.json', localMismatch);
    assert(localMismatch.status === 200 && localMismatch.json && localMismatch.json.refusal === 'main-push-local-main-mismatch', `local main mismatch did not refuse main-push-local-main-mismatch: ${localMismatch.text}`);
    assert(localMismatch.json.local_main === info.c1, 'local mismatch did not report actual local main');
    assert(scratchRemoteMain() === info.c0, 'local main mismatch moved scratch origin main');
    note('step1 local main mismatch', { expected: localMismatch.json.refusal, held: localMismatch.json.held });

    setScratchOrigin(info.c2);
    assert(scratchRemoteMain() === info.c2, 'scratch origin did not move to c2 for not-fast-forward check');
    const nonFF = await requestBody(bodyFor(info.c2, info.c1, TICKET, DOOR_REPO));
    save('step1-not-fast-forward.json', nonFF);
    assert(nonFF.status === 200 && nonFF.json && nonFF.json.refusal === 'main-push-not-fast-forward', `non-fast-forward did not refuse main-push-not-fast-forward: ${nonFF.text}`);
    assert(scratchRemoteMain() === info.c2, 'non-fast-forward changed scratch origin main');
    setScratchOrigin(info.c0);
    assert(scratchRemoteMain() === info.c0, 'scratch origin did not reset to c0');
    note('step1 new does not contain old', { expected: nonFF.json.refusal, held: nonFF.json.held });

    console.log('STEP 2: good signed push, replay, lease race and read-back failure');
    const goodBody = bodyFor(info.c0, info.c1, TICKET, DOOR_REPO);
    const goodHeaders = signHeaders(goodBody);
    const good = await routeSend(goodBody, goodHeaders);
    const goodDoc = makeDoc(goodBody, goodHeaders);
    save('step2-good-signed-push.json', { status: good.status, answer: good.json, headers: goodHeaders });
    assert(good.status === 200 && good.json && good.json.held === true, `good signed push did not hold: ${good.text}`);
    assert(good.json.old === info.c0 && good.json.new === info.c1, 'good answer old/new do not match');
    assert(good.json.local_main === info.c1 && good.json.remote_main === info.c1, 'good answer local/remote main do not match');
    assert(scratchRemoteMain() === info.c1, 'good push did not move scratch origin main to c1');
    assert(good.json.commons && good.json.commons.held === true && good.json.commons.actor === 'Buffy', 'good push did not queue/flush one commons row under Buffy');
    const rowsAfterGood = readOutboxRows();
    const goodRow = rowsAfterGood.find((row) => row.row_id === good.json.commons.row_id);
    assert(goodRow && goodRow.actor === 'Buffy' && goodRow.text.includes('main-push result pushed'), 'commons outbox has no Buffy pushed row for the good push');
    save('step2-commons-row.json', { answer_commons: good.json.commons, row: goodRow, all_rows: rowsAfterGood });
    note('step2 good signed push', { expected: 'held true', held: good.json.held });
    note('step2 commons row under Buffy', { expected: goodRow.row_id, held: true });

    const replayRoute = await routeSend(goodBody, goodHeaders);
    save('step2-replay-route.json', replayRoute);
    assert(replayRoute.status === 401 && replayRoute.json && replayRoute.json.refusal === 'route-nonce-replayed', `route replay did not refuse route-nonce-replayed: ${replayRoute.text}`);
    const replayDoor = doorSend(goodDoc);
    save('step2-replay-door.json', { status: replayDoor.status, answer: replayDoor.json, stderr: replayDoor.stderr });
    assert(replayDoor.json && replayDoor.json.held === false && replayDoor.json.refusal === 'main-push-nonce-replayed', `door replay did not refuse main-push-nonce-replayed: ${replayDoor.stdout}`);
    assert(scratchRemoteMain() === info.c1, 'replay moved scratch origin main');
    note('step2 replay through route', { expected: replayRoute.json.refusal, held: replayRoute.json.held });
    note('step2 replay at door', { expected: replayDoor.json.refusal, held: replayDoor.json.held });

    setScratchOrigin(info.c0);
    assert(scratchRemoteMain() === info.c0, 'scratch origin did not reset to c0 for lease race');
    const raceMarker = join(THROW, 'race-marker');
    const prePush = join(DOOR_REPO, '.git', 'hooks', 'pre-push');
    writeHook(prePush, `#!/bin/sh\nif [ ! -f "${raceMarker}" ]; then\n  : > "${raceMarker}"\n  git --git-dir="${ORIGIN}" update-ref refs/heads/main "${info.c3}"\nfi\nexit 0\n`);
    try {
      const raced = await requestBody(bodyFor(info.c0, info.c1, TICKET, DOOR_REPO));
      save('step2-lease-race.json', raced);
      assert(raced.status === 200 && raced.json && raced.json.held === false && raced.json.refusal === 'main-push-lease-refused', `lease race did not refuse main-push-lease-refused: ${raced.text}`);
      assert(scratchRemoteMain() === info.c3, 'lease race did not leave scratch origin at raced c3');
      assert(raced.json.remote_main === info.c3, 'lease refusal did not report raced remote main');
      note('step2 remote moved after read (exact lease)', { expected: raced.json.refusal, held: raced.json.held });
    } finally {
      removeHook(prePush);
    }

    setScratchOrigin(info.c0);
    assert(scratchRemoteMain() === info.c0, 'scratch origin did not reset to c0 for read-back failure');
    const postReceive = join(ORIGIN, 'hooks', 'post-receive');
    writeHook(postReceive, `#!/bin/sh\ngit --git-dir="${ORIGIN}" update-ref refs/heads/main "${info.c0}"\nexit 0\n`);
    try {
      const readback = await requestBody(bodyFor(info.c0, info.c1, TICKET, DOOR_REPO));
      save('step2-readback-failure.json', readback);
      assert(readback.status === 200 && readback.json && readback.json.held === false && readback.json.refusal === 'main-push-readback-failed', `read-back failure did not refuse main-push-readback-failed: ${readback.text}`);
      assert(scratchRemoteMain() === info.c0, 'read-back hook did not reset scratch origin main to c0');
      assert(readback.json.remote_main === info.c0, 'read-back refusal did not report remote main c0');
      note('step2 failed read-back after push', { expected: readback.json.refusal, held: readback.json.held });
    } finally {
      removeHook(postReceive);
    }
    setScratchOrigin(info.c0);

    console.log('STEP 3: one read only of the real remote ref through the door, no push');
    const realMainMid = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
    const realTrackingMid = gitOut(ROOT, ['rev-parse', 'refs/remotes/origin/main']);
    assert(realMainMid === before.real_local_main && realTrackingMid === before.real_tracking_origin_main, 'real refs changed during scratch proofs');
    const realRead = await requestBody(bodyFor('0'.repeat(40), realMainMid, TICKET, ROOT));
    save('step3-real-read-only.json', realRead);
    assert(realRead.status === 200 && realRead.json && realRead.json.held === false && realRead.json.refusal === 'main-push-old-mismatch', `real read-only request did not refuse main-push-old-mismatch: ${realRead.text}`);
    assert(realRead.json.remote_main === REAL_ORIGIN_EXPECTED, `real remote main reported ${realRead.json.remote_main}, not expected ${REAL_ORIGIN_EXPECTED}`);
    assert(realRead.json.local_main === realMainMid, 'real local main in answer does not match');
    const realMainAfter = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
    const realTrackingAfter = gitOut(ROOT, ['rev-parse', 'refs/remotes/origin/main']);
    assert(realMainAfter === before.real_local_main, 'real local main moved during proofs');
    assert(realTrackingAfter === before.real_tracking_origin_main, 'real origin/main tracking ref moved during proofs');
    save('step3-real-refs-after.json', {
      real_local_main_before: before.real_local_main,
      real_local_main_after: realMainAfter,
      real_tracking_origin_main_before: before.real_tracking_origin_main,
      real_tracking_origin_main_after: realTrackingAfter,
      real_remote_main_read_by_door: realRead.json.remote_main,
      push_sent_to_real_repo: false,
    });
    note('step3 one real remote read through door', { expected: realRead.json.refusal, held: realRead.json.held });

    save('summary.json', {
      at: new Date().toISOString(),
      scratch_origin_main_final: scratchRemoteMain(),
      scratch_door_main_final: gitOut(DOOR_REPO, ['rev-parse', 'refs/heads/main']),
      real_local_main_before: before.real_local_main,
      real_local_main_after: realMainAfter,
      real_tracking_origin_main_before: before.real_tracking_origin_main,
      real_tracking_origin_main_after: realTrackingAfter,
      real_remote_main_read_by_door: realRead.json.remote_main,
      checks: EVIDENCE,
      all_passed: true,
    });
    console.log('ALL SIGNED MAIN-PUSH PROOFS PASSED');
  } finally {
    route.kill();
    await new Promise((r) => setTimeout(r, 300));
    save('probe-route.log', { stdout: routeOut, stderr: routeErr });
  }
}

main().catch((error) => {
  save('failure.json', { at: new Date().toISOString(), error: error.message, stack: error.stack, checks: EVIDENCE });
  fail(error.message);
});
