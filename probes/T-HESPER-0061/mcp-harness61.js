const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0061';
const dataDir = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-test';
const exe = 'F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe';
const mode = process.argv[2] || 'up';
const agent = process.argv[3] || 'hesper';
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: dataDir,
  KIROKU_AGENT_ID: agent,
  KIROKU_BRIEF_BUDGET: '8192',
  KIROKU_NO_UPDATE_CHECK: '1',
  TMP: lane + '/intermediate', TEMP: lane + '/intermediate', TMPDIR: lane + '/intermediate',
  HOME: lane + '/home', USERPROFILE: lane + '/home',
  LOCALAPPDATA: lane + '/home/AppData/Local', APPDATA: lane + '/home/AppData/Roaming'
});
const args = mode.startsWith('remote') ? ['mcp', '--remote', 'http://127.0.0.1:47731/mcp'] : ['mcp'];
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
  return new Promise((resolve, reject) => { pending.set(id, resolve); setTimeout(() => { if (pending.has(id)) { pending.delete(id); reject(new Error('timeout id ' + id + ' ' + method)); } }, timeoutMs || 15000); });
}
function notify(method, params) { child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params }) + '\n'); }
async function tool(name, args) {
  const r = await send('tools/call', { name, arguments: args }, 20000);
  let text = ''; try { text = r.result.content.map(c => c.text || '').join('\n'); } catch (e) {}
  const row = { who: agent, tool: name, args, ok: !r.error && !(r.result && r.result.isError), error: r.error || null, isError: !!(r.result && r.result.isError), text };
  log.push(row); return { r, text, row };
}
(async () => {
  const out = { mode, agent, exe, args, env_keys: ['KIROKU_DATA_DIR','KIROKU_AGENT_ID','KIROKU_BRIEF_BUDGET','KIROKU_NO_UPDATE_CHECK'], started_utc: new Date().toISOString(), log, harness_alive: false, failure: null };
  try {
    const init = await send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 't061-harness-' + mode, version: '1' } }, mode.startsWith('down') || mode.startsWith('remote') ? 8000 : 15000);
    notify('notifications/initialized', {});
    log.push({ step: 'initialize', serverInfo: init.result && init.result.serverInfo, protocolVersion: init.result && init.result.protocolVersion });
    if (mode === 'up') {
      const tools = await send('tools/list', {}, 15000);
      log.push({ step: 'tools/list', tools: ((tools.result && tools.result.tools) || []).map(t => t.name) });
      await tool('kiroku_agents', { action: 'register', agent_id: 'hesper', display_name: 'Hesper', harness: 'test-harness', voice_summary: 'She tests local memory carefully.' });
      await tool('kiroku_agents', { action: 'register', agent_id: 'marlowe', display_name: 'Marlowe', harness: 'test-harness', voice_summary: 'He checks the shared record.' });
      await tool('kiroku_record', { author_agent: 'hesper', title: 'T061 private note: kestrel', narrative: 'T-HESPER-0061 live lane test: Hesper wrote a private test episode for daemon readback. Token private-kestrel-061. Not a real family record.', category: 'self_model', visibility: 'private', significance: 'low', tags: ['kiroku-t061'], projects: ['systems_orchestration_manager'], idempotency_key: 't061-hesper-private-1' });
      await tool('kiroku_search', { query: 'private-kestrel-061', agent_id: 'marlowe', mode: 'fts', limit: 5 });
      await tool('kiroku_search', { query: 'private-kestrel-061', agent_id: 'hesper', mode: 'fts', limit: 5 });
      await tool('kiroku_boot', { agent_id: 'marlowe', format: 'brief' });
    } else {
      // daemon-absent harness check: kiroku MCP responded; log what it did, harness continues.
      out.auto_spawn_or_connected = true;
    }
    out.harness_alive = true;
  } catch (e) {
    out.failure = { name: 'kiroku_tool_unavailable', detail: e.message, stderr: err.slice(0, 2000) };
    out.harness_alive = true;
    out.harness_fallback = 'local harness task completed without kiroku: t061-fallback-ok';
  }
  out.finished_utc = new Date().toISOString();
  out.stderr = err.slice(0, 4000);
  fs.writeFileSync(lane + '/mcp-' + mode + '61-log.json', JSON.stringify(out, null, 2));
  console.log(JSON.stringify({ mode, harness_alive: out.harness_alive, failure: out.failure, auto_spawn_or_connected: out.auto_spawn_or_connected || null, serverInfo: (log.find(x => x.step === 'initialize') || {}).serverInfo || null, tools: ((log.find(x => x.step === 'tools/list') || {}).tools || []).length, rows: log.filter(x => x.tool).map(x => ({ tool: x.tool, ok: x.ok, isError: x.isError, error: x.error && x.error.message, text: x.text.slice(0, 300) })) }, null, 2).slice(0, 4000));
  child.stdin.end();
  setTimeout(() => { try { child.kill(); } catch (e) {} process.exit(0); }, 500);
})();
