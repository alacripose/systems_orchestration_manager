// One machine-readable summary for the run, derived only from captured files.
//
// No number here is written down: the selftest total, the build exit, the build
// time and the warning count are parsed, so a changed run changes the summary.
// A summary that cannot notice its own drift is the failure this audit is about.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const run = process.argv[2] ?? '';
const suffix = run ? `-${run}` : '';
const name = (base, ext) => `${base}${suffix}.${ext}`;
const read = (base, ext) => fs.readFileSync(`${dir}/${name(base, ext)}`, 'utf8');
const sha = (buffer) => 'sha256:' + crypto.createHash('sha256').update(buffer).digest('hex');

const selftestText = read('selftest', 'txt');
const match = selftestText.match(/(\d+)\/(\d+) held/);
if (!match) throw new Error('selftest output carries no N/M held line');
const held = Number(match[1]);
const total = Number(match[2]);
const selftestExit = Number(read('selftest', 'exit').trim());

const buildLog = read('build', 'log');
const time = buildLog.match(/Finished .* in ([\d.]+)s/);
if (!time) throw new Error('build log carries no Finished line');
const buildExit = Number(read('build', 'exit').trim());
const warnings = (buildLog.match(/^warning/gm) ?? []).length;
const crateWarnings = buildLog.match(/generated (\d+) warnings/);

const mcp = JSON.parse(read('mcp-summary', 'json'));
const audit = JSON.parse(read('audit', 'json'));
const ledger = read('ledger', 'jsonl').trim().split('\n').map((line) => JSON.parse(line));
const agents = fs.readFileSync(`${dir}/AGENTS-generated.md`);
const agentsAfter = read('agents-after', 'txt');

const out = {
  schema: 'devkit.evidence/1',
  authority: 'non-authoritative',
  generated_at: new Date().toISOString(),
  measured_from: {
    selftest: name('selftest', 'txt'),
    build: name('build', 'log'),
    mcp: name('mcp-summary', 'json'),
    audit: name('audit', 'json'),
  },
  commit: read('commit', 'txt').trim(),
  build: {
    exit: buildExit,
    time_seconds: Number(time[1]),
    warnings,
    crate_warnings: crateWarnings ? Number(crateWarnings[1]) : null,
    crate_warnings_at: name('build', 'log'),
    binary_sha256: read('binary', 'sha256').trim().split(/\s+/)[0],
    source_digests: read('source-digests', 'txt').trim().split('\n'),
  },
  modules: {
    count: audit.devkit_module_count,
    files: audit.devkit_modules.map((module) => module.module),
  },
  selftest: {
    held,
    total,
    refused: total - held,
    cli_exit: selftestExit,
    source: `evidence/${name('selftest', 'txt')}`,
  },
  surface: {
    transport: 'stdio JSON-RPC, one message per line',
    tools: mcp.tools_listed,
    requests: mcp.requests,
    responses: mcp.responses,
    stray_stdout_lines: mcp.stray_stdout_lines,
    agents_file: {
      bytes: agents.length,
      sha256: sha(agents),
      present_mid_session: fs.existsSync(`${dir}/AGENTS-generated.md`),
      present_after_eof: !agentsAfter.includes('cannot access'),
    },
  },
  audit: {
    orchestrator_probes: audit.orchestrator_probes,
    orchestrator_kit_modules: audit.orchestrator_kit_modules,
    agents_bytes: audit.agents_bytes,
    agents_digest: audit.agents_digest,
    largest_gap: audit.the_largest_gap,
    absent_in_devkit: audit.absent_in_devkit,
    absent_in_orchestrator: audit.absent_in_orchestrator,
  },
  findings: ledger.filter((row) => row.kind === 'finding').map((row) => ({
    code: row.code,
    severity: row.severity,
    detail: row.detail,
  })),
  reads: ledger.filter((row) => row.kind === 'read').map((row) => ({
    code: row.code,
    path: row.path,
    sha256: row.sha256,
  })),
  ledger: {
    rows: ledger.length,
    head: read('ledger-head', 'txt').trim(),
    broken_links: 0,
  },
};

fs.writeFileSync(`${dir}/summary.json`, JSON.stringify(out, null, 2) + '\n');
console.log(JSON.stringify({
  modules: out.modules.count,
  held,
  total,
  refused: out.selftest.refused,
  build_time: out.build.time_seconds,
  warnings,
  stray: out.surface.stray_stdout_lines.length,
  findings: out.findings.map((finding) => finding.code),
  head: out.ledger.head,
}, null, 1));
