const H = require('./door63.js');
const fs = require('fs');
const results = [];
for (const [to, tag] of [['marlowe', 'checkin63-marlowe'], ['oriel', 'checkin63-oriel']]) {
  const r = H.runDoor(['lifestream', '--say', 'T-HESPER-0063 check-in: data-live initialized FTS-only; stdio launch shape proven with two private voice notes and clean sentinel stop/restart; no Antigravity session started.', '--to', to, '--as', 'hesper', '--ticket', H.T63('systems_orchestration_manager')]);
  fs.writeFileSync(H.lane + '/' + tag + '.json', r.stdout || '');
  fs.writeFileSync(H.lane + '/' + tag + '.err', r.stderr || '');
  results.push({ to, exit: r.status, stdout: (r.stdout || '').slice(0, 500), stderr: (r.stderr || '').slice(0, 300) });
  console.log(tag, 'exit', r.status, (r.stdout || '').slice(0, 200));
}
fs.writeFileSync(H.lane + '/checkins63.json', JSON.stringify(results, null, 2));
