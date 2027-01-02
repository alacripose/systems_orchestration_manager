#!/usr/bin/env node
// Read-only check for the four brief copies named in brief-copies.manifest.json.
// It reads the manifest and the live/committed bytes, reports every mismatch, and writes nothing.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const DEFAULT_ROOT = path.resolve(SCRIPT_DIR, '../../..');
const DEFAULT_MANIFEST = 'projects/cua_clientside_control/tools/brief-copies.manifest.json';
const SHA256_RE = /^[0-9a-f]{64}$/;
const POSIX_ABSOLUTE_RE = /^\/(?!\/)/;
const WINDOWS_ABSOLUTE_RE = /^[A-Za-z]:[\\/]/;

function usage() {
  return 'usage: brief-copies-check.mjs [--scope local|debian] [--root <repo-root>] [--manifest <path>] [--commit <git-ref-or-sha>]';
}

function parseArgs(argv) {
  const options = { scope: 'local', root: DEFAULT_ROOT, manifest: '', commit: '' };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') {
      console.log(usage());
      process.exit(0);
    }
    if (arg === '--scope') { options.scope = argv[++i] || ''; continue; }
    if (arg === '--root') { options.root = argv[++i] || ''; continue; }
    if (arg === '--manifest') { options.manifest = argv[++i] || ''; continue; }
    if (arg === '--commit') { options.commit = argv[++i] || ''; continue; }
    throw new Error('unknown argument: ' + arg);
  }
  if (options.scope !== 'local' && options.scope !== 'debian') {
    throw new Error('scope must be local or debian');
  }
  if (!options.root) throw new Error('root is empty');
  if (options.scope === 'debian' && !options.commit) {
    throw new Error('scope debian requires --commit <pushed git ref or sha>');
  }
  return options;
}

function sha256(bytes) {
  return crypto.createHash('sha256').update(bytes).digest('hex');
}

function isWindowsAbsolute(value) {
  return WINDOWS_ABSOLUTE_RE.test(value);
}

function debianLivePath(value) {
  if (!isWindowsAbsolute(value)) return value;
  const drive = value[0].toLowerCase();
  return '/mnt/' + drive + value.slice(2).replace(/\\/g, '/');
}

function localLivePath(value) {
  if (!isWindowsAbsolute(value)) return value;
  return process.platform === 'win32' ? value.replace(/\\/g, '/') : debianLivePath(value);
}

function gitShow(root, commit, repoPath) {
  return execFileSync('git', ['-C', root, 'show', commit + ':' + repoPath], {
    encoding: null,
    maxBuffer: 64 * 1024 * 1024,
    stdio: ['ignore', 'pipe', 'pipe'],
  });
}

function readManifestFromCommit(root, commit) {
  return gitShow(root, commit, DEFAULT_MANIFEST).toString('utf8');
}

function readManifest(options) {
  if (options.scope === 'debian') {
    if (options.manifest) return fs.readFileSync(path.resolve(options.root, options.manifest), 'utf8');
    return readManifestFromCommit(options.root, options.commit);
  }
  const manifestPath = options.manifest
    ? path.resolve(options.root, options.manifest)
    : path.resolve(options.root, DEFAULT_MANIFEST);
  return fs.readFileSync(manifestPath, 'utf8');
}

function validateManifest(text) {
  const errors = [];
  let manifest;
  try {
    manifest = JSON.parse(text);
  } catch (error) {
    errors.push('MANIFEST invalid-json: ' + error.message);
    return { rows: [], errors };
  }
  if (!manifest || !Array.isArray(manifest.copies)) {
    errors.push('MANIFEST missing copies array');
    return { rows: [], errors };
  }
  const rows = [];
  manifest.copies.forEach((row, index) => {
    const where = 'row ' + (index + 1);
    if (!row || typeof row !== 'object') {
      errors.push('MANIFEST ' + where + ': not an object');
      return;
    }
    const pathValue = typeof row.path === 'string' ? row.path : '';
    const role = typeof row.role === 'string' ? row.role : '';
    const expected = typeof row.sha256 === 'string' ? row.sha256 : '';
    let ok = true;
    if (!pathValue) { errors.push('MANIFEST ' + where + ': missing path'); ok = false; }
    if (!role) { errors.push('MANIFEST ' + where + ': missing role'); ok = false; }
    if (!SHA256_RE.test(expected)) { errors.push('MANIFEST ' + where + ': sha256 is not 64 lowercase hex'); ok = false; }
    if (ok) rows.push({ path: pathValue, role, sha256: expected });
  });
  return { rows, errors };
}

