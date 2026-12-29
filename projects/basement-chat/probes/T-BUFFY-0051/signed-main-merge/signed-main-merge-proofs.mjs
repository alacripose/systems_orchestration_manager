// Signed main-merge proof runner for T-BUFFY-0051.
// Steps run in order and stop at the first failure.
// Probe key only. Nothing here copies or uses Buffy's private key.
import { createPrivateKey, createPublicKey, createHash, sign, randomBytes } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { spawn, spawnSync } from 'node:child_process';
import { join, resolve } from 'node:path';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const PROBE = join(ROOT, 'lives/wick/buffy-main-merge/probes/T-BUFFY-0051');
const EVID = join(PROBE, 'evidence/signed-main-merge');
const DOOR = 'F:/agent_god_build/targets/office/release/devkit-example.exe';
const ROUTE = 'F:/agent_god_build/targets/office/release/buffy-route.exe';
const CLIENT = join(ROOT, 'lives/wick/buffy-route-signed-merge/route/client/buffy-main-merge.mjs');
const PROBE_KEY = join(PROBE, 'probe.key');
const PROBE_PUB = join(PROBE, 'probe.pub');
const PROBE_MARKER = join(PROBE, 'devkit-marker.json');
const PORT = 8766;
const BASE = `http://127.0.0.1:${PORT}`;
const ROUTE_PATH = '/door/main-merge';
const TICKET = 'T-BUFFY-0051';
const STALE_TICKET = 'T-BUFFY-9999';
const THROW = join(PROBE, 'signed-throwaway-repo');
const THROW_WT_MAIN = join(PROBE, 'signed-throwaway-main-wt');
const THROW_WT_DIRTY = join(PROBE, 'signed-throwaway-dirty-wt');
const SCRATCH = join(PROBE, 'signed-scratch-clone');
const REAL_MAIN_WT = join(PROBE, 'signed-real-main-guard-wt');
const NONCE_DIR = join(PROBE, 'signed-nonces');
const OUTBOX = join(PROBE, 'signed-commons-outbox.jsonl');
const ROUTE_CREATED = join(PROBE, 'signed-route-created.json');
const EVIDENCE_LOG = [];

