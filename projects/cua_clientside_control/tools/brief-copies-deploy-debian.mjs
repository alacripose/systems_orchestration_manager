#!/usr/bin/env node
// Deploy the Debian dev-kit header fixture from a committed tree through the office door.
// It reads the fixture block from <commit>:AGENTS.md, splices it into the live Debian copy,
// recomputes the Debian Register digest, and writes the result through door debian-write.
// This is a deploy step, not the read-only check.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { spawnSync, execFileSync } from 'node:child_process';
import { blake3Hex } from './skydive-fast/blake3.mjs';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const DEFAULT_ROOT = path.resolve(SCRIPT_DIR, '../../..');
const DEFAULT_DEBIAN_PATH = '/home/alacrity/cua-devkit/AGENTS.md';
const BEGIN = '**family-permanent-fixture:begin**';
const END = '**family-permanent-fixture:end**';
const REGISTER_RE = /^\*\*Register digest:\*\* `blake3:[0-9a-f]{64}`\s*$/m;

function usage() {
  return 'usage: brief-copies-deploy-debian.mjs --commit <git-sha-or-ref> [--root <repo-root>] [--door <door-exe>] [--debian-path <path>] [--ticket <id>] [--dry-run]';
}

function parseArgs(argv) {
  const options = {
    root: process.env.BRIEF_REPO_ROOT || DEFAULT_ROOT,
    commit: '',
    door: process.env.BRIEF_DOOR || '',
    debianPath: DEFAULT_DEBIAN_PATH,
    ticket: process.env.BRIEF_DEBIAN_TICKET || 'T-BUFFY-0046@debian',
    dryRun: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') { console.log(usage()); process.exit(0); }
    if (arg === '--commit') { options.commit = argv[++i] || ''; continue; }
    if (arg === '--root') { options.root = argv[++i] || ''; continue; }
    if (arg === '--door') { options.door = argv[++i] || ''; continue; }
    if (arg === '--debian-path') { options.debianPath = argv[++i] || ''; continue; }
    if (arg === '--ticket') { options.ticket = argv[++i] || ''; continue; }
    if (arg === '--dry-run') { options.dryRun = true; continue; }
    throw new Error('unknown argument: ' + arg);
  }
  if (!options.commit) throw new Error('--commit is required');
  if (!options.root) throw new Error('--root is empty');
  if (!options.debianPath.startsWith('/')) throw new Error('--debian-path must be absolute');
  return options;
}

function sha256(bytes) {
  return crypto.createHash('sha256').update(bytes).digest('hex');
}

function doorEnv(root) {
  const officeRoot = path.resolve(root, '../../..');
  const env = { ...process.env, MSYS2_ARG_CONV_EXCL: '*' };
  if (!env.DEVKIT_ROOT) env.DEVKIT_ROOT = officeRoot;
  return { env, officeRoot };
}

function runDoor(door, args, options = {}) {
  const result = spawnSync(door, args, {
    encoding: options.encoding || 'utf8',
    input: options.input,
    env: options.env,
    maxBuffer: 64 * 1024 * 1024,
  });
  if (result.error) throw result.error;
  return result;
}

function readDebian(door, debianPath, ticket, env) {
  const result = runDoor(door, ['debian-read', '--path', debianPath, '--ticket', ticket], { env });
  let answer;
  try { answer = JSON.parse(result.stdout || '{}'); } catch { answer = {}; }
  if (result.status !== 0 || answer.held !== true) {
    throw new Error('debian-read refused: ' + (answer.refusal || result.stderr || result.stdout));
  }
  return answer;
}

function fixtureFromCommit(root, commit) {
  const text = execFileSync('git', ['-C', root, 'show', commit + ':AGENTS.md'], {
    encoding: 'utf8',
    maxBuffer: 64 * 1024 * 1024,
  }).replace(/\r\n/g, '\n');
  const start = text.indexOf(BEGIN);
  const end = text.indexOf(END) + END.length;
  if (start < 0 || end < END.length) throw new Error('fixture absent in commit AGENTS.md');
  const fixture = text.slice(start, end);
  if (!fixture.includes('a plain answer ends the turn')) {
    throw new Error('committed F: header fixture does not carry the plain-answer wording');
  }
  return fixture;
}