function checkLocal(row, root, results) {
  if (POSIX_ABSOLUTE_RE.test(row.path)) {
    results.push('SKIP ' + row.role + ' ' + row.path + ' (Debian-side path; checked by the Debian caller)');
    results.skipped++;
    return;
  }
  const fullPath = isWindowsAbsolute(row.path) ? localLivePath(row.path) : path.resolve(root, row.path);
  if (!fs.existsSync(fullPath)) {
    results.push('MISSING ' + row.role + ' ' + row.path + ' expected=' + row.sha256);
    results.missing++;
    return;
  }
  const actual = sha256(fs.readFileSync(fullPath));
  if (actual !== row.sha256) {
    results.push('MISMATCH ' + row.role + ' ' + row.path + ' expected=' + row.sha256 + ' actual=' + actual);
    results.mismatch++;
  } else {
    results.push('OK ' + row.role + ' ' + row.path + ' sha256=' + actual);
    results.ok++;
  }
}

function checkDebian(row, root, commit, results) {
  let actualBytes;
  let source;
  if (POSIX_ABSOLUTE_RE.test(row.path) || isWindowsAbsolute(row.path)) {
    const livePath = isWindowsAbsolute(row.path) ? debianLivePath(row.path) : row.path;
    source = 'live ' + livePath;
    if (!fs.existsSync(livePath)) {
      results.push('MISSING ' + row.role + ' ' + row.path + ' in ' + source + ' expected=' + row.sha256);
      results.missing++;
      return;
    }
    actualBytes = fs.readFileSync(livePath);
  } else {
    source = 'pushed-commit ' + commit;
    try {
      actualBytes = gitShow(root, commit, row.path);
    } catch (error) {
      results.push('MISSING ' + row.role + ' ' + row.path + ' in ' + source + ' expected=' + row.sha256);
      results.missing++;
      return;
    }
  }
  const actual = sha256(actualBytes);
  if (actual !== row.sha256) {
    results.push('MISMATCH ' + row.role + ' ' + row.path + ' (' + source + ') expected=' + row.sha256 + ' actual=' + actual);
    results.mismatch++;
  } else {
    results.push('OK ' + row.role + ' ' + row.path + ' (' + source + ') sha256=' + actual);
    results.ok++;
  }
}

function main() {
  let options;
  try {
    options = parseArgs(process.argv.slice(2));
  } catch (error) {
    console.error('ERROR ' + error.message);
    console.error(usage());
    process.exit(2);
  }
  let manifestText;
  try {
    manifestText = readManifest(options);
  } catch (error) {
    console.log('MANIFEST unreadable: ' + error.message);
    process.exit(1);
  }
  const { rows, errors } = validateManifest(manifestText);
  const results = { lines: [], ok: 0, mismatch: 0, missing: 0, skipped: 0 };
  results.push = (line) => results.lines.push(line);
  for (const error of errors) results.push(error);
  for (const row of rows) {
    if (options.scope === 'debian') checkDebian(row, options.root, options.commit, results);
    else checkLocal(row, options.root, results);
  }
  for (const line of results.lines) console.log(line);
  const checked = results.ok + results.mismatch + results.missing;
  console.log('SUMMARY scope=' + options.scope
    + ' checked=' + checked
    + ' ok=' + results.ok
    + ' mismatch=' + results.mismatch
    + ' missing=' + results.missing
    + ' skipped=' + results.skipped
    + ' manifest_errors=' + errors.length);
  const failed = errors.length > 0 || results.mismatch > 0 || results.missing > 0;
  process.exit(failed ? 1 : 0);
}

main();
