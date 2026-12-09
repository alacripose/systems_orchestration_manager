// FWCA-001-A: one row per declared root, from the root itself. Read-only. For each root it records whether it
// exists, git HEAD, branch, changed-path count, the AGENTS.md digest, and which manifest is at the root. It
// writes a TSV and the derived coverage.json; no status is set to inspected without a row here.
import fs from 'node:fs';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import path from 'node:path';

const office = process.cwd();
const scope = JSON.parse(fs.readFileSync('orchestration-devkit/scope/projects.json', 'utf8'));
const auditFile = 'reports/fwca-001-a/family-project-audit-check.txt';
const audit = JSON.parse(fs.readFileSync(auditFile, 'utf8'));
const auditRows = new Map(((audit.auditor && audit.auditor.projects) || audit.projects || []).map((row) => [row.project, row]));
const debianRows = new Map(((audit.auditor && audit.auditor.debian) || audit.debian || []).map((row) => [row.project, row]));

const manifests = ['Cargo.toml', 'package.json', 'pyproject.toml', 'go.mod', 'CMakeLists.txt', 'build.gradle'];
const sha = (file) => 'sha256:' + crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');

function git(root, args) {
  try {
    return execFileSync('git', ['-C', root, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return '';
  }
}

const rows = [];
for (const [project, entry] of Object.entries(scope.projects)) {
  const root = entry.root;
  const exists = fs.existsSync(root);
  const agents = path.join(root, 'AGENTS.md');
  const agentsDigest = exists && fs.existsSync(agents) ? sha(agents) : '';
  const head = exists ? git(root, ['rev-parse', 'HEAD']) : '';
  const branch = exists ? git(root, ['branch', '--show-current']) : '';
  const dirty = exists ? git(root, ['status', '--short']).split('\n').filter(Boolean).length : 0;
  const manifest = exists ? manifests.find((name) => fs.existsSync(path.join(root, name))) || '' : '';
  const audited = auditRows.get(project);
  rows.push({
    project,
    root,
    exists: exists ? 'yes' : 'no',
    head,
    branch,
    dirty: exists ? String(dirty) : '',
    agents_digest: agentsDigest,
    manifest,
    agents_audit: audited ? audited.state : 'not-in-roster',
    status: exists ? 'root-inspected; source-not-inspected' : 'absent',
  });
}

for (const [project, entry] of Object.entries(scope.debian_projects)) {
  const audited = debianRows.get(project);
  rows.push({
    project,
    root: entry.root,
    exists: 'remote',
    head: '',
    branch: '',
    dirty: '',
    agents_digest: '',
    manifest: '',
    agents_audit: audited ? audited.state : 'not-in-roster',
    status: 'remote-declared; not-inspected',
  });
}

const header = ['project', 'root', 'exists', 'head', 'branch', 'dirty', 'agents_digest', 'manifest', 'agents_audit', 'status'];
const tsv = [header.join('\t'), ...rows.map((row) => header.map((key) => row[key]).join('\t'))].join('\n') + '\n';
fs.writeFileSync('reports/fwca-001-a/root-inventory.tsv', tsv);

const inspected = rows.filter((row) => row.exists === 'yes' && row.head);
const coverage = {
  schema: 'fwca.coverage/2',
  generated: new Date().toISOString(),
  roster: 'orchestration-devkit/scope/projects.json',
  inventory: 'reports/fwca-001-a/root-inventory.tsv',
  status_rule:
    'repository-inspected means this pass read the root: existence, git HEAD, branch, changed paths, AGENTS digest, manifest. source-not-inspected means no branch, tag, manifest or contract read beyond that row. No blank entry means complete.',
  summary: {
    roots: rows.length,
    present_with_head: inspected.length,
    absent: rows.filter((row) => row.exists === 'no').length,
    remote: rows.filter((row) => row.exists === 'remote').length,
  },
  projects: rows,
};
fs.writeFileSync('reports/fwca-001-a/coverage.json', JSON.stringify(coverage, null, 2) + '\n');
console.log(JSON.stringify(coverage.summary));
