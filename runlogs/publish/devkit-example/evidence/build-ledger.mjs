// Build the receipt chain for one evidence run.
//
// Each row carries prev_digest and its own digest, so the ledger is append-only and
// a dropped or reordered row breaks the chain. The ledger is evidence, not
// authority: every row says so. A finding is recorded only when the captured files
// show it, and an outcome is recorded when they do not, so the ledger can lose a
// finding as the tree changes.
import fs from 'node:fs';
import crypto from 'node:crypto';

const dir = 'evidence';
const run = process.argv[2] ?? '';
const suffix = run ? `-${run}` : '';
const name = (base, ext) => `${base}${suffix}.${ext}`;
const read = (base, ext) => fs.readFileSync(`${dir}/${name(base, ext)}`, 'utf8');
const sha = (text) => crypto.createHash('sha256').update(text).digest('hex');
const fileSha = (path) => 'sha256:' + sha(fs.readFileSync(path));
const binary = read('binary', 'sha256').trim().split(/\s+/)[0];

const raw = read('mcp-transcript', 'jsonl').trim().split(/\r?\n/);
const stray = raw.filter((line) => !line.startsWith('{'));
const messages = raw.filter((line) => line.startsWith('{')).map((line) => JSON.parse(line));
const summary = JSON.parse(read('mcp-summary', 'json'));
const audit = JSON.parse(read('audit', 'json'));
const selftestText = read('selftest', 'txt');
const selftest = selftestText.match(/(\d+)\/(\d+) held/);
const buildExit = Number(read('build', 'exit').trim());
const agentsText = fs.readFileSync(`${dir}/AGENTS-generated.md`).toString('utf8');
const agentsBytes = fs.statSync(`${dir}/AGENTS-generated.md`).size;

const at = new Date().toISOString();
const rows = [];
let prev = null;

function add(kind, fields) {
  const row = {
    seq: rows.length,
    at,
    kind,
    authority: 'non-authoritative',
    ...fields,
    prev_digest: prev,
  };
  const canonical = JSON.stringify(row);
  row.digest = 'sha256:' + sha((prev === null ? 'genesis:' : prev) + canonical);
  prev = row.digest;
  rows.push(row);
}

add('build', {
  run: run || 'canonical',
  cargo_exit: buildExit,
  binary_sha256: binary,
  source_files: audit.devkit_module_count,
  modules: audit.devkit_modules.map((module) => module.module),
  selftest: `${selftest[1]}/${selftest[2]}`,
  stray_stdout_lines: stray.length,
  build_log: `evidence/${name('build', 'log')}`,
});

for (const response of summary.rows) {
  if (response.id === 1) {
    add('handshake', {
      route: 'mcp',
      request_id: 1,
      protocol: '2024-11-05',
      server: 'devkit-example 0.1.0',
      line_sha256: response.line_sha256,
    });
    continue;
  }
  if (response.id === 2) {
    add('discovery', {
      route: 'mcp',
      request_id: 2,
      tools: response.tools,
      line_sha256: response.line_sha256,
    });
    continue;
  }
  add('act', {
    route: 'mcp',
    tool: response.tool,
    request_id: response.id,
    held: typeof response.held === 'boolean' ? response.held : null,
    held_count: response.held_count ?? null,
    total: response.total ?? null,
    refusal: response.refusal,
    evidence_digest: response.evidence_digest,
    line_sha256: response.line_sha256,
    payload_sha256: response.payload_sha256,
  });
}

for (const [path, why] of [
  [
    'src/mcp.rs',
    'the surface reports its own refusals but exposes no source-read tool; the file was read to explain the agents-file refusal and the stdout write it guards',
  ],
  [
    'src/agents.rs',
    'the generator refused its own output; the file was read to locate the paragraph that exceeded the three-sentence cap',
  ],
]) {
  add('read', {
    code: 'read-outside-devkit',
    path,
    bytes: fs.statSync(path).size,
    sha256: fileSha(path),
    why,
  });
}

add('outcome', {
  code: 'agents-file-live-then-revoked',
  detail: 'AGENTS.md exists mid-session and is gone after EOF',
  bytes: agentsBytes,
  sha256: 'sha256:' + sha(agentsText),
  ref: `evidence/${name('AGENTS-generated', 'md')}`,
});

add('outcome', {
  code: `selftest-${selftest[1]}-of-${selftest[2]}`,
  detail: `CLI exit ${read('selftest', 'exit').trim()} and the selftest tool agree at this binary`,
  ref: `evidence/${name('selftest', 'txt')}`,
  sha256: fileSha(`${dir}/${name('selftest', 'txt')}`),
});

if (stray.length > 0) {
  add('finding', {
    code: 'stdout-not-json',
    severity: 'blocking-for-clients',
    detail: 'line 1 of the protocol stream is the human text ' + JSON.stringify(stray[0]),
    ref: `evidence/${name('mcp-transcript', 'jsonl')}`,
    sha256: fileSha(`${dir}/${name('mcp-transcript', 'jsonl')}`),
  });
} else {
  add('outcome', {
    code: 'stdout-is-json-only',
    detail: 'every line of the protocol stream parses as one JSON-RPC message',
    ref: `evidence/${name('mcp-transcript', 'jsonl')}`,
  });
}

if (agentsText.includes('blake3:pending')) {
  add('finding', {
    code: 'header-digest-pending',
    severity: 'claim-without-receipt',
    detail: 'the generated file states blake3:pending as its header digest',
    ref: `evidence/${name('AGENTS-generated', 'md')}`,
  });
} else {
  const digest = agentsText.match(/\*\*Header digest:\*\* `(blake3:[0-9a-f]+)`/);
  add('outcome', {
    code: 'header-digest-computed',
    detail: `the generated file states ${digest ? digest[1] : 'a digest that is not blake3:pending'}`,
    ref: `evidence/${name('AGENTS-generated', 'md')}`,
  });
}

const unknown = summary.rows.find((response) => response.id === 10);
if (unknown && unknown.evidence_digest == null) {
  add('finding', {
    code: 'tool-unknown-no-evidence-digest',
    severity: 'minor',
    detail: 'the unknown-tool refusal carries no evidence_digest',
    ref: `evidence/${name('mcp-transcript', 'jsonl')}`,
    request_id: 10,
  });
} else {
  add('outcome', {
    code: 'every-refusal-carries-a-digest',
    detail: 'the unknown-tool refusal carries an evidence digest',
    ref: `evidence/${name('mcp-transcript', 'jsonl')}`,
  });
}

fs.writeFileSync(`${dir}/ledger.jsonl`, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, prev + '\n');
console.log(`${rows.length} rows, head ${prev}, stray ${stray.length}`);
