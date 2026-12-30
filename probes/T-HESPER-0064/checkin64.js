const H = require('./door64.js');
const fs = require('fs');
const results = [];
for (const [to, tag] of [['marlowe', 'checkin64-marlowe'], ['oriel', 'checkin64-oriel']]) {
  const r = H.runDoor(['lifestream', '--say', 'T-HESPER-0064 check-in: port changed to 47717 through door with digest proof; one start and clean sentinel stop proved on 47717; handover README and text records in progress; no Antigravity session started.', '--to', to, '--as', 'hesper', '--ticket', H.T64('systems_orchestration_manager')]);
  fs.writeFileSync(H.lane + '/' + tag + '.json', r.stdout || '');
  fs.writeFileSync(H.lane + '/' + tag + '.err', r.stderr || '');
  results.push({ to, exit: r.status, stdout: (r.stdout || '').slice(0, 500), stderr: (r.stderr || '').slice(0, 300) });
  console.log(tag, 'exit', r.status, (r.stdout || '').slice(0, 200));
}
fs.writeFileSync(H.lane + '/checkins64.json', JSON.stringify(results, null, 2));
