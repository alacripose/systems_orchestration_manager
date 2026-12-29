// Guard-narrowing proof runner for T-BUFFY-0051.
// Probe key only. Nothing here copies or uses Buffy's private key.
// Steps stop at the first failure. Throwaway cases use fresh repos under the probe folder.
import { createPrivateKey, createPublicKey, createHash, sign, randomBytes } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join } from 'node:path';

const ROOT = 'F:/Documents/systems_orchestration_manager';
const BRANCH_WT = ROOT + '/lives/wick/buffy-main-merge';
const PROBE_WORK = BRANCH_WT + '/probes/T-BUFFY-0051';
const COMMITTED = BRANCH_WT + '/projects/basement-chat/probes/T-BUFFY-0051/guard-narrowing';
const EVID = COMMITTED + '/evidence';
const DOOR = 'F:/agent_god_build/targets/office/release/devkit-example.exe';
const PROBE_KEY = join(PROBE_WORK, 'probe.key');
const PROBE_PUB = join(PROBE_WORK, 'probe.pub');
const PROBE_MARKER = join(PROBE_WORK, 'devkit-marker.json');
const THROW_ROOT = join(PROBE_WORK, 'guard-throwaway');
const NONCE_DIR = join(PROBE_WORK, 'guard-nonces');
const OUTBOX = join(PROBE_WORK, 'guard-commons-outbox.jsonl');
const REAL_MAIN_WT = join(PROBE_WORK, 'guard-real-main-wt');
const TICKET = 'T-BUFFY-0051';
const STALE_TICKET = 'T-BUFFY-9999';
const ROUTE_PATH = '/door/main-merge';
const CHECKS = [];

