const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0064';
const chk = JSON.parse(fs.readFileSync(lane + '/live-config64-check.json', 'utf8'));
const cfg = chk.content.mcpServers.kiroku;
const exe = cfg.command;
const args = cfg.args;
const cfgEnv = cfg.env;
if (!/^[A-Za-z]:\//.test(exe)) throw new Error('command not absolute: ' + exe);
for (const d of ['envhome', 'envhome/AppData/Local', 'envhome/AppData/Roaming', 'envlocal', 'envscratch']) fs.mkdirSync(lane + '/' + d, { recursive: true });
const isolation = {
  HOME: lane + '/envhome', USERPROFILE: lane + '/envhome',
  LOCALAPPDATA: lane + '/envhome/AppData/Local', APPDATA: lane + '/envhome/AppData/Roaming',
  TMP: lane + '/envscratch', TEMP: lane + '/envscratch', TMPDIR: lane + '/envscratch'
};
const env = Object.assign({}, process.env, isolation, cfgEnv);
const child = cp.spawn(exe, args, { cwd: lane, env, stdio: ['pipe', 'pipe', 'pipe'] });
let buf = '', err = '', nextId = 1, pending = new Map(), log = [];
child.stderr.on('data', d => { err += d.toString(); });
child.stdout.on('data', d => {
  buf += d.toString(); let idx;
  while ((idx = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, idx).trim(); buf = buf.slice(idx + 1); if (!line) continue;
    try { const msg = JSON.parse(line); if (msg.id != null && pending.has(msg.id)) { const fn = pending.get(msg.id); pending.delete(msg.id); fn(msg); } } catch (e) {}
  }
});
function send(method, params, timeoutMs) {
  const id = nextId++;
  child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
  return new Promise((resolve, reject) => { pending.set(id, resolve); setTimeout(() => { if (pending.has(id)) { pending.delete(id); reject(new Error('timeout id ' + id + ' ' + method)); } }, timeoutMs || 30000); });
}
function notify(method, params) { child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params }) + '\n'); }
async function tool(name, a) {
  const r = await send('tools/call', { name, arguments: a }, 30000);
  let text = ''; try { text = r.result.content.map(c => c.text || '').join('\n'); } catch (e) {}
  const row = { tool: name, args: a, ok: !r.error && !(r.result && r.result.isError), error: r.error || null, isError: !!(r.result && r.result.isError), text, jsonrpc_id: r.id };
  log.push(row);
  return { r, text, row };
}
(async () => {
  const out = { launch_shape: { exe, args, config_env_keys: Object.keys(cfgEnv), config_env: cfgEnv, isolation_env_keys: Object.keys(isolation), isolation_env: isolation, cwd: lane, command_absolute: true, note: 'process env is ambient + isolation + exact three config values; the three launch values equal the live settings file env' }, started_utc: new Date().toISOString(), log, assertions: {}, failure: null };
  try {
    const init = await send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 't064-port-47717', version: '1' } }, 30000);
    notify('notifications/initialized', {});
    out.initialize = { serverInfo: init.result && init.result.serverInfo, protocolVersion: init.result && init.result.protocolVersion, capabilities: init.result && init.result.capabilities };
    const tools = await send('tools/list', {}, 20000);
    const names = ((tools.result && tools.result.tools) || []).map(t => t.name);
    out.tools_list = { count: names.length, names };
    if (!names.includes('kiroku_search')) throw new Error('tools/list missing kiroku_search');
    const sH = await tool('kiroku_search', { query: 'live-hesper-amber-063', agent_id: 'hesper', mode: 'fts', limit: 5 });
    out.search_result = sH.text;
    out.assertions = { initialize_server_name_kiroku: out.initialize.serverInfo && out.initialize.serverInfo.name === 'kiroku', initialize_version_1_4_12: out.initialize.serverInfo && out.initialize.serverInfo.version === '1.4.12', tools_count_11: names.length === 11, search_ok: sH.row.ok, search_finds_hesper_fixture: sH.text.includes('live-hesper-amber-063') && sH.text.includes('T063 live Hesper note: amber') };
  } catch (e) { out.failure = e.message; }
  out.ended_utc = new Date().toISOString();
  out.stderr = err;
  try { child.stdin.end(); } catch (e) {}
  await new Promise(resolve => { const t = setTimeout(() => { try { child.kill(); } catch (e) {} resolve(); }, 3000); child.on('close', () => { clearTimeout(t); resolve(); }); });
  out.child_exit = { code: child.exitCode, signal: child.signalCode, ended_after_close_utc: new Date().toISOString() };
  fs.writeFileSync(lane + '/mcp-live64.json', JSON.stringify(out, null, 2));
  console.log(JSON.stringify({ started_utc: out.started_utc, initialize: out.initialize, tools_count: out.tools_list && out.tools_list.count, assertions: out.assertions, failure: out.failure, child_exit: out.child_exit }, null, 2));
  if (out.failure || !Object.values(out.assertions).every(Boolean)) process.exit(1);
})();
