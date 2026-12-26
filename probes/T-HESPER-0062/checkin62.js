const H = require('./door62.js');
const fs = require('fs');
const results = [];
for (const [to, tag] of [['marlowe', 'checkin62-marlowe'], ['oriel', 'checkin62-oriel']]) {
  const r = H.runDoor(['lifestream', '--say', 'T-HESPER-0062 check-in: live Antigravity mcp_config.json wired with mcpServers.kiroku; rollback to exact 0 bytes proved; final wired state written back.', '--to', to, '--as', 'hesper', '--ticket', H.T62('systems_orchestration_manager')]);
  fs.writeFileSync(H.lane + '/' + tag + '.json', r.stdout || '');
  fs.writeFileSync(H.lane + '/' + tag + '.err', r.stderr || '');
  results.push({ to, exit: r.status, stdout: (r.stdout || '').slice(0, 500), stderr: (r.stderr || '').slice(0, 300) });
  console.log(tag, 'exit', r.status, (r.stdout || '').slice(0, 200));
}
fs.writeFileSync(H.lane + '/checkins62.json', JSON.stringify(results, null, 2));
