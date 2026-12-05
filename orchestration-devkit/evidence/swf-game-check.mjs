// What the per-record patch changed: a `git diff --stat`, the swf.rs diff
// itself, and a search for the rebase line in every file under src/.
import fs from 'node:fs';

const project = 'F:/Documents/systems_orchestration_manager/projects/swf-cell-runtime';

const calls = [
  {
    method: 'run_script',
    params: {
      program: 'git',
      args: ['-C', project, 'diff', '--stat'],
      ticket: 'SWF-GAME-12',
    },
  },
  {
    method: 'run_script',
    params: {
      program: 'git',
      args: ['-C', project, 'diff', '--', 'src/swf.rs', 'probes/play_input.rs'],
      ticket: 'SWF-GAME-13',
    },
  },
  {
    method: 'search',
    params: { pattern: 'let base = ', path: 'projects/swf-cell-runtime', ticket: 'SWF-GAME-14' },
  },
];

fs.writeFileSync(
  'evidence/swf-game-check.jsonl',
  calls.map((call) => JSON.stringify(call)).join('\n') + '\n',
);
console.log(`${calls.length} check call(s) written`);
