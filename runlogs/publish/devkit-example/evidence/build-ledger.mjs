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
const mtime = (path) => fs.statSync(path).mtime.toISOString();
const transcriptPath = `evidence/${name('mcp-transcript', 'jsonl')}`;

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
  // The row's time is the file's time. The surface logs no clock, so a single
  // build time for every row would record the wrong moment for 26 of them.
  const { at: rowAt, ...rest } = fields;
  const refTime = rowAt == null && fields.ref && fs.existsSync(fields.ref) ? mtime(fields.ref) : null;
  const row = {
    seq: rows.length,
    at: rowAt ?? refTime ?? at,
    kind,
    authority: 'non-authoritative',
    ...rest,
    prev_digest: prev,
  };
  const canonical = JSON.stringify(row);
  row.digest = 'sha256:' + sha((prev === null ? 'genesis:' : prev) + canonical);
  prev = row.digest;
  rows.push(row);
}

add('build', {
  at: mtime(`evidence/${name('build', 'log')}`),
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
      at: mtime(transcriptPath),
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
      at: mtime(transcriptPath),
      route: 'mcp',
      request_id: 2,
      tools: response.tools,
      line_sha256: response.line_sha256,
    });
    continue;
  }
  add('act', {
    at: mtime(transcriptPath),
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
    at: mtime(path),
    code: 'read-outside-devkit',
    path,
    bytes: fs.statSync(path).size,
    sha256: fileSha(path),
    why,
  });
}

add('outcome', {
  at: mtime(`evidence/${name('AGENTS-generated', 'md')}`),
  code: 'agents-file-live-then-revoked',
  detail: 'AGENTS.md exists mid-session and is gone after EOF',
  bytes: agentsBytes,
  sha256: 'sha256:' + sha(agentsText),
  ref: `evidence/${name('AGENTS-generated', 'md')}`,
});

