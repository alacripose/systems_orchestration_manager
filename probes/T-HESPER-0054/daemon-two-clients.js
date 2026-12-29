const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053';
const exe = lane + '/build/kiroku.exe';
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: lane + '/data', TMP: lane + '/intermediate', TEMP: lane + '/intermediate', TMPDIR: lane + '/intermediate',
  KIROKU_NO_UPDATE_CHECK: '1', HOME: lane + '/home', USERPROFILE: lane + '/home',
  LOCALAPPDATA: lane + '/home/AppData/Local', APPDATA: lane + '/home/AppData/Roaming'
});
function client(agent) {
  const child = cp.spawn(exe, ['mcp', '--data-dir', lane + '/data', '--agent', agent, '--remote', 'http://127.0.0.1:47731/mcp'], { cwd: lane, env, stdio: ['pipe', 'pipe', 'pipe'] });
  const c = { agent, child, buf: '', err: '', nextId: 1, pending: new Map(), log: [] };
  c.child.stderr.on('data', d => { c.err += d.toString(); });
  c.child.stdout.on('data', d => {
    c.buf += d.toString(); let idx;
    while ((idx = c.buf.indexOf('\n')) >= 0) {
      const line = c.buf.slice(0, idx).trim(); c.buf = c.buf.slice(idx + 1); if (!line) continue;
      try { const msg = JSON.parse(line); if (msg.id != null && c.pending.has(msg.id)) { const fn = c.pending.get(msg.id); c.pending.delete(msg.id); fn(msg); } } catch (e) {}
    }
  });
  c.send = (method, params) => {
    const id = c.nextId++;
    c.child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n');
    return new Promise((resolve, reject) => { c.pending.set(id, resolve); setTimeout(() => reject(new Error('timeout id ' + id + ' ' + method)), 30000); });
  };
  c.notify = (method, params) => { c.child.stdin.write(JSON.stringify({ jsonrpc: '2.0', method, params }) + '\n'); };
  c.tool = async (name, args) => {
    const r = await c.send('tools/call', { name, arguments: args });
    let text = '';
    try { text = r.result.content.map(x => x.text || '').join('\n'); } catch (e) {}
    const row = { who: agent, tool: name, args: Object.assign({}, args), ok: !r.error && !(r.result && r.result.isError), error: r.error || null, isError: !!(r.result && r.result.isError), text };
    if (row.args && row.args.narrative) row.args.narrative = row.args.narrative;
    c.log.push(row); return { r, text, row };
  };
  return c;
}
(async () => {
  const H = client('hesper'), M = client('marlowe');
  const log = [];
  try {
    const [hi, mi] = await Promise.all([
      H.send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'hesper-http-client', version: '1' } }),
      M.send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'marlowe-http-client', version: '1' } })
    ]);
    H.notify('notifications/initialized'); M.notify('notifications/initialized');
    log.push({ step: 'initialize', hesper: hi.result && hi.result.serverInfo, marlowe: mi.result && mi.result.serverInfo });
    const [ht, mt] = await Promise.all([H.send('tools/list', {}), M.send('tools/list', {})]);
    log.push({ step: 'tools/list', hesper: (ht.result && ht.result.tools || []).map(t => t.name), marlowe: (mt.result && mt.result.tools || []).map(t => t.name) });
    log.push(JSON.parse(JSON.stringify((await H.tool('kiroku_agents', { action: 'list' })).row)));
    const recH = H.tool('kiroku_record', { author_agent: 'hesper', title: 'Daemon trial: Hesper private sealed note', narrative: 'T-HESPER-0054 shared daemon trial: Hesper wrote a private memo with the token sealed-otter-054. This is a test record, not a family record.', category: 'self_model', visibility: 'private', significance: 'low', tags: ['kiroku-daemon-trial', 't054'], projects: ['systems_orchestration_manager'], idempotency_key: 't054-hesper-private-1' });
    const recM = M.tool('kiroku_record', { author_agent: 'marlowe', title: 'Daemon trial: Marlowe shared report', narrative: 'T-HESPER-0054 shared daemon trial: Marlowe wrote a group report with the token shared-heron-054 while Hesper wrote at the same time.', category: 'engineering', visibility: 'group', significance: 'low', tags: ['kiroku-daemon-trial', 't054'], projects: ['systems_orchestration_manager'], idempotency_key: 't054-marlowe-group-1' });
    const t0 = Date.now();
    const [rh, rm] = await Promise.all([recH, recM]);
    log.push({ step: 'concurrent-record', elapsed_ms: Date.now() - t0, hesper: rh.row, marlowe: rm.row });
    log.push(JSON.parse(JSON.stringify((await H.tool('kiroku_search', { query: 'sealed-otter-054', agent_id: 'hesper', mode: 'fts', limit: 5 })).row)));
    log.push(JSON.parse(JSON.stringify((await M.tool('kiroku_search', { query: 'sealed-otter-054', agent_id: 'marlowe', mode: 'fts', limit: 5 })).row)));
    log.push(JSON.parse(JSON.stringify((await H.tool('kiroku_search', { query: 'shared-heron-054', agent_id: 'hesper', mode: 'fts', limit: 5 })).row)));
    log.push(JSON.parse(JSON.stringify((await M.tool('kiroku_search', { query: 'shared-heron-054', agent_id: 'marlowe', mode: 'fts', limit: 5 })).row)));
    log.push(JSON.parse(JSON.stringify((await H.tool('kiroku_boot', { agent_id: 'hesper', format: 'brief' })).row)));
    log.push(JSON.parse(JSON.stringify((await M.tool('kiroku_boot', { agent_id: 'marlowe', format: 'json' })).row)));
    log.push(JSON.parse(JSON.stringify((await H.tool('kiroku_timeline', { agent_id: 'hesper', limit: 10 })).row)));
    log.push(JSON.parse(JSON.stringify((await M.tool('kiroku_timeline', { agent_id: 'marlowe', limit: 10 })).row)));
  } catch (e) {
    log.push({ fatal: e.message, hesper_err: H.err, marlowe_err: M.err });
  }
  fs.writeFileSync(lane + '/daemon-two-clients-log.json', JSON.stringify({ log, hesper_stderr: H.err, marlowe_stderr: M.err }, null, 2));
  for (const row of log) {
    if (row.step) { console.log('==' + row.step, JSON.stringify(row).slice(0, 800)); continue; }
    if (row.fatal) { console.log('FATAL', row.fatal, row.hesper_err, row.marlowe_err); continue; }
    console.log('==', row.who, row.tool, row.ok ? 'OK' : 'ERR', row.error ? JSON.stringify(row.error) : (row.isError ? 'isError' : ''));
    console.log(row.text.slice(0, 700));
  }
  H.child.stdin.end(); M.child.stdin.end();
  setTimeout(() => { try { H.child.kill(); M.child.kill(); } catch (e) {} process.exit(0); }, 700);
})();