function buildDebianContent(currentText, fixture) {
  const current = currentText.replace(/\r\n/g, '\n');
  const start = current.indexOf(BEGIN);
  const end = current.indexOf(END) + END.length;
  if (start < 0 || end < END.length) throw new Error('fixture absent in live Debian copy');
  let next = current.slice(0, start) + fixture + current.slice(end);
  if (!REGISTER_RE.test(next)) throw new Error('live Debian copy carries no Register digest line');
  const payload = next.replace(REGISTER_RE, '**Register digest:**');
  const register = 'blake3:' + blake3Hex(Buffer.from(payload, 'utf8'));
  next = next.replace(REGISTER_RE, '**Register digest:** `' + register + '`');
  if (!next.endsWith('\n')) next += '\n';
  return { next, register };
}

function main() {
  let options;
  try { options = parseArgs(process.argv.slice(2)); } catch (error) {
    console.error('ERROR ' + error.message);
    console.error(usage());
    process.exit(2);
  }
  const root = path.resolve(options.root);
  const { env, officeRoot } = doorEnv(root);
  const door = options.door || path.join(officeRoot, 'orchestration-devkit', 'target', 'release', 'devkit-example.exe');
  const fixture = fixtureFromCommit(root, options.commit);
  const beforeAnswer = readDebian(door, options.debianPath, options.ticket, env);
  const beforeText = beforeAnswer.content;
  const beforeBytes = Buffer.from(beforeText, 'utf8');
  const { next, register } = buildDebianContent(beforeText, fixture);
  const nextBytes = Buffer.from(next, 'utf8');
  const receipt = {
    schema: 'cua_clientside_control.brief-copies-deploy/1',
    ticket: options.ticket,
    commit: options.commit,
    debian_path: options.debianPath,
    fixture_from: options.commit + ':AGENTS.md',
    before: { bytes: beforeBytes.length, sha256: sha256(beforeBytes), blake3: beforeAnswer.digest || '' },
    after: { bytes: nextBytes.length, sha256: sha256(nextBytes), register_digest: register },
    dry_run: options.dryRun,
  };
  if (options.dryRun) {
    console.log(JSON.stringify(receipt, null, 2));
    return;
  }
  const first = runDoor(door, ['debian-write', '--path', options.debianPath, '--ticket', options.ticket, '--encoding', 'base64'], {
    env,
    encoding: 'base64',
    input: nextBytes.toString('base64'),
  });
  let firstAnswer;
  try { firstAnswer = JSON.parse(first.stdout || '{}'); } catch { firstAnswer = {}; }
  if (!firstAnswer.claim) {
    throw new Error('debian-write gave no claim: ' + (firstAnswer.refusal || first.stderr || first.stdout));
  }
  const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'brief-deploy-'));
  const claimPath = path.join(tempDir, 'claim.txt');
  const proofPath = path.join(tempDir, 'proof.json');
  try {
    fs.writeFileSync(claimPath, firstAnswer.claim, 'utf8');
    const signer = runDoor(door, ['envelope', 'sign', claimPath, 'keys/release-a.key', 'keys/release-b.key'], { env });
    if (signer.status !== 0) throw new Error('envelope sign failed: ' + (signer.stderr || signer.stdout));
    fs.writeFileSync(proofPath, signer.stdout, 'utf8');
    const second = runDoor(door, ['debian-write', '--path', options.debianPath, '--ticket', options.ticket, '--encoding', 'base64', '--proof', proofPath], {
      env,
      encoding: 'base64',
      input: nextBytes.toString('base64'),
    });
    let secondAnswer;
    try { secondAnswer = JSON.parse(second.stdout || '{}'); } catch { secondAnswer = {}; }
    if (second.status !== 0 || secondAnswer.held !== true) {
      throw new Error('debian-write refused: ' + (secondAnswer.refusal || second.stderr || second.stdout));
    }
  } finally {
    fs.rmSync(tempDir, { recursive: true, force: true });
  }
  const afterAnswer = readDebian(door, options.debianPath, options.ticket, env);
  const afterBytes = Buffer.from(afterAnswer.content, 'utf8');
  receipt.after.readback = {
    held: afterAnswer.held === true,
    bytes: afterAnswer.bytes,
    digest: afterAnswer.digest || '',
    sha256: sha256(afterBytes),
  };
  if (receipt.after.readback.sha256 !== receipt.after.sha256) {
    throw new Error('readback sha256 differs from deployed bytes');
  }
  console.log(JSON.stringify(receipt, null, 2));
}

try { main(); } catch (error) {
  console.error('DEPLOY_FAILED ' + error.message);
  process.exit(1);
}
