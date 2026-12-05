// Verification calls for the per-record SWF playback: the applied patch, the
// loader's own play receipt, and the probe row for the same loader.
import fs from 'node:fs';

const office = 'F:/Documents/systems_orchestration_manager';
const project = `${office}/projects/swf-cell-runtime`;
const loader = `${project}/input/BTD5Dfree/Bloons TD 5 Deluxe/AirLoader.swf`;

const calls = [
  {
    method: 'search',
    params: {
      pattern: 'instruction\\.offset \\+= base',
      path: 'projects/swf-cell-runtime/src/swf.rs',
      ticket: 'SWF-GAME-8',
    },
  },
  {
    method: 'search',
    params: {
      pattern: 'e8e36f4f84b4a5868aefff85faacfdc7',
      path: 'projects/swf-cell-runtime/reports/input-receipt.json',
      ticket: 'SWF-GAME-9',
    },
  },
  {
    method: 'run_script',
    params: {
      program: `${project}/target/release/swf-cell-runtime.exe`,
      args: [
        'play', loader,
        '--out', `${project}/reports/loader-play`,
        '--frames', '12',
        '--report', `${project}/reports/loader-play/report.json`,
      ],
      ticket: 'SWF-GAME-10',
    },
  },
  {
    method: 'read_file',
    params: { path: 'projects/swf-cell-runtime/reports/loader-play/report.json', ticket: 'SWF-GAME-11' },
  },
];

fs.writeFileSync(
  'evidence/swf-game-verify.jsonl',
  calls.map((call) => JSON.stringify(call)).join('\n') + '\n',
);
console.log(`${calls.length} verification call(s) written`);