function save(name, value) {
  writeFileSync(join(EVID, name), JSON.stringify(value, null, 2) + '\n');
}
function note(name, value) {
  EVIDENCE_LOG.push({ name, ...value });
  console.log(`${EVIDENCE_LOG.length}. ${name}: ${value.expected || value.refusal || value.held || ''}`);
}
function fail(message) {
  console.error('PROOF FAILED: ' + message);
  process.exit(1);
}
function git(cwd, args, opts = {}) {
  const r = spawnSync('git', ['-C', cwd, ...args], { encoding: 'utf8', ...opts });
  if (r.status !== 0 && !opts.allowFail) {
    throw new Error(`git ${args.join(' ')} in ${cwd} failed (${r.status}): ${r.stderr || r.stdout}`);
  }
  return r;
}
function gitOut(cwd, args, opts = {}) {
  return git(cwd, args, opts).stdout.trim();
}
function assert(condition, message) {
  if (!condition) throw new Error(message);
}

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
  let sig = sign(null, Buffer.from(canonical, 'utf8'), probeKey);
  if (opts.tamperSignature) {
    sig = Buffer.from(sig);
    sig[0] ^= 0x01;
  }
  return {
    'content-type': 'application/json',
    'x-buffy-public-key': probeSpkiB64,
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
    BUFFY_MAIN_MERGE_PUBKEY: PROBE_PUB,
    DEVKIT_MAIN_MERGE_NONCE_DIR: NONCE_DIR,
    DEVKIT_OUTBOX_STATE: OUTBOX,
  };
  const r = spawnSync(DOOR, ['main-merge', '--signed-request', '-'], {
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
function bodyFor(branch, ticket, repo, extra = {}) {
  const obj = { op: 'main-merge', branch, ticket };
  if (repo) obj.repo = repo;
  return JSON.stringify({ ...obj, ...extra });
}
function runClient(args, timeout = 60000) {
  return spawnSync(process.execPath, [CLIENT, ...args], {
    encoding: 'utf8',
    timeout,
    env: {
      ...process.env,
      BUFFY_ROUTE_KEY: PROBE_KEY,
    },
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

function resetThrowawayRepo() {
  rmSync(THROW, { recursive: true, force: true });
  rmSync(THROW_WT_MAIN, { recursive: true, force: true });
  rmSync(THROW_WT_DIRTY, { recursive: true, force: true });
  mkdirSync(THROW, { recursive: true });
  git(THROW, ['init', '-q', '-b', 'main']);
  git(THROW, ['config', 'user.name', 'Wick']);
  git(THROW, ['config', 'user.email', 'wick@family']);
  writeFileSync(join(THROW, 'file.txt'), 'base1\n');
  git(THROW, ['add', 'file.txt']);
  git(THROW, ['commit', '-q', '-m', 'base1']);
  const base1 = gitOut(THROW, ['rev-parse', 'refs/heads/main']);
  writeFileSync(join(THROW, 'base2.txt'), 'base2\n');
  git(THROW, ['add', 'base2.txt']);
  git(THROW, ['commit', '-q', '-m', 'base2']);
  const base = gitOut(THROW, ['rev-parse', 'refs/heads/main']);
  git(THROW, ['checkout', '-q', '-b', 'scratch-ok']);
  writeFileSync(join(THROW, 'ok.txt'), 'ok1\n');
  git(THROW, ['add', 'ok.txt']);
  git(THROW, ['commit', '-q', '-m', 'ok1']);
  writeFileSync(join(THROW, 'ok.txt'), 'ok2\n');
  git(THROW, ['add', 'ok.txt']);
  git(THROW, ['commit', '-q', '-m', 'ok2']);
  const okTip = gitOut(THROW, ['rev-parse', 'refs/heads/scratch-ok']);
  git(THROW, ['checkout', '-q', '-b', 'scratch-bad', base1]);
  writeFileSync(join(THROW, 'bad.txt'), 'bad\n');
  git(THROW, ['add', 'bad.txt']);
  git(THROW, ['commit', '-q', '-m', 'bad']);
  const badTip = gitOut(THROW, ['rev-parse', 'refs/heads/scratch-bad']);
  git(THROW, ['checkout', '-q', '--detach', base]);
  return { base, base1, okTip, badTip };
}

async function main() {
  rmSync(EVID, { recursive: true, force: true });
  mkdirSync(EVID, { recursive: true });
  rmSync(NONCE_DIR, { recursive: true, force: true });
  mkdirSync(NONCE_DIR, { recursive: true });
  writeFileSync(OUTBOX, '');
  writeFileSync(ROUTE_CREATED, JSON.stringify({ schema: 'buffy-route.created/1', files: [] }));
  for (const p of [THROW, THROW_WT_MAIN, THROW_WT_DIRTY, SCRATCH, REAL_MAIN_WT]) rmSync(p, { recursive: true, force: true });

  const markerEmit = spawnSync(DOOR, [
    'drift', '--emit', '--path', PROBE_MARKER, '--ticket', TICKET,
    '--key-a', join(ROOT, 'keys/release-a.key'), '--key-b', join(ROOT, 'keys/release-b.key'),
  ], { encoding: 'utf8', env: { ...process.env, DEVKIT_ROOT: ROOT } });
  save('probe-marker-emit.json', { status: markerEmit.status, stdout: markerEmit.stdout, stderr: markerEmit.stderr });
  if (markerEmit.status !== 0) fail(`probe marker emit failed: ${markerEmit.stdout}${markerEmit.stderr}`);
  const realMainBefore = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
  save('before.json', {
    at: new Date().toISOString(),
    real_main_before: realMainBefore,
    probe_fingerprint: probeFingerprint,
    probe_public: gitOut(PROBE, ['--version'], { allowFail: true }) ? undefined : undefined,
  });

  const routeEnv = {
    ...process.env,
    BUFFY_ROUTE_OFFICE: ROOT,
    BUFFY_ROUTE_DOOR: DOOR,
    BUFFY_ROUTE_FINGERPRINT: probeFingerprint,
    BUFFY_ROUTE_KEY_FILE: PROBE_PUB,
    BUFFY_ROUTE_CREATED_FILE: ROUTE_CREATED,
    BUFFY_MAIN_MERGE_PUBKEY: PROBE_PUB,
    DEVKIT_MAIN_MERGE_NONCE_DIR: NONCE_DIR,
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
    assert(Array.isArray(health.main_merge_routes) && health.main_merge_routes.includes('main-merge'), 'probe route health has no main-merge route');

    // ---------------- STEP 1: throwaway repo ----------------
    console.log('STEP 1: throwaway repo, good signed request and named refusals');
    const info = resetThrowawayRepo();
    save('step1-repo.json', info);

    const selfTest = runClient(['--self-test', '--url', BASE, '--key', PROBE_KEY, '--ticket', TICKET]);
    save('step1-self-test.json', { status: selfTest.status, stdout: selfTest.stdout, stderr: selfTest.stderr });
    let selfTestJson = null;
    try { selfTestJson = JSON.parse(selfTest.stdout); } catch { /* checked below */ }
    assert(selfTest.status === 0, 'client self-test did not exit 0');
    assert(selfTestJson && selfTestJson.held === false && selfTestJson.refusal === 'main-merge-branch-is-main', 'self-test did not show main-merge-branch-is-main refusal');
    assert(selfTest.stderr.includes('refusal=main-merge-branch-is-main'), 'self-test stderr did not show the refusal before merge');
    note('step1 self-test', { expected: selfTestJson.refusal, held: selfTestJson.held });

    const goodBody = bodyFor('scratch-ok', TICKET, THROW);
    const good = await requestBody(goodBody);
    const goodDoc = makeDoc(goodBody, good.headers);
    save('step1-good-signed-merge.json', { status: good.status, answer: good.json, headers: good.headers });
    assert(good.status === 200 && good.json && good.json.held === true, `good signed merge did not hold: ${good.text}`);
    assert(gitOut(THROW, ['rev-parse', 'refs/heads/main']) === info.okTip, 'throwaway main did not move to scratch-ok tip');
    assert(gitOut(THROW, ['rev-parse', 'refs/heads/main']) === good.json.new_main, 'answer new_main does not match throwaway main');
    assert(good.json.old_main === info.base, 'answer old_main does not match throwaway base');
    note('step1 good signed merge', { expected: 'held true', held: good.json.held });

    const replayRoute = await routeSend(goodBody, good.headers);
    save('step1-replay-route.json', replayRoute);
    assert(replayRoute.status === 401 && replayRoute.json && replayRoute.json.refusal === 'route-nonce-replayed', `route replay did not refuse route-nonce-replayed: ${replayRoute.text}`);
    note('step1 replay through route', { expected: replayRoute.json.refusal, held: replayRoute.json.held });

    const replayDoor = doorSend(goodDoc);
    save('step1-replay-door.json', { status: replayDoor.status, answer: replayDoor.json, stderr: replayDoor.stderr });
    assert(replayDoor.json && replayDoor.json.held === false && replayDoor.json.refusal === 'main-merge-nonce-replayed', `door replay did not refuse main-merge-nonce-replayed: ${replayDoor.stdout}`);
    note('step1 replay at door', { expected: replayDoor.json.refusal, held: replayDoor.json.held });

    const badSigHeaders = signHeaders(goodBody, { tamperSignature: true });
    const badSigBody = bodyFor('scratch-ok', TICKET, THROW);
    const badSig = await routeSend(badSigBody, signHeaders(badSigBody, { tamperSignature: true }));
    save('step1-bad-signature-route.json', badSig);
    // The tampered request body differs from goodBody only in nonce/time? No: same body text; signature is over body.
    assert(badSig.status === 401 && badSig.json && badSig.json.refusal === 'route-signature-invalid', `route bad signature did not refuse route-signature-invalid: ${badSig.text}`);
    const badSigDocBody = bodyFor('scratch-ok', TICKET, THROW);
    const badSigHeaders2 = signHeaders(badSigDocBody);
    badSigHeaders2['x-buffy-signature'] = signHeaders(badSigDocBody, { tamperSignature: true })['x-buffy-signature'];
    const badSigDoor = doorSend(makeDoc(badSigDocBody, badSigHeaders2));
    save('step1-bad-signature-door.json', { status: badSigDoor.status, answer: badSigDoor.json, stderr: badSigDoor.stderr });
    assert(badSigDoor.json && badSigDoor.json.refusal === 'main-merge-signature-invalid', `door bad signature did not refuse main-merge-signature-invalid: ${badSigDoor.stdout}`);
    note('step1 bad signature route', { expected: badSig.json.refusal, held: badSig.json.held });
    note('step1 bad signature door', { expected: badSigDoor.json.refusal, held: badSigDoor.json.held });

    const oldTimeBody = bodyFor('scratch-ok', TICKET, THROW);
    const oldTime = await requestBody(oldTimeBody, { time: Math.floor(Date.now() / 1000) - 301 });
    save('step1-old-timestamp-route.json', oldTime);
    assert(oldTime.status === 401 && oldTime.json && oldTime.json.refusal === 'route-request-stale', `route old timestamp did not refuse route-request-stale: ${oldTime.text}`);
    const oldDoorHeaders = signHeaders(oldTimeBody, { time: Math.floor(Date.now() / 1000) - 301 });
    const oldDoor = doorSend(makeDoc(oldTimeBody, oldDoorHeaders));
    save('step1-old-timestamp-door.json', { status: oldDoor.status, answer: oldDoor.json, stderr: oldDoor.stderr });
    assert(oldDoor.json && oldDoor.json.refusal === 'main-merge-request-stale', `door old timestamp did not refuse main-merge-request-stale: ${oldDoor.stdout}`);
    note('step1 old timestamp route', { expected: oldTime.json.refusal, held: oldTime.json.held });
    note('step1 old timestamp door', { expected: oldDoor.json.refusal, held: oldDoor.json.held });

    const staleTicket = await requestBody(bodyFor('scratch-ok', STALE_TICKET, THROW));
    save('step1-stale-ticket.json', staleTicket);
    assert(staleTicket.status === 200 && staleTicket.json && staleTicket.json.held === false && staleTicket.json.refusal === 'main-merge-ticket-absent', `stale ticket did not refuse main-merge-ticket-absent: ${staleTicket.text}`);
    note('step1 stale/missing ticket', { expected: staleTicket.json.refusal, held: staleTicket.json.held });

    const unknownBranch = await requestBody(bodyFor('does-not-exist-0051', TICKET, THROW));
    save('step1-unknown-branch.json', unknownBranch);
    assert(unknownBranch.status === 200 && unknownBranch.json && unknownBranch.json.refusal === 'main-merge-branch-absent', `unknown branch did not refuse main-merge-branch-absent: ${unknownBranch.text}`);
    note('step1 unknown branch', { expected: unknownBranch.json.refusal, held: unknownBranch.json.held });

    git(THROW, ['worktree', 'add', '-q', THROW_WT_MAIN, 'main']);
    const checkedOut = await requestBody(bodyFor('scratch-ok', TICKET, THROW));
    save('step1-checked-out-main.json', checkedOut);
    git(THROW, ['worktree', 'remove', '--force', THROW_WT_MAIN]);
    assert(checkedOut.status === 200 && checkedOut.json && checkedOut.json.refusal === 'main-merge-main-checked-out', `checked-out main did not refuse main-merge-main-checked-out: ${checkedOut.text}`);
    note('step1 checked-out main', { expected: checkedOut.json.refusal, held: checkedOut.json.held });

    git(THROW, ['worktree', 'add', '-q', THROW_WT_DIRTY, 'scratch-ok']);
    writeFileSync(join(THROW_WT_DIRTY, 'dirty.txt'), 'dirty\n');
    const dirtyTree = await requestBody(bodyFor('scratch-ok', TICKET, THROW));
    save('step1-dirty-tree.json', dirtyTree);
    rmSync(join(THROW_WT_DIRTY, 'dirty.txt'), { force: true });
    git(THROW, ['worktree', 'remove', '--force', THROW_WT_DIRTY]);
    assert(dirtyTree.status === 200 && dirtyTree.json && dirtyTree.json.refusal === 'main-merge-tree-dirty', `dirty tree did not refuse main-merge-tree-dirty: ${dirtyTree.text}`);
    note('step1 dirty tree', { expected: dirtyTree.json.refusal, held: dirtyTree.json.held });

    const nonFF = await requestBody(bodyFor('scratch-bad', TICKET, THROW));
    save('step1-non-fast-forward.json', nonFF);
    assert(nonFF.status === 200 && nonFF.json && nonFF.json.refusal === 'main-merge-not-fast-forward', `non-fast-forward did not refuse main-merge-not-fast-forward: ${nonFF.text}`);
    assert(gitOut(THROW, ['rev-parse', 'refs/heads/main']) === info.okTip, 'throwaway main moved during refusal cases');
    note('step1 non-fast-forward', { expected: nonFF.json.refusal, held: nonFF.json.held });

    // ---------------- STEP 2: real repo refusals, without moving main ----------------
    console.log('STEP 2: real repo refusals without moving main');
    const realMainMid = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
    assert(realMainMid === realMainBefore, 'real main changed during step 1');

    const realBadSigBody = bodyFor('wick/buffy-main-merge', TICKET, ROOT);
    const realBadSig = await routeSend(realBadSigBody, signHeaders(realBadSigBody, { tamperSignature: true }));
    save('step2-bad-signature-route.json', realBadSig);
    assert(realBadSig.status === 401 && realBadSig.json && realBadSig.json.refusal === 'route-signature-invalid', `real repo bad signature did not refuse route-signature-invalid: ${realBadSig.text}`);
    note('step2 bad signature', { expected: realBadSig.json.refusal, held: realBadSig.json.held });

    const realOldBody = bodyFor('wick/buffy-main-merge', TICKET, ROOT);
    const realOld = await requestBody(realOldBody, { time: Math.floor(Date.now() / 1000) - 301 });
    save('step2-old-timestamp-route.json', realOld);
    assert(realOld.status === 401 && realOld.json && realOld.json.refusal === 'route-request-stale', `real repo old timestamp did not refuse route-request-stale: ${realOld.text}`);
    note('step2 old timestamp', { expected: realOld.json.refusal, held: realOld.json.held });

    const realTicket = await requestBody(bodyFor('wick/buffy-main-merge', STALE_TICKET, ROOT));
    save('step2-stale-ticket.json', realTicket);
    assert(realTicket.status === 200 && realTicket.json && realTicket.json.refusal === 'main-merge-ticket-absent', `real repo stale ticket did not refuse main-merge-ticket-absent: ${realTicket.text}`);
    note('step2 stale/missing ticket', { expected: realTicket.json.refusal, held: realTicket.json.held });

    const realUnknown = await requestBody(bodyFor('no-such-branch-buffy-0051', TICKET, ROOT));
    save('step2-unknown-branch.json', realUnknown);
    assert(realUnknown.status === 200 && realUnknown.json && realUnknown.json.refusal === 'main-merge-branch-absent', `real repo unknown branch did not refuse main-merge-branch-absent: ${realUnknown.text}`);
    note('step2 unknown branch', { expected: realUnknown.json.refusal, held: realUnknown.json.held });

    const realDirtyBody = bodyFor('wick/buffy-main-merge', TICKET, ROOT);
    const realDirty = await requestBody(realDirtyBody);
    save('step2-dirty-tree.json', realDirty);
    assert(realDirty.status === 200 && realDirty.json && realDirty.json.held === false && realDirty.json.refusal === 'main-merge-tree-dirty', `real repo dirty tree did not refuse main-merge-tree-dirty: ${realDirty.text}`);
    note('step2 dirty tree', { expected: realDirty.json.refusal, held: realDirty.json.held });
    const realReplayRoute = await routeSend(realDirtyBody, realDirty.headers);
    save('step2-replay-route.json', realReplayRoute);
    assert(realReplayRoute.status === 401 && realReplayRoute.json && realReplayRoute.json.refusal === 'route-nonce-replayed', `real repo replay did not refuse route-nonce-replayed: ${realReplayRoute.text}`);
    note('step2 replay through route', { expected: realReplayRoute.json.refusal, held: realReplayRoute.json.held });
    const realDirtyDoc = makeDoc(realDirtyBody, realDirty.headers);
    const realReplayDoor = doorSend(realDirtyDoc);
    save('step2-replay-door.json', { status: realReplayDoor.status, answer: realReplayDoor.json, stderr: realReplayDoor.stderr });
    assert(realReplayDoor.json && realReplayDoor.json.refusal === 'main-merge-nonce-replayed', `real repo door replay did not refuse main-merge-nonce-replayed: ${realReplayDoor.stdout}`);
    note('step2 replay at door', { expected: realReplayDoor.json.refusal, held: realReplayDoor.json.held });

    let addedMainWt = false;
    try {
      const porcelain = gitOut(ROOT, ['worktree', 'list', '--porcelain']);
      if (!/branch refs\/heads\/main(\r?\n|$)/.test(porcelain)) {
        git(ROOT, ['worktree', 'add', '--no-checkout', REAL_MAIN_WT, 'main']);
        addedMainWt = true;
      }
      const realCheckedOut = await requestBody(bodyFor('wick/buffy-main-merge', TICKET, ROOT));
      save('step2-checked-out-main.json', realCheckedOut);
      assert(realCheckedOut.status === 200 && realCheckedOut.json && realCheckedOut.json.refusal === 'main-merge-main-checked-out', `real repo checked-out main did not refuse main-merge-main-checked-out: ${realCheckedOut.text}`);
      note('step2 checked-out main', { expected: realCheckedOut.json.refusal, held: realCheckedOut.json.held });
    } finally {
      if (addedMainWt) {
        git(ROOT, ['worktree', 'remove', '--force', REAL_MAIN_WT], { allowFail: true });
        rmSync(REAL_MAIN_WT, { recursive: true, force: true });
      }
    }

    const realMainAfterStep2 = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
    assert(realMainAfterStep2 === realMainBefore, 'real main changed during step 2');
    save('step2-real-main.json', { before: realMainBefore, after: realMainAfterStep2, unchanged: true, non_fast_forward_triggerable_without_cleaning_dirty_tree: false });
    note('step2 real main unchanged', { expected: realMainAfterStep2, held: true });

    // ---------------- STEP 3: accepted fast-forward in a scratch clone ----------------
    console.log('STEP 3: accepted fast-forward in a scratch clone');
    rmSync(SCRATCH, { recursive: true, force: true });
    git(PROBE, ['clone', '--shared', '--bare', '--branch', 'main', ROOT, SCRATCH]);
    git(SCRATCH, ['config', 'user.name', 'Wick']);
    git(SCRATCH, ['config', 'user.email', 'wick@family']);
    const scratchBase = gitOut(SCRATCH, ['rev-parse', 'refs/heads/main']);
    assert(gitOut(SCRATCH, ['rev-parse', '--is-bare-repository']) === 'true', 'scratch clone is not a bare shared clone');
    const porcelainScratch = gitOut(SCRATCH, ['worktree', 'list', '--porcelain']);
    assert(!/branch refs\/heads\/main(\r?\n|$)/.test(porcelainScratch), 'scratch clone still checks out main');
    const blob = gitOut(SCRATCH, ['hash-object', '-w', '--stdin'], { input: 'signed main-merge throwaway\n' });
    const tree = gitOut(SCRATCH, ['mktree'], { input: `100644 blob ${blob}\tsigned-merge-throwaway.txt\n` });
    const commit = gitOut(SCRATCH, ['commit-tree', tree, '-p', scratchBase, '-m', 'throwaway branch for signed main-merge']);
    git(SCRATCH, ['update-ref', 'refs/heads/scratch-ff', commit]);
    save('step3-scratch-before.json', { base: scratchBase, branch: 'scratch-ff', branch_tip: commit, porcelain: porcelainScratch });

    const client = runClient(['--url', BASE, '--key', PROBE_KEY, '--ticket', TICKET, '--branch', 'scratch-ff', '--repo', SCRATCH]);
    let clientJson = null;
    try { clientJson = JSON.parse(client.stdout); } catch { /* checked below */ }
    save('step3-client-merge.json', { status: client.status, stdout: client.stdout, stderr: client.stderr });
    if (!(client.status === 0 && clientJson && clientJson.held === true)) fail(`client accepted-path merge failed: status=${client.status} stdout=${client.stdout} stderr=${client.stderr}`);
    assert(client.stderr.includes('refusal=main-merge-branch-is-main'), 'client did not show safe refusal before merge');
    const scratchAfter = gitOut(SCRATCH, ['rev-parse', 'refs/heads/main']);
    assert(scratchAfter === commit, 'scratch clone main did not fast-forward to scratch-ff tip');
    assert(clientJson.old_main === scratchBase && clientJson.new_main === commit, 'client answer heads do not match scratch clone');
    assert(gitOut(ROOT, ['rev-parse', 'refs/heads/main']) === realMainBefore, 'real repo main changed during step 3');
    save('step3-scratch-after.json', { main_before: scratchBase, main_after: scratchAfter, branch_tip: commit, real_main: realMainBefore, client_answer: clientJson, client_stderr: client.stderr });
    note('step3 accepted fast-forward', { expected: 'held true', held: clientJson.held });

    save('summary.json', {
      at: new Date().toISOString(),
      real_main_before: realMainBefore,
      real_main_after: gitOut(ROOT, ['rev-parse', 'refs/heads/main']),
      throwaway_main: gitOut(THROW, ['rev-parse', 'refs/heads/main']),
      scratch_main: scratchAfter,
      checks: EVIDENCE_LOG,
      all_held: true,
    });
    console.log('ALL SIGNED MAIN-MERGE PROOFS PASSED');
  } finally {
    route.kill();
    await new Promise((r) => setTimeout(r, 300));
    save('probe-route.log', { stdout: routeOut, stderr: routeErr });
  }
}

main().catch((error) => {
  save('failure.json', { at: new Date().toISOString(), error: error.message, stack: error.stack, checks: EVIDENCE_LOG });
  fail(error.message);
});
