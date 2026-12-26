const H = require('./door65.js');
const fs = require('fs');
const results = [];
const say = process.argv[2] || 'T-HESPER-0065 corrected check-in: Antigravity line closed by Ala decision and not started again; live settings untouched; kiroku daemon stopped and no listener 47717; writing Freebuff runbook and Basement Chat PWA route ticket.';
for (const [to, tag] of [['marlowe', 'checkin65-marlowe'], ['oriel', 'checkin65-oriel']]) {
  const r = H.runDoor(['lifestream', '--say', say, '--to', to, '--as', 'hesper', '--ticket', H.T65('systems_orchestration_manager')]);
  fs.writeFileSync(H.lane + '/' + tag + '.json', r.stdout || '');
  fs.writeFileSync(H.lane + '/' + tag + '.err', r.stderr || '');
  let j = {}; try { j = JSON.parse((r.stdout || '').split('\n{')[0]); } catch (e) {}
  results.push({ to, exit: r.status, held: j.held, refusal: j.refusal || null, message_digest: j.message_digest || null, envelope_digest: j.envelope_digest || null, tag, stdout: (r.stdout || '').slice(0, 700), stderr: (r.stderr || '').slice(0, 300) });
  console.log(tag, 'exit', r.status, 'held', j.held, 'refusal', j.refusal || '', (r.stdout || '').slice(0, 260));
}
fs.writeFileSync(H.lane + '/checkins65.json', JSON.stringify(results, null, 2));
H.runScript(H.lane + '/free-space65.py', 'free-space65-corrected', 'systems_orchestration_manager');