function save(name, value) {
  writeFileSync(join(EVID, name), JSON.stringify(value, null, 2) + '\n');
}
function note(name, value) {
  CHECKS.push({ name, ...value });
  console.log(`${CHECKS.length}. ${name}: ${value.expected || value.held || ''}`);
}
function fail(message) {
  console.error('PROOF FAILED: ' + message);
  process.exit(1);
}
function assert(condition, message) {
  if (!condition) fail(message);
}
function git(cwd, args, opts = {}) {
  const r = spawnSync('git', ['-C', cwd, ...args], { encoding: 'utf8', ...opts, maxBuffer: 64 * 1024 * 1024 });
  if (r.status !== 0 && !opts.allowFail) {
    throw new Error(`git ${args.join(' ')} in ${cwd} failed (${r.status}): ${r.stderr || r.stdout}`);
  }
  return r;
}
function gitOut(cwd, args, opts = {}) {
  return git(cwd, args, opts).stdout.trim();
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

function signedDoc(body, opts = {}) {
  const time = String(Math.floor(Date.now() / 1000));
  const nonce = randomBytes(16).toString('hex');
  const canonical = `POST\n${ROUTE_PATH}\n\n${body}`;
  let sig = sign(null, Buffer.from(canonical, 'utf8'), probeKey);
  if (opts.tamperSignature) {
    sig = Buffer.from(sig);
    sig[0] ^= 0x01;
  }
  return {
    method: 'POST',
    path: ROUTE_PATH,
    query: '',
    body,
    public_key: probePub.export({ format: 'pem', type: 'spki' }).toString(),
    time,
    nonce,
    signature: sig.toString('base64'),
  };
}
function bodyFor(branch, ticket, repo, extra = {}) {
  const obj = { op: 'main-merge', branch, ticket };
  if (repo) obj.repo = repo;
  return JSON.stringify({ ...obj, ...extra });
}
function doorSend(doc) {
  const r = spawnSync(DOOR, ['main-merge', '--signed-request', '-'], {
    input: JSON.stringify(doc),
    encoding: 'utf8',
    maxBuffer: 64 * 1024 * 1024,
    env: {
      ...process.env,
      DEVKIT_ROOT: ROOT,
      DEVKIT_MARKER: PROBE_MARKER,
      BUFFY_MAIN_MERGE_PUBKEY: PROBE_PUB,
      DEVKIT_MAIN_MERGE_NONCE_DIR: NONCE_DIR,
      DEVKIT_OUTBOX_STATE: OUTBOX,
    },
  });
  let json = null;
  try { json = JSON.parse(r.stdout); } catch { /* keep raw */ }
  return { status: r.status, stdout: r.stdout, stderr: r.stderr, json };
}
function request(branch, ticket, repo, opts = {}) {
  const body = bodyFor(branch, ticket, repo);
  const doc = signedDoc(body, opts);
  const sent = doorSend(doc);
  return { body, doc, ...sent };
}
function requireRefusal(result, code, repo, base, label) {
  assert(result.json && result.json.held === false, `${label}: no held=false answer: ${result.stdout}`);
  assert(result.json.refusal === code, `${label}: expected ${code}, got ${result.json.refusal}`);
  assert(gitOut(repo, ['rev-parse', 'refs/heads/main']) === base, `${label}: main moved`);
  if ('old_main' in result.json) assert(result.json.old_main === base, `${label}: answer old_main changed`);
  if ('new_main' in result.json) assert(result.json.new_main === base, `${label}: answer new_main changed`);
}
function freshRepo(name) {
  const dir = join(THROW_ROOT, name);
  rmSync(dir, { recursive: true, force: true });
  rmSync(dir + '-wt-main', { recursive: true, force: true });
  mkdirSync(dir, { recursive: true });
  git(dir, ['init', '-q', '-b', 'main']);
  git(dir, ['config', 'user.name', 'Wick']);
  git(dir, ['config', 'user.email', 'wick@family']);
  writeFileSync(join(dir, 'file.txt'), 'base1\n');
  git(dir, ['add', 'file.txt']);
  git(dir, ['commit', '-q', '-m', 'base1']);
  const base1 = gitOut(dir, ['rev-parse', 'refs/heads/main']);
  writeFileSync(join(dir, 'base2.txt'), 'base2\n');
  git(dir, ['add', 'base2.txt']);
  git(dir, ['commit', '-q', '-m', 'base2']);
  const base = gitOut(dir, ['rev-parse', 'refs/heads/main']);
  git(dir, ['checkout', '-q', '-b', 'scratch-ok']);
  writeFileSync(join(dir, 'ok.txt'), 'ok1\n');
  git(dir, ['add', 'ok.txt']);
  git(dir, ['commit', '-q', '-m', 'ok1']);
  const okTip = gitOut(dir, ['rev-parse', 'refs/heads/scratch-ok']);
  git(dir, ['checkout', '-q', '-b', 'scratch-bad', base1]);
  writeFileSync(join(dir, 'bad.txt'), 'bad\n');
  git(dir, ['add', 'bad.txt']);
  git(dir, ['commit', '-q', '-m', 'bad']);
  const badTip = gitOut(dir, ['rev-parse', 'refs/heads/scratch-bad']);
  git(dir, ['checkout', '-q', '--detach', base]);
  return { dir, base, base1, okTip, badTip };
}

function main() {
  rmSync(EVID, { recursive: true, force: true });
  mkdirSync(EVID, { recursive: true });
  rmSync(THROW_ROOT, { recursive: true, force: true });
  mkdirSync(THROW_ROOT, { recursive: true });
  rmSync(NONCE_DIR, { recursive: true, force: true });
  mkdirSync(NONCE_DIR, { recursive: true });
  writeFileSync(OUTBOX, '');
  rmSync(REAL_MAIN_WT, { recursive: true, force: true });

  const realMainBefore = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
  const originMainBefore = gitOut(ROOT, ['rev-parse', 'refs/remotes/origin/main']);
  save('before.json', {
    at: new Date().toISOString(),
    branch_head: gitOut(BRANCH_WT, ['rev-parse', 'HEAD']),
    candidate_sha256: createHash('sha256').update(readFileSync(DOOR)).digest('hex'),
    probe_fingerprint: probeFingerprint,
    real_main_before: realMainBefore,
    origin_main_before: originMainBefore,
    probe_public_present: existsSync(PROBE_PUB),
  });

  const emit = spawnSync(DOOR, [
    'drift', '--emit', '--path', PROBE_MARKER, '--ticket', TICKET,
    '--key-a', join(ROOT, 'keys/release-a.key'), '--key-b', join(ROOT, 'keys/release-b.key'),
  ], { encoding: 'utf8', env: { ...process.env, DEVKIT_ROOT: ROOT }, maxBuffer: 16 * 1024 * 1024 });
  save('probe-marker-emit.json', { status: emit.status, stdout: emit.stdout, stderr: emit.stderr });
  assert(emit.status === 0, `probe marker emit failed: ${emit.stderr || emit.stdout}`);
  const probeMarker = JSON.parse(readFileSync(PROBE_MARKER, 'utf8'));
  assert(probeMarker.parent_commit === gitOut(BRANCH_WT, ['rev-parse', 'HEAD']), 'probe marker parent is not branch head');
  const check = spawnSync(DOOR, ['drift', '--check', '--path', PROBE_MARKER, '--ticket', TICKET], {
    encoding: 'utf8', env: { ...process.env, DEVKIT_ROOT: ROOT, DEVKIT_MARKER: PROBE_MARKER },
  });
  save('probe-marker-check.json', { status: check.status, stdout: check.stdout, stderr: check.stderr });
  assert(check.status === 0, `probe marker check failed: ${check.stderr || check.stdout}`);
  save('probe-marker.json', probeMarker);

  // 1. Good signed merge succeeds while the worktree holds uncommitted and untracked files.
  const good = freshRepo('good-dirty');
  writeFileSync(join(good.dir, 'file.txt'), 'base1\nuncommitted change\n');
  writeFileSync(join(good.dir, 'untracked-note.txt'), 'untracked\n');
  const goodRes = request('scratch-ok', TICKET, good.dir);
  save('good-dirty-signed-merge.json', {
    status: goodRes.status,
    answer: goodRes.json,
    tree_status_before: gitOut(good.dir, ['status', '--porcelain']),
    main_before: good.base,
    main_after: gitOut(good.dir, ['rev-parse', 'refs/heads/main']),
    dirty_tracked_after: readFileSync(join(good.dir, 'file.txt'), 'utf8'),
    untracked_after: readFileSync(join(good.dir, 'untracked-note.txt'), 'utf8'),
  });
  assert(goodRes.json && goodRes.json.held === true, `good dirty-tree signed merge did not hold: ${goodRes.stdout}`);
  assert(gitOut(good.dir, ['rev-parse', 'refs/heads/main']) === good.okTip, 'good dirty-tree merge did not move main to scratch-ok');
  assert(goodRes.json.old_main === good.base && goodRes.json.new_main === good.okTip, 'good dirty-tree answer heads wrong');
  assert(readFileSync(join(good.dir, 'file.txt'), 'utf8').includes('uncommitted change'), 'dirty tracked file was changed by merge');
  assert(existsSync(join(good.dir, 'untracked-note.txt')), 'untracked file was removed by merge');
  assert(gitOut(good.dir, ['rev-parse', '--abbrev-ref', 'HEAD']) === 'HEAD', 'main became checked out');
  note('good signed merge with uncommitted and untracked files', { expected: 'held true', held: goodRes.json.held });

  // 2. Checked-out main refuses.
  const co = freshRepo('checked-out-main');
  git(co.dir, ['worktree', 'add', '-q', co.dir + '-wt-main', 'main']);
  const coRes = request('scratch-ok', TICKET, co.dir);
  save('checked-out-main.json', { status: coRes.status, answer: coRes.json, main_before: co.base, main_after: gitOut(co.dir, ['rev-parse', 'refs/heads/main']) });
  git(co.dir, ['worktree', 'remove', '--force', co.dir + '-wt-main']);
  requireRefusal(coRes, 'main-merge-main-checked-out', co.dir, co.base, 'checked-out main');
  note('checked-out main', { expected: coRes.json.refusal, held: coRes.json.held });

  // 3. MERGE_HEAD present refuses with its own name.
  const mh = freshRepo('merge-head');
  git(mh.dir, ['checkout', '-q', '-b', 'scratch-hold']);
  git(mh.dir, ['checkout', '-q', '-b', 'merge-side']);
  writeFileSync(join(mh.dir, 'side.txt'), 'side\n');
  git(mh.dir, ['add', 'side.txt']);
  git(mh.dir, ['commit', '-q', '-m', 'side']);
  git(mh.dir, ['checkout', '-q', 'scratch-hold']);
  git(mh.dir, ['merge', '--no-commit', '--no-ff', 'merge-side']);
  const mergeHeadExists = existsSync(join(mh.dir, '.git', 'MERGE_HEAD'));
  const mergeUnmerged = gitOut(mh.dir, ['ls-files', '--unmerged']);
  const mhRes = request('scratch-ok', TICKET, mh.dir);
  save('merge-head-present.json', {
    status: mhRes.status,
    answer: mhRes.json,
    merge_head_exists: mergeHeadExists,
    unmerged_count: mergeUnmerged ? mergeUnmerged.split('\n').length : 0,
    main_before: mh.base,
    main_after: gitOut(mh.dir, ['rev-parse', 'refs/heads/main']),
  });
  git(mh.dir, ['merge', '--abort'], { allowFail: true });
  assert(mergeHeadExists, 'MERGE_HEAD was not created for the merge-head case');
  assert(mergeUnmerged === '', 'merge-head case unexpectedly has an unmerged index');
  requireRefusal(mhRes, 'main-merge-merge-head-present', mh.dir, mh.base, 'MERGE_HEAD present');
  note('MERGE_HEAD present', { expected: mhRes.json.refusal, held: mhRes.json.held });

  // 4. Unmerged index refuses with its own name, without MERGE_HEAD.
  const ui = freshRepo('unmerged-index');
  const blob1 = gitOut(ui.dir, ['hash-object', '-w', '--stdin'], { input: 'ours\n' });
  const blob2 = gitOut(ui.dir, ['hash-object', '-w', '--stdin'], { input: 'theirs\n' });
  const blob3 = gitOut(ui.dir, ['hash-object', '-w', '--stdin'], { input: 'base\n' });
  git(ui.dir, ['update-index', '--index-info'], {
    input: [
      `100644 ${blob3} 1${String.fromCharCode(9)}conflict.txt`,
      `100644 ${blob1} 2${String.fromCharCode(9)}conflict.txt`,
      `100644 ${blob2} 3${String.fromCharCode(9)}conflict.txt`,
      '',
    ].join(String.fromCharCode(10)),
  });
  const unmerged = gitOut(ui.dir, ['ls-files', '--unmerged']);
  const uiRes = request('scratch-ok', TICKET, ui.dir);
  save('unmerged-index.json', {
    status: uiRes.status,
    answer: uiRes.json,
    unmerged_entries: unmerged.split('\n').filter(Boolean),
    merge_head_exists: existsSync(join(ui.dir, '.git', 'MERGE_HEAD')),
    main_before: ui.base,
    main_after: gitOut(ui.dir, ['rev-parse', 'refs/heads/main']),
  });
  assert(unmerged.length > 0, 'unmerged index was not created');
  assert(!existsSync(join(ui.dir, '.git', 'MERGE_HEAD')), 'unmerged-index case unexpectedly has MERGE_HEAD');
  requireRefusal(uiRes, 'main-merge-unmerged-index', ui.dir, ui.base, 'unmerged index');
  note('unmerged index', { expected: uiRes.json.refusal, held: uiRes.json.held });

  // 5. Rebase in progress refuses with its own name.
  const rb = freshRepo('rebase');
  git(rb.dir, ['checkout', '-q', '-b', 'rebase-hold']);
  writeFileSync(join(rb.dir, 'file.txt'), 'hold change\n');
  git(rb.dir, ['add', 'file.txt']);
  git(rb.dir, ['commit', '-q', '-m', 'hold change']);
  git(rb.dir, ['checkout', '-q', '-b', 'rebase-side', rb.base]);
  writeFileSync(join(rb.dir, 'file.txt'), 'side change\n');
  git(rb.dir, ['add', 'file.txt']);
  git(rb.dir, ['commit', '-q', '-m', 'side change']);
  git(rb.dir, ['checkout', '-q', 'rebase-hold']);
  const rebaseRun = git(rb.dir, ['rebase', 'rebase-side'], { allowFail: true });
  const rebaseDir = existsSync(join(rb.dir, '.git', 'rebase-merge')) || existsSync(join(rb.dir, '.git', 'rebase-apply'));
  const rbRes = request('scratch-ok', TICKET, rb.dir);
  save('rebase-in-progress.json', {
    status: rbRes.status,
    answer: rbRes.json,
    rebase_status: rebaseRun.status,
    rebase_dir_exists: rebaseDir,
    main_before: rb.base,
    main_after: gitOut(rb.dir, ['rev-parse', 'refs/heads/main']),
  });
  git(rb.dir, ['rebase', '--abort'], { allowFail: true });
  assert(rebaseDir, 'rebase state was not created');
  requireRefusal(rbRes, 'main-merge-rebase-in-progress', rb.dir, rb.base, 'rebase in progress');
  note('rebase in progress', { expected: rbRes.json.refusal, held: rbRes.json.held });

  // 6. Non-fast-forward refuses.
  const nf = freshRepo('non-fast-forward');
  const nfRes = request('scratch-bad', TICKET, nf.dir);
  save('non-fast-forward.json', { status: nfRes.status, answer: nfRes.json, main_before: nf.base, main_after: gitOut(nf.dir, ['rev-parse', 'refs/heads/main']) });
  requireRefusal(nfRes, 'main-merge-not-fast-forward', nf.dir, nf.base, 'non-fast-forward');
  note('non-fast-forward', { expected: nfRes.json.refusal, held: nfRes.json.held });

  // 7. Bad signature refuses.
  const bs = freshRepo('bad-signature');
  const bsRes = request('scratch-ok', TICKET, bs.dir, { tamperSignature: true });
  save('bad-signature.json', { status: bsRes.status, answer: bsRes.json, main_before: bs.base, main_after: gitOut(bs.dir, ['rev-parse', 'refs/heads/main']) });
  requireRefusal(bsRes, 'main-merge-signature-invalid', bs.dir, bs.base, 'bad signature');
  note('bad signature', { expected: bsRes.json.refusal, held: bsRes.json.held });

  // 8. Unchanged ticket and branch guards.
  const ug = freshRepo('unchanged-guards');
  const stale = request('scratch-ok', STALE_TICKET, ug.dir);
  save('stale-ticket.json', { status: stale.status, answer: stale.json, main_before: ug.base, main_after: gitOut(ug.dir, ['rev-parse', 'refs/heads/main']) });
  requireRefusal(stale, 'main-merge-ticket-absent', ug.dir, ug.base, 'stale ticket');
  const unknown = request('no-such-branch-guard', TICKET, ug.dir);
  save('unknown-branch.json', { status: unknown.status, answer: unknown.json, main_before: ug.base, main_after: gitOut(ug.dir, ['rev-parse', 'refs/heads/main']) });
  requireRefusal(unknown, 'main-merge-branch-absent', ug.dir, ug.base, 'unknown branch');
  note('stale ticket guard unchanged', { expected: stale.json.refusal, held: stale.json.held });
  note('unknown branch guard unchanged', { expected: unknown.json.refusal, held: unknown.json.held });

  // 9. Real repo: one checked-out-main refusal read only; do not merge real main.
  let addedMainWt = false;
  let realCheckedOut = null;
  let realCheckedOutError = null;
  const porcelain = gitOut(ROOT, ['worktree', 'list', '--porcelain']);
  const mainAlreadyCheckedOut = /branch refs\/heads\/main(\r?\n|$)/.test(porcelain);
  try {
    if (!mainAlreadyCheckedOut) {
      const add = git(ROOT, ['worktree', 'add', '--no-checkout', REAL_MAIN_WT, 'main'], { allowFail: true });
      addedMainWt = add.status === 0;
      if (!addedMainWt) realCheckedOutError = `worktree add failed: ${add.stderr || add.stdout}`;
    } else {
      realCheckedOutError = 'main was already checked out; refusing to send any request without a probe worktree';
    }
    if (addedMainWt) {
      realCheckedOut = request('wick/buffy-main-merge', TICKET, ROOT);
      save('real-checked-out-main.json', {
        at: new Date().toISOString(),
        status: realCheckedOut.status,
        answer: realCheckedOut.json,
        worktree: REAL_MAIN_WT,
        real_main_before: realMainBefore,
        real_main_after: gitOut(ROOT, ['rev-parse', 'refs/heads/main']),
        origin_main_before: originMainBefore,
        origin_main_after: gitOut(ROOT, ['rev-parse', 'refs/remotes/origin/main']),
      });
      assert(realCheckedOut.json && realCheckedOut.json.held === false && realCheckedOut.json.refusal === 'main-merge-main-checked-out', `real checked-out main did not refuse main-merge-main-checked-out: ${realCheckedOut.stdout}`);
      assert(gitOut(ROOT, ['rev-parse', 'refs/heads/main']) === realMainBefore, 'real main moved during checked-out refusal');
      note('real repo checked-out main refusal', { expected: realCheckedOut.json.refusal, held: realCheckedOut.json.held });
    }
  } finally {
    if (addedMainWt) {
      git(ROOT, ['worktree', 'remove', '--force', REAL_MAIN_WT], { allowFail: true });
      rmSync(REAL_MAIN_WT, { recursive: true, force: true });
    }
  }
  if (realCheckedOutError && !realCheckedOut) {
    save('real-checked-out-main-skipped.json', { at: new Date().toISOString(), skipped: true, reason: realCheckedOutError });
    note('real repo checked-out main refusal', { expected: 'skipped: ' + realCheckedOutError, held: false });
  }

  const realMainAfter = gitOut(ROOT, ['rev-parse', 'refs/heads/main']);
  const originMainAfter = gitOut(ROOT, ['rev-parse', 'refs/remotes/origin/main']);
  assert(realMainAfter === realMainBefore, 'real main changed during proof');
  assert(originMainAfter === originMainBefore, 'origin/main changed during proof');
  save('summary.json', {
    at: new Date().toISOString(),
    branch_head_before_commit: gitOut(BRANCH_WT, ['rev-parse', 'HEAD']),
    candidate_door_digest: probeMarker.door_digest,
    candidate_source_digest: probeMarker.source_digest,
    real_main_before: realMainBefore,
    real_main_after: realMainAfter,
    origin_main_before: originMainBefore,
    origin_main_after: originMainAfter,
    checks: CHECKS,
    all_held: true,
  });
  console.log('ALL GUARD-NARROWING PROOFS PASSED');
}

try {
  main();
} catch (error) {
  save('failure.json', { at: new Date().toISOString(), error: error.message, stack: error.stack, checks: CHECKS });
  fail(error.message);
}
