const H = require('./door63.js');
const fs = require('fs');
const cp = require('child_process');
const live = 'C:/Users/ala/.gemini/config/mcp_config.json';
H.runScript(H.lane + '/free-space63.py', 'free-space-63-start', 'systems_orchestration_manager');
const liveRead = H.doorRead(live, 'live-config63-read', 'ala-gemini');
const liveRaw = fs.readFileSync(H.lane + '/live-config63-read.json', 'utf8');
const r = JSON.parse(liveRaw.split('\n{')[0]);
let parsed = null, ok = false, why = '';
try {
  parsed = JSON.parse(r.content);
  const k = parsed && parsed.mcpServers && parsed.mcpServers.kiroku;
  const expectedCommand = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe';
  const expectedData = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live';
  ok = r.held === true && r.bytes === 378 && r.digest === 'blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29' && Object.keys(parsed).length === 1 && Object.keys(parsed.mcpServers).length === 1 && Object.keys(parsed.mcpServers)[0] === 'kiroku' && k && k.command === expectedCommand && Array.isArray(k.args) && k.args.length === 1 && k.args[0] === 'mcp' && k.env && Object.keys(k.env).length === 3 && k.env.KIROKU_DATA_DIR === expectedData && k.env.KIROKU_AGENT_ID === 'hesper' && k.env.KIROKU_BRIEF_BUDGET === '8192' && !('serverUrl' in k) && !('cwd' in k);
  if (!ok) why = 'entry or digest/bytes differs from T62 expected';
  fs.writeFileSync(H.lane + '/live-config63-check.json', JSON.stringify({ read_exit: r.held, digest: r.digest, bytes: r.bytes, content: parsed, command_absolute: /^[A-Za-z]:\//.test(k.command), top_keys: Object.keys(parsed), mcp_servers_keys: Object.keys(parsed.mcpServers), kiroku_keys: Object.keys(k), env_keys: Object.keys(k.env), ok, why }, null, 2));
  console.log(JSON.stringify({ held: r.held, digest: r.digest, bytes: r.bytes, ok, why, command: k.command, args: k.args, env: k.env }, null, 2));
} catch (e) { ok = false; why = e.message; console.log('PARSE FAIL', e.message); }
H.doorList('C:/Users/ala/.gemini/config', 'live-config63-dir-list', 'ala-gemini');
H.doorList(H.root + '/lives/hesper/tools/kiroku', 'tools-kiroku63-list-pre', 'systems_orchestration_manager');
H.runScript(H.lane + '/copybackup63.py', 'copybackup63', 'systems_orchestration_manager');
const br = JSON.parse(fs.readFileSync(H.lane + '/copybackup63.json'));
const bo = JSON.parse(br.stdout || '{}');
const bd = H.hash(H.lane + '/backup/mcp_config.pre');
const permW = H.doorWrite(H.lane + '/backup/mcp_config.pre', 'lives/hesper/kiroku-wiring/mcp_config.pre', 'write-perm-backup63', 'systems_orchestration_manager', null, null, 'write-perm-backup63');
const permHashJ = cp.spawnSync(H.D, ['hash', H.root + '/lives/hesper/kiroku-wiring/mcp_config.pre'], { encoding: 'utf8' });
const permHash = (permHashJ.stdout || '').trim();
H.doorList(H.root + '/lives/hesper/kiroku-wiring', 'list-perm-backup63', 'systems_orchestration_manager');
const backupRec = { lane_backup: 'probes/T-HESPER-0063/backup/mcp_config.pre', lane_backup_bytes: fs.statSync(H.lane + '/backup/mcp_config.pre').size, lane_backup_digest: bd, lane_backup_sha256: bo.sha256, permanent_path: 'lives/hesper/kiroku-wiring/mcp_config.pre', permanent_write_held: permW.held, permanent_digest: permW.digest, permanent_hash: permHash, permanent_bytes: permW.bytes, source_backup: 'probes/T-HESPER-0062/backup/mcp_config.pre' };
fs.writeFileSync(H.lane + '/backup63.json', JSON.stringify(backupRec, null, 2));
console.log('backup63', JSON.stringify(backupRec));
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0062.md', 'read-t62-plan63', 'systems_orchestration_manager');
H.doorRead('F:/Documents/civilians/contracts/development_contract.md', 'contract63', 'civilians');
H.doorRead('C:/Users/ala/Documents/shploingus-clean/AGENT-language.md', 'language63', 'shploingus-clean');
H.doorRead('F:/Documents/systems_orchestration_manager/AGENTS.md', 'agents63', 'systems_orchestration_manager');
if (!ok) { console.log('STOP: live settings moved or mismatch; no data-live init'); process.exit(1); }
