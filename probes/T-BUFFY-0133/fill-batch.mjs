import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = resolve('F:/Documents/systems_orchestration_manager/lives/celandine/prose-register-0132');
const sweepBefore = readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/batch1-before-sweep.json'), 'utf8').trim();
const axisBefore = readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/batch1-before-axis.json'), 'utf8').trim();
const after = readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/batch1-after.json'), 'utf8').trim();
const gateAfter = JSON.parse(readFileSync(resolve(root, 'probes/T-BUFFY-0133/evidence/gate-after-batch1.json'), 'utf8'));
const section = [
  'Before output for `docs/2026-12-01-sweep-and-read-aloud-contradiction.md` (24 findings, refused):',
  '',
  '```json',
  sweepBefore,
  '```',
  '',
  'Before output for `docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md` (31 findings, refused):',
  '',
  '```json',
  axisBefore,
  '```',
  '',
  'After output for the two files together (0 findings, pass):',
  '',
  '```json',
  after,
  '```',
  '',
  'Full project gate after batch one: `state: ' + gateAfter.state + '`, `code: ' + gateAfter.code + '`, `prose_files: ' + gateAfter.prose_files + '`, `prose_strings: ' + gateAfter.prose_strings + '`, `record_files: ' + gateAfter.record_files + '`, `files: ' + gateAfter.files + '`, `findings: ' + gateAfter.findings + '`, `capped: ' + gateAfter.capped + '`, `partial: ' + gateAfter.partial + '`, `skipped_large: ' + gateAfter.skipped_large + '`. The drop is 2340 - 55 = 2285, the exact findings of the two chosen files. Saved as `probes/T-BUFFY-0133/evidence/gate-after-batch1.json`.',
].join('\n');
const ticketPath = resolve(root, 'tickets/T-BUFFY-0133.md');
const ticket = readFileSync(ticketPath, 'utf8');
writeFileSync(ticketPath, ticket.replace('<!-- BATCH_ONE -->', section));
