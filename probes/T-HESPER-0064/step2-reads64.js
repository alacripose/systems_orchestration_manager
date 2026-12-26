const H = require('./door64.js');
const fs = require('fs');
const cp = require('child_process');
const live = 'C:/Users/ala/.gemini/config/mcp_config.json';
const data = H.root + '/lives/hesper/tools/kiroku/data-live';
H.runScript(H.lane + '/free-space64.py', 'free-space64-start', 'systems_orchestration_manager');
const liveRead = H.doorRead(live, 'live-config64-read', 'ala-gemini');
const liveRaw = fs.readFileSync(H.lane + '/live-config64-read.json', 'utf8');
const r = JSON.parse(liveRaw.split('\n{')[0]);
let parsed = null, ok = false, why = '';
try {
  parsed = JSON.parse(r.content);
  const k = parsed && parsed.mcpServers && parsed.mcpServers.kiroku;
  const expectedCommand = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe';
  const expectedData = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live';
  ok = r.held === true && r.bytes === 378 && r.digest === 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29' && k && k.command === expectedCommand && Array.isArray(k.args) && k.args.length === 1 && k.args[0] === 'mcp' && k.env && k.env.KIROKU_DATA_DIR === expectedData && k.env.KIROKU_AGENT_ID === 'hesper' && k.env.KIROKU_BRIEF_BUDGET === '8192';
  if (!ok) why = 'entry or digest/bytes differs from expected';
  fs.writeFileSync(H.lane + '/live-config64-check.json', JSON.stringify({ read_exit: r.held, digest: r.digest, bytes: r.bytes, content: parsed, command_absolute: /^[A-Za-z]:\//.test(k.command), ok, why }, null, 2));
  console.log(JSON.stringify({ held: r.held, digest: r.digest, bytes: r.bytes, ok, why }, null, 2));
} catch (e) { ok = false; why = e.message; console.log('PARSE FAIL', e.message); }
const cfg = H.doorRead(data + '/config.toml', 'data-live-config64-before', 'systems_orchestration_manager');
if (!(cfg.held && cfg.digest === 'blake3:7bbed588804f41f23418dd6e3c62a1963af1bbdbe7ae98f1ed81584b12dbc7a6' && cfg.bytes === 8089 && cfg.content.includes('bind = "127.0.0.1:47731"'))) { console.log('CONFIG MISMATCH', cfg.digest, cfg.bytes); process.exit(1); }
H.doorList(H.root + '/lives/hesper/kiroku-wiring', 'list-wiring64', 'systems_orchestration_manager');
H.doorList(data, 'list-data-live64-start', 'systems_orchestration_manager');
H.doorRead(data + '/markdown/episodes/2026-12-26/hesper/ep-2026-12-26-hesper-private-192fe8.md', 'note-hesper64', 'systems_orchestration_manager');
H.doorRead(data + '/markdown/episodes/2026-12-26/marlowe/ep-2026-12-26-marlowe-private-99405e.md', 'note-marlowe64', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0063.md', 'read-t63-64', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker64-before', 'systems_orchestration_manager');
H.doorRead('F:/Documents/civilians/contracts/development_contract.md', 'contract64', 'civilians');
H.doorRead('C:/Users/ala/Documents/shploingus-clean/AGENT-language.md', 'language64', 'shploingus-clean');
H.doorRead('F:/Documents/systems_orchestration_manager/AGENTS.md', 'agents64', 'systems_orchestration_manager');
if (!ok) { console.log('STOP: live settings mismatch'); process.exit(1); }
const hs = cp.spawnSync(H.D, ['hash', H.root + '/lives/hesper/tools/kiroku/kiroku.exe'], { encoding: 'utf8' });
fs.writeFileSync(H.lane + '/kiroku-exe64.json', JSON.stringify({ path: H.root + '/lives/hesper/tools/kiroku/kiroku.exe', bytes: fs.statSync(H.root + '/lives/hesper/tools/kiroku/kiroku.exe').size, digest: (hs.stdout || '').trim() }, null, 2));
console.log('exe', fs.statSync(H.root + '/lives/hesper/tools/kiroku/kiroku.exe').size, (hs.stdout || '').trim());
console.log('config before', cfg.digest, cfg.bytes);
