const H = require('./door65.js');
const fs = require('fs');
const cp = require('child_process');
const live = 'C:/Users/ala/.gemini/config/mcp_config.json';
const data = H.root + '/lives/hesper/tools/kiroku/data-live';
H.runScript(H.lane + '/free-space65.py', 'free-space65-start', 'systems_orchestration_manager');
const liveRead = H.doorRead(live, 'live-config65-before', 'ala-gemini');
const liveRaw = fs.readFileSync(H.lane + '/live-config65-before.json', 'utf8');
const r = JSON.parse(liveRaw.split('\n{')[0]);
let parsed = null, ok = false, why = '';
try {
  parsed = JSON.parse(r.content);
  const k = parsed && parsed.mcpServers && parsed.mcpServers.kiroku;
  const expectedCommand = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe';
  const expectedData = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live';
  ok = r.held === true && r.bytes === 378 && r.digest === 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29' && k && k.command === expectedCommand && Array.isArray(k.args) && k.args.length === 1 && k.args[0] === 'mcp' && k.env && k.env.KIROKU_DATA_DIR === expectedData && k.env.KIROKU_AGENT_ID === 'hesper' && k.env.KIROKU_BRIEF_BUDGET === '8192';
  if (!ok) why = 'entry or digest/bytes differs from expected';
  fs.writeFileSync(H.lane + '/live-config65-before-check.json', JSON.stringify({ read_exit: r.held, digest: r.digest, bytes: r.bytes, content: parsed, top_keys: Object.keys(parsed), mcp_servers_keys: Object.keys(parsed.mcpServers || {}), kiroku_keys: Object.keys(k), command_absolute: /^[A-Za-z]:\//.test(k.command), ok, why }, null, 2));
  console.log(JSON.stringify({ held: r.held, digest: r.digest, bytes: r.bytes, top_keys: Object.keys(parsed), mcp_servers_keys: Object.keys(parsed.mcpServers || {}), ok, why }, null, 2));
} catch (e) { ok = false; why = e.message; console.log('PARSE FAIL', e.message); }
const cfg = H.doorRead(data + '/config.toml', 'data-live-config65-before', 'systems_orchestration_manager');
if (!(cfg.held && cfg.digest === 'blake3:d11032b4486184d0b5f3e94ca8c09694dfe941f8365aaf727ec39c11df0e5322' && cfg.bytes === 8089 && cfg.content.includes('bind = "127.0.0.1:47717"'))) { console.log('CONFIG MISMATCH', cfg.digest, cfg.bytes); process.exit(1); }
H.doorList(H.root + '/lives/hesper/kiroku-wiring', 'list-wiring65', 'systems_orchestration_manager');
H.doorList(data, 'list-data-live65-start', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0064.md', 'read-t64-65', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0063.md', 'read-t63-65', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0008.md', 'read-tracker65-before', 'systems_orchestration_manager');
H.doorRead('F:/Documents/civilians/contracts/development_contract.md', 'contract65', 'civilians');
H.doorRead('C:/Users/ala/Documents/shploingus-clean/AGENT-language.md', 'language65', 'shploingus-clean');
H.doorRead('F:/Documents/systems_orchestration_manager/AGENTS.md', 'agents65', 'systems_orchestration_manager');
H.doorList('C:/Users/ala/.gemini/config', 'list-gemini-config65-before', 'ala-gemini');
H.doorList('C:/Users/ala/.gemini/antigravity-ide/conversations', 'list-ag-conversations65-before', 'ala-gemini');
H.doorRead('C:/Users/ala/.gemini/antigravity-ide/bin/agentapi.bat', 'read-agentapi65', 'ala-gemini');
if (!ok) { console.log('STOP: live settings mismatch'); process.exit(1); }
const hs = cp.spawnSync(H.D, ['hash', H.root + '/lives/hesper/tools/kiroku/kiroku.exe'], { encoding: 'utf8' });
fs.writeFileSync(H.lane + '/kiroku-exe65.json', JSON.stringify({ path: H.root + '/lives/hesper/tools/kiroku/kiroku.exe', bytes: fs.statSync(H.root + '/lives/hesper/tools/kiroku/kiroku.exe').size, digest: (hs.stdout || '').trim() }, null, 2));
console.log('exe', fs.statSync(H.root + '/lives/hesper/tools/kiroku/kiroku.exe').size, (hs.stdout || '').trim());
console.log('config before', cfg.digest, cfg.bytes);