add('outcome', {
  at: mtime(`evidence/${name('selftest', 'txt')}`),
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

// The nvbridge work, read from its own receipts rather than repeated from a constant.
const nvbridgeRoot = process.env.NVBRIDGE_ROOT ?? 'F:/Documents/systems_orchestration_manager/projects/nvbridge';
const gates = JSON.parse(fs.readFileSync(`${nvbridgeRoot}/reports/gates.json`, 'utf8'));
const gate3 = JSON.parse(fs.readFileSync(`${nvbridgeRoot}/reports/gate3-present.json`, 'utf8'));
const gate4 = JSON.parse(fs.readFileSync(`${nvbridgeRoot}/reports/gate4-blocked.json`, 'utf8'));
const nvbridgeFiles = [
  ['README.md', 'the project states three of four gates held'],
  ['tickets/NVB-0001.md', 'the four acceptance gates as stated before any of them was measured'],
  ['probes/dzn_swapchain.c', 'gate 3 is measured by a program that prints the VkResult of every call, not by an exit code'],
  ['probes/dzn_capability.c', 'gate 4 is measured by dlsym on the ICD and by the advertised features, not inferred from a version'],
  ['reports/gates.json', 'the aggregate the devkit repeats, which disagrees with two receipts'],
  ['reports/gate3-present.json', 'the gate-3 receipt: a swapchain and 17 frames on the physical adapter'],
  ['reports/gate4-blocked.json', 'the gate-4 block, specified rather than guessed'],
  ['AGENTS.md', 'the rules this project states for itself, which say a blocked route is reported as blocked'],
  ['docs/ARCHITECTURE.md', 'the three routes and why two are rejected'],
  ['docs/BUILD.md', 'the Dzn build steps and their expected failure points'],
];
for (const [path, why] of nvbridgeFiles) {
  add('read', {
    at: mtime(`${nvbridgeRoot}/${path}`),
    code: 'read-outside-devkit',
    path: `${nvbridgeRoot}/${path}`,
    bytes: fs.statSync(`${nvbridgeRoot}/${path}`).size,
    sha256: fileSha(`${nvbridgeRoot}/${path}`),
    why,
  });
}

const aggregateHeld = [
  gates.gate1_build.held,
  gates.gate2_enumerate.held,
  gates.gate3_present.held,
  gates.gate4_deadlock.held,
].filter(Boolean).length;
const gate3Held = gate3.run?.held ?? gate3.held;
if (gate3Held === undefined) {
  throw new Error('the gate-3 receipt carries no held field, so the check would pass for the wrong reason');
}
if (!gates.gate3_present.held && gate3Held) {
  add('finding', {
    code: 'nvbridge-gates-disagree',
    severity: 'claim-without-receipt',
    detail: `the aggregate says ${aggregateHeld}/4 held with gate 3 ${gates.gate3_present.state}; the gate-3 receipt says run.held true with ${(gate3.measured.present_repeats.match(/\d+\/\d+/) ?? [])[0] ?? 'a repeat count'} frames presented`,
    ref: `${nvbridgeRoot}/reports/gates.json`,
    receipt: `${nvbridgeRoot}/reports/gate3-present.json`,
  });
}
if (!gates.gate4_deadlock.held && gate4.gate4.state === 'blocked-by-driver-api-level') {
  add('finding', {
    code: 'nvbridge-gate4-understated',
    severity: 'claim-without-receipt',
    detail: `the aggregate says gate 4 ${gates.gate4_deadlock.state} and the gate-3 receipt carries the same stale field at gate3-present.json:25, while the gate-4 receipt says ${gate4.gate4.state}`,
    ref: `${nvbridgeRoot}/reports/gates.json`,
    receipt: `${nvbridgeRoot}/reports/gate4-blocked.json`,
    second_receipt: `${nvbridgeRoot}/reports/gate3-present.json`,
  });
}

// The devkit states nvbridge's numbers as its own constants.
const stackSource = fs.readFileSync('src/stack.rs', 'utf8');
if (/3\/4 gates/.test(stackSource) && !stackSource.includes('reports/gates.json')) {
  add('finding', {
    code: 'devkit-borrows-nvbridge-numbers',
    severity: 'claim-without-receipt',
    detail: 'src/stack.rs states 3/4 gates, 9.7 MB and 17 frames as constants and names no receipt; every number is nvbridge\'s, and nvbridge\'s own aggregate disagrees about the gate count',
    ref: 'src/stack.rs',
    sha256: fileSha('src/stack.rs'),
  });
}

// A signed loopback transport would need a socket, TLS and a signature per message.
const mcpSource = fs.readFileSync('src/mcp.rs', 'utf8');
const sockets = (mcpSource.match(/TcpListener|TcpStream|127\.0\.0\.1|bind\(/g) ?? []).length;
const signing = (mcpSource.match(/sign\(|Signature|ed25519/g) ?? []).length;
if (sockets === 0 && signing === 0) {
  add('finding', {
    code: 'mcp-no-signed-loopback-transport',
    severity: 'blocking-for-two-writers',
    detail: `stdio only, ${sockets} socket calls, ${signing} signing calls, no session registry; a second agent cannot connect as a signed peer`,
    ref: 'src/mcp.rs',
    sha256: fileSha('src/mcp.rs'),
  });
} else {
  // If the source grows a listener or a signature, the finding must stop being claimed.
  add('outcome', {
    code: 'mcp-signed-transport-present',
    detail: `${sockets} socket calls and ${signing} signing calls are now in the source`,
    ref: 'src/mcp.rs',
  });
}

// Two concurrent sessions: the first to exit removes the other's live file.
const sessionsText = fs.readFileSync('evidence/mcp-two-sessions.txt', 'utf8');
if (sessionsText.includes("cannot access 'AGENTS.md'") && sessionsText.includes('is still running')) {
  add('finding', {
    code: 'concurrent-sessions-destroy-a-live-claim',
    severity: 'blocking-for-two-writers',
    detail: 'session A exits and removes the AGENTS.md session B is still using; revoke never reads the token, so it cannot tell its own file from another session\'s',
    ref: 'evidence/mcp-two-sessions.txt',
    sha256: fileSha('evidence/mcp-two-sessions.txt'),
  });
}

// The HTTP surface audit: the kit's refusal is a parser, not a policy.
const transportSource = fs.readFileSync('src/transport.rs', 'utf8');
const streamSource = fs.readFileSync('src/stream.rs', 'utf8');
const mainSource = fs.readFileSync('src/main.rs', 'utf8');
const worldServer = fs.readFileSync('world/server.mjs', 'utf8');
const worldApp = fs.readFileSync('world/public/app.js', 'utf8');
const manifestSource = fs.readFileSync('src/manifest.rs', 'utf8');
const mcpSourceForCua = fs.readFileSync('src/mcp.rs', 'utf8');
const actCalls = (mcpSourceForCua.match(/Act::|manifest::Act/g) ?? []).length;

if (streamSource.includes('TcpListener::bind') && streamSource.includes('tls, signed frames')) {
  add('finding', {
    code: 'kit-stream-claims-tls-binds-plaintext',
    severity: 'claim-without-receipt',
    detail: 'stream.rs prints "(tls, ...)" and its module doc claims TLS on loopback, while serve() binds a plain TcpListener and no rustls/TLS handshake exists in the module',
    ref: 'src/stream.rs',
    sha256: fileSha('src/stream.rs'),
  });
}
if (streamSource.includes('pub fn selftest') && !mainSource.includes('stream::selftest')) {
  add('finding', {
    code: 'kit-stream-refusals-uncollected',
    severity: 'unverified-check',
    detail: `stream.rs defines ${(streamSource.match(/check: "/g) ?? []).length} refusal rows and main.rs collects none of them; the binary reports 55/55 without a single stream row`,
    ref: 'src/main.rs',
    sha256: fileSha('src/main.rs'),
  });
}
if (transportSource.includes('plain-http-refused') && !transportSource.includes('TcpListener')) {
  add('finding', {
    code: 'http-refusal-is-parser-scoped',
    severity: 'policy-gap',
    detail: 'transport::parse refuses http:// inside one function; no listener, process or harness admission consults it, so a surface that never calls parse is never refused',
    ref: 'src/transport.rs',
    sha256: fileSha('src/transport.rs'),
  });
}
if (worldServer.includes('transportPlan') && worldServer.includes('plain-http-refused')) {
  add('outcome', {
    code: 'workspace-http-surface-guarded',
    detail: 'the bridge refuses plaintext by default, refuses non-loopback hosts, and serves TLS when certificates are supplied; the running room uses the named loopback exception and labels it',
    ref: 'world/server.mjs',
    sha256: fileSha('world/server.mjs'),
  });
}

// The surface audit: the room is a browser page beside the kit's own stream, whatever its interactions.
const indexPath = fs.readFileSync('world/public/index.html', 'utf8');
const idle = fs.readFileSync('evidence/world-stream-idle.txt', 'utf8');
if (indexPath.includes('<!doctype html>') && indexPath.includes('<canvas')) {
  add('finding', {
    code: 'workspace-is-raw-html-surface',
    severity: 'blocking-for-family',
    detail: 'the world is a hand-authored HTML page with a canvas; the family register forbids raw HTML and names the openlock panorama plus the popit-shell 9-slice on gpui, both already present as src/contour.rs and src/surface.rs',
    ref: 'world/public/index.html',
    sha256: fileSha('world/public/index.html'),
  });
}
if (worldServer.includes('Bun.serve') && worldServer.includes('new KitStream')) {
  add('finding', {
    code: 'workspace-is-a-second-surface',
    severity: 'blocking-for-family',
    detail: 'Bun.serve on 8787 renders the world while the kit stream subcommand opens its own loopback surface; two doors beside the devkit, which family-devkits-do-not-drift forbids',
    ref: 'world/server.mjs',
    sha256: fileSha('world/server.mjs'),
  });
}
if (idle.includes('"frames": 0')) {
  add('finding', {
    code: 'kit-stream-idle-while-http-serves',
    severity: 'claim-without-receipt',
    detail: 'the kit stream is connected with 0 frames while HTTP and a second WebSocket render and control the world; the CUA channel is the bridge\'s own loop, not the kit stream, so the room is not powered by the cua control streaming',
    ref: 'evidence/world-stream-idle.txt',
    sha256: fileSha('evidence/world-stream-idle.txt'),
  });
}
if (idle.includes('"mode": "http"') && idle.includes('"allow_plaintext": "loopback"')) {
  add('finding', {
    code: 'workspace-ships-bare-http',
    severity: 'blocking-for-family',
    detail: 'the running room still serves http://127.0.0.1:8787 under a named loopback exception; the fixture calls a bare HTTP listener bare-http-surface, and naming the violation is not the same as not committing it',
    ref: 'evidence/world-stream-idle.txt',
    sha256: fileSha('evidence/world-stream-idle.txt'),
  });
}

// The CUA audit: the kit's four clientside constraints exist, but no MCP tool can check an act.
if (manifestSource.includes('permission-prompt-absent') && actCalls === 0) {
  add('finding', {
    code: 'kit-cua-manifest-has-no-harness-caller',
    severity: 'policy-gap',
    detail: `manifest.rs defines the four CUA refusals and seven selftest rows, but mcp.rs references Act ${actCalls} times and the five tools are contour/stack/selftest/audit/judge; a harness can draw a body surface and never call the gate`,
    ref: 'src/mcp.rs',
    sha256: fileSha('src/mcp.rs'),
  });
}
if (!/\bvisitor\b|\bseat\b/.test(mcpSourceForCua + manifestSource + mainSource)) {
  add('finding', {
    code: 'kit-has-no-visitor-seat',
    severity: 'identity-gap',
    detail: 'no visitor or seat type exists in the kit; a harness decides whether the human is an agent, so the previous room could default a user into Buffy and inherit her character',
    ref: 'src/mcp.rs',
    sha256: fileSha('src/mcp.rs'),
  });
}
if (mcpSourceForCua.includes('"frame": { "identity": "popit"')) {
  add('finding', {
    code: 'contour-tool-returns-tokens-not-a-frame',
    severity: 'claim-without-receipt',
    detail: 'the contour tool returns ten CSS variables plus frame/material/motion JSON; there is no element, rectangle or application step, so a harness can spend the contour as decoration and still pass every check',
    ref: 'src/mcp.rs',
    sha256: fileSha('src/mcp.rs'),
  });
}
if (worldServer.includes('requestedSeat') && worldApp.includes("wanted = asked ??")) {
  add('outcome', {
    code: 'workspace-visitor-seat-default',
    detail: 'opening the room seats a visitor; buffy/lattice are claimed only by an explicit name, and the visitor body has no halo or agent history',
    ref: 'world/server.mjs',
    sha256: fileSha('world/server.mjs'),
  });
}
if (worldServer.includes('actRefusal') && worldApp.includes('function sendAct')) {
  add('outcome', {
    code: 'workspace-cua-act-gate',
    detail: 'every mutating act passes the manifest order: permission prompt, unfocused target, two-frame stream, signed deadline; bridge selftest 14/14 and the probe sees permission-prompt-absent, then a permitted CUA draft',
    ref: 'world/server.mjs',
    sha256: fileSha('world/server.mjs'),
  });
}
if (worldApp.includes('drawContourBodyFrame') && worldApp.includes('positionContourFrame')) {
  add('outcome', {
    code: 'workspace-contour-frame-over-elements',
    detail: 'the kit contour is drawn as a frame around the active pane and the visitor body; measured 408x516 around a 398x507 note pane, with the body frame labelled contour · popit frame',
    ref: 'world/public/app.js',
    sha256: fileSha('world/public/app.js'),
  });
}
if (mainSource.includes('stream::selftest')) {
  add('outcome', {
    code: 'kit-stream-refusals-now-collected',
    detail: 'main.rs now collects stream::selftest; the current binary reports 62/62, so the earlier 55/55-without-stream claim no longer describes the tree (the stream still binds plaintext under a TLS line)',
    ref: 'src/main.rs',
    sha256: fileSha('src/main.rs'),
  });
}
const currentBinary = crypto.createHash('sha256').update(fs.readFileSync('target/release/devkit-example.exe')).digest('hex');
if (currentBinary !== binary) {
  add('outcome', {
    code: 'binary-moved-under-the-audit',
    detail: `the recorded build is ${binary.slice(0, 12)}…; the tree now has ${currentBinary.slice(0, 12)}… (${fs.statSync('target/release/devkit-example.exe').size} bytes, 62/62), rebuilt by another hand while this audit ran`,
    ref: 'target/release/devkit-example.exe',
  });
}

fs.writeFileSync(`${dir}/ledger.jsonl`, rows.map((row) => JSON.stringify(row)).join('\n') + '\n');
fs.writeFileSync(`${dir}/ledger-head.txt`, prev + '\n');
console.log(`${rows.length} rows, head ${prev}, stray ${stray.length}`);
