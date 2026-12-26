const fs = require('fs');
const H = require('./door.js');
const lane = H.lane;
const mirrorRel = 'lives/hesper/tree/probes/T-HESPER-0050';
const mirrorStage = 'probes/T-HESPER-0050';
fs.mkdirSync(lane + '/carry', { recursive: true });
const staged = [];
const manifest = [];

const carriedReads = [
  ['read-contract', 'contract-read.json'],
  ['read-language', 'agent-language-read.json'],
  ['read-agents', 'own-agents-read.json'],
  ['read-list', 'list-residents-src.json'],
  ['read-perception', 'read-perception.json'],
  ['read-ticket-open', 'read-ticket-open.json']
];
for (const [base, srcName] of carriedReads) {
  fs.copyFileSync(lane + '/' + srcName, lane + '/carry/' + base + '.json');
  const dest = mirrorRel + '/' + base + '.json';
  const w = H.doorWrite(lane + '/carry/' + base + '.json', dest, 'mirror-' + base + '.json', 'systems_orchestration_manager', undefined, undefined, base);
  if (!w.held) { console.log('FAIL carry', base, w.refusal || '', (w.detail || '').slice(0, 200)); process.exit(1); }
  staged.push(mirrorStage + '/' + base + '.json');
  manifest.push({ path: dest, digest: w.digest, bytes: w.bytes });
  for (const suffix of ['.claim.txt', '.proof.json']) {
    const src = lane + '/' + base + suffix;
    const dstRel = mirrorRel + '/' + base + suffix;
    const pw = H.doorWrite(src, dstRel, 'mirror-' + base + suffix, 'systems_orchestration_manager');
    if (!pw.held) { console.log('FAIL pair', base + suffix, pw.refusal || '', (pw.detail || '').slice(0, 200)); process.exit(1); }
    staged.push(mirrorStage + '/' + base + suffix);
    manifest.push({ path: dstRel, digest: pw.digest, bytes: pw.bytes });
  }
  console.log('carried', base, 'digest', w.digest);
}

const evidence = [
  'ticket-final-body.md', 'ticket-gate-final.json', 'ticket-final-receipt.json', 'ticket-final-digest.txt', 'ticket-open-receipt.json',
  'scope-list.json', 'read-residents-package.json', 'reads/perception.mjs', 'oracle/driver.mjs', 'oracle-wrap.py',
  'cases.txt', 'deliberate-diff-cases.txt', 'expected-cases.txt', 'gen-cases.js', 'oracle-cases.out', 'oracle-cases.json',
  'port/main.blood', 'port/package.blood', 'port-cases.out', 'port-cases.json', 'port-deliberate.out', 'port-deliberate.json',
  'compare-cases.json', 'compare-deliberate-vs-oracle.json', 'deliberate-deliberate-vs-oracle.json',
  'build-load-tree.json', 'build-compile-tree.json', 'build-load-tree.err', 'build-compile-tree.err',
  'write-tree-main-blood.json', 'write-tree-package-blood.json', 'sparse-add.json',
  'breach-t0049-socket.jsonl', 'breach-record.json', 'breach-record-copy.json', 'record.txt',
  'free-space-before.json', 'free-space-after.json', 'wsl-carrier.json', 'debian-read-os-release.json',
  'debian-run-true.json', 'debian-run-java.json', 'read-debian-host.json',
  'checkin-marlowe.json', 'checkin-oriel.json', 'checkin2-marlowe.json', 'checkin2-oriel.json',
  'authority-record.json', 't0008-gate.json', 't0008-gate.err', 't0008-section.md',
  'step1-breach-reads.js', 'step3-oracle.js', 'step4-build.js', 'step6-run-compare.js', 'step7-debian-authority.js', 'step8-final-ticket.js', 'step9-tracker.js', 'step10-mirror.js', 'door.js', 'open-ticket.js', 'open-body.md', 'git-sparse.py', 'wsl-carrier.py', 'free-space.py'
];
for (const name of evidence) {
  const src = lane + '/' + name;
  if (!fs.existsSync(src)) { console.log('skip missing', name); continue; }
  const flat = name.replace(/\//g, '-');
  const outName = 'mirror-' + flat;
  const dest = mirrorRel + '/' + flat;
  const w = H.doorWrite(src, dest, outName, 'systems_orchestration_manager');
  if (!w.held) { console.log('FAIL evidence', name, w.refusal || '', (w.detail || '').slice(0, 200)); process.exit(1); }
  staged.push(mirrorStage + '/' + flat);
  manifest.push({ path: dest, digest: w.digest, bytes: w.bytes });
}

let w = H.doorWrite(lane + '/ticket-final-body.md', 'lives/hesper/tree/tickets/T-HESPER-0050.md', 'mirror-tree-ticket', 'systems_orchestration_manager');
if (!w.held) { console.log('FAIL tree ticket', w.refusal || '', (w.detail || '').slice(0, 200)); process.exit(1); }
staged.push('tickets/T-HESPER-0050.md');
manifest.push({ path: 'lives/hesper/tree/tickets/T-HESPER-0050.md', digest: w.digest, bytes: w.bytes });

const mirrorBytes = manifest.reduce((a, b) => a + (b.bytes || 0), 0);
const largest = manifest.slice().sort((a, b) => (b.bytes || 0) - (a.bytes || 0))[0];
fs.writeFileSync(lane + '/mirror-list.json', JSON.stringify({ ticket: 'T-HESPER-0050', mirror: mirrorRel, files: manifest, count: manifest.length, total_bytes: mirrorBytes, largest: largest, note: 'no big lexicon copy and no binary copy; only small source, case and receipt files' }, null, 2));
w = H.doorWrite(lane + '/mirror-list.json', mirrorRel + '/mirror-list.json', 'mirror-mirror-list.json', 'systems_orchestration_manager');
if (!w.held) { console.log('FAIL mirror list', w.refusal || '', (w.detail || '').slice(0, 200)); process.exit(1); }
staged.push(mirrorStage + '/mirror-list.json');

const codeStage = ['blood/perception/main.blood', 'blood/perception/package.blood', 'tickets/T-HESPER-0050.md', 'tickets/T-HESPER-0008.md', ...staged];
fs.writeFileSync(lane + '/code-stage-list.json', JSON.stringify(codeStage, null, 2));
console.log('mirror count', manifest.length, 'total bytes', mirrorBytes, 'largest', largest && largest.path, largest && largest.bytes, 'stage count', codeStage.length);
