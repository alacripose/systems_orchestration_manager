const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053';
const exe = lane + '/build/kiroku.exe';
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: lane + '/data', TMP: lane + '/intermediate', TEMP: lane + '/intermediate', TMPDIR: lane + '/intermediate',
  KIROKU_NO_UPDATE_CHECK: '1', HOME: lane + '/home', USERPROFILE: lane + '/home',
  LOCALAPPDATA: lane + '/home/AppData/Local', APPDATA: lane + '/home/AppData/Roaming'
});
const child = cp.spawn(exe, ['mcp', '--data-dir', lane + '/data', '--standalone'], { cwd: lane, env, stdio: ['pipe', 'pipe', 'pipe'] });
let buf = ''; let err = ''; let nextId = 1; const pending = new Map(); const log = [];
child.stderr.on('data', d => { err += d.toString(); });
child.stdout.on('data', d => {
  buf += d.toString(); let idx;
  while ((idx = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, idx).trim(); buf = buf.slice(idx + 1); if (!line) continue;
    try { const msg = JSON.parse(line); if (msg.id != null && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); } } catch (e) {}
  }
});
function send(method, params) {
  const id = nextId++;
  const req = { jsonrpc: '2.0', id, method, params };
  child.stdin.write(JSON.stringify(req) + '\n');
  return new Promise((resolve, reject) => { pending.set(id, resolve); setTimeout(() => reject(new Error('timeout id ' + id + ' ' + method)), 30000); });
}
function notify(method, params) { child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params }) + '\n'); }
async function tool(name, args) {
  const r = await send('tools/call', { name, arguments: args });
  let text = '';
  try { text = r.result.content.map(c => c.text || '').join('\n'); } catch (e) {}
  log.push({ tool: name, args, ok: !r.error && !(r.result && r.result.isError), error: r.error || null, isError: !!(r.result && r.result.isError), text });
  return { r, text };
}
(async () => {
  try {
    const init = await send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'hesper-trial', version: '1' } });
    notify('notifications/initialized');
    log.push({ step: 'initialize', serverInfo: init.result && init.result.serverInfo, protocolVersion: init.result && init.result.protocolVersion });
    await tool('kiroku_agents', { action: 'register', agent_id: 'hesper', display_name: 'Hesper', harness: 'freebuff', voice_summary: 'She tests local memory carefully.' });
    await tool('kiroku_agents', { action: 'register', agent_id: 'marlowe', display_name: 'Marlowe', harness: 'freebuff', voice_summary: 'He checks the shared record.' });
    await tool('kiroku_record', { author_agent: 'hesper', title: 'Trial note: Hesper private memo', narrative: 'T-HESPER-0053 trial: Hesper recorded a private test episode for kiroku inside the lane. This is not a real family record.', category: 'self_model', visibility: 'private', significance: 'low', tags: ['kiroku-trial', 't053'], projects: ['systems_orchestration_manager'], idempotency_key: 't053-hesper-private-1' });
    await tool('kiroku_record', { author_agent: 'marlowe', title: 'Trial note: Marlowe shared report', narrative: 'T-HESPER-0053 trial: Marlowe recorded a shared test episode about the kiroku memory daemon check.', category: 'engineering', visibility: 'group', significance: 'low', tags: ['kiroku-trial', 't053'], projects: ['systems_orchestration_manager'], idempotency_key: 't053-marlowe-group-1' });
    await tool('kiroku_record', { author_agent: 'hesper', title: 'Trial note: search token blue-lantern-053', narrative: 'T-HESPER-0053 trial: Hesper stored the unique search phrase blue-lantern-053 for readback through search and boot.', category: 'research', visibility: 'group', significance: 'medium', tags: ['kiroku-trial', 't053'], projects: ['systems_orchestration_manager'], idempotency_key: 't053-hesper-group-2' });
    await tool('kiroku_agents', { action: 'list' });
    await tool('kiroku_timeline', { agent_id: 'hesper', limit: 8 });
    await tool('kiroku_timeline', { agent_id: 'marlowe', limit: 8 });
    await tool('kiroku_search', { query: 'blue-lantern-053', agent_id: 'hesper', mode: 'fts', limit: 5 });
    await tool('kiroku_boot', { agent_id: 'hesper', format: 'brief' });
    await tool('kiroku_boot', { agent_id: 'marlowe', format: 'json' });
  } catch (e) {
    log.push({ fatal: e.message, stderr: err });
  }
  fs.writeFileSync(lane + '/mcp-trial-log.json', JSON.stringify(log, null, 2));
  for (const row of log) {
    if (row.step) { console.log('INIT', row.serverInfo && row.serverInfo.version); continue; }
    if (row.fatal) { console.log('FATAL', row.fatal, row.stderr); continue; }
    console.log('==', row.tool, row.ok ? 'OK' : 'ERR', row.error ? JSON.stringify(row.error) : (row.isError ? 'isError' : ''));
    console.log(row.text.slice(0, 700));
  }
  child.stdin.end();
  setTimeout(() => { try { child.kill(); } catch (e) {} process.exit(0); }, 500);
})();
