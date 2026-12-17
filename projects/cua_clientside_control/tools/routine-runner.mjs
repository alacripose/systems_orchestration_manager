#!/usr/bin/env node
// Buffy, T-BUFFY-0013. Live routine runner for the 13:00 and 14:00 America/Denver routines.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../..');
const routine = process.argv[2] || '';
const channelsPath = path.join(here, '..', 'docs', 'CHANNELS.json');
const channels = JSON.parse(fs.readFileSync(channelsPath, 'utf8'));
const routines = channels.routines || {};
if (!routine || !Array.isArray(routines[routine])) {
  console.error(JSON.stringify({ held: false, refusal: 'routine-unknown', routine, known: Object.keys(routines).filter((k) => Array.isArray(routines[k])) }, null, 2));
  process.exit(2);
}
const now = new Date();
const parts = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/Denver', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false,
}).formatToParts(now).reduce((acc, p) => { acc[p.type] = p.value; return acc; }, {});
const localDate = `${parts.year}-${parts.month}-${parts.day}`;
const localTime = `${parts.hour}:${parts.minute}:${parts.second}`;
const receipt = {
  schema: 'family.routine-receipt/1',
  held: true,
  routine,
  at: now.toISOString(),
  local_date: localDate,
  local_time: localTime,
  timezone: 'America/Denver',
  host: os.hostname(),
  node: process.version,
  steps: routines[routine],
  rules: routines.rules || '',
  note: 'Fired by the Windows Task Scheduler task in the family scheduler root. This receipt records the fire; each step still runs under its own ticket and door receipts.',
};
const outDir = path.join(root, 'logs', 'runs');
fs.mkdirSync(outDir, { recursive: true });
const outPath = path.join(outDir, `${localDate}-routine-${routine}.json`);
fs.writeFileSync(outPath, JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify({ ...receipt, receipt_path: outPath }, null, 2));
