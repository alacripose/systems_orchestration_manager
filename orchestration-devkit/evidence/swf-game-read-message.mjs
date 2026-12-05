// The owner asked for `projects/swf-cell-runtime/reports/message-timeline.md`
// and the loopback tunnel. The read is an act, so it carries a ticket and
// comes back with the digest of the bytes that were read.
import fs from 'node:fs';

const calls = [
  {
    method: 'read_file',
    params: { path: 'projects/swf-cell-runtime/reports/message-timeline.md', ticket: 'TUNNEL-1' },
  },
  {
    method: 'list_dir',
    params: { path: 'projects/swf-cell-runtime/reports', ticket: 'TUNNEL-2' },
  },
];

fs.writeFileSync(
  'evidence/swf-game-read-message.jsonl',
  calls.map((call) => JSON.stringify(call)).join('\n') + '\n',
);
console.log(`${calls.length} read call(s) written`);
