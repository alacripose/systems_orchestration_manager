const fs = require('fs');
const cp = require('child_process');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0063';
const mode = process.argv[2] || 'first';
const chk = JSON.parse(fs.readFileSync(lane + '/live-config63-check.json', 'utf8'));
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
  const out = { mode, launch_shape: { exe, args, config_env_keys: Object.keys(cfgEnv), config_env: cfgEnv, isolation_env_keys: Object.keys(isolation), isolation_env: isolation, cwd: lane, command_absolute: true, note: 'process env is ambient + isolation + exact three config values; the three launch values equal the live settings file env' }, started_utc: new Date().toISOString(), log, assertions: {}, failure: null };
  try {
    const init = await send('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 't063-live-' + mode, version: '1' } }, 30000);
    notify('notifications/initialized', {});
    out.initialize = { serverInfo: init.result && init.result.serverInfo, protocolVersion: init.result && init.result.protocolVersion, capabilities: init.result && init.result.capabilities };
    const tools = await send('tools/list', {}, 20000);
    const names = ((tools.result && tools.result.tools) || []).map(t => t.name);
    out.tools_list = { count: names.length, names };
    if (!names.includes('kiroku_search')) throw new Error('tools/list missing kiroku_search');
    if (mode === 'first') {
      const tokens = { hesper: 'live-hesper-amber-063', marlowe: 'live-marlowe-cobalt-063' };
      out.tokens = tokens;
      await tool('kiroku_agents', { action: 'register', agent_id: 'hesper', display_name: 'Hesper', harness: 't63-live-test', voice_summary: 'She tests local memory carefully.' });
      await tool('kiroku_agents', { action: 'register', agent_id: 'marlowe', display_name: 'Marlowe', harness: 't63-live-test', voice_summary: 'He checks the shared record.' });
      const rh = await tool('kiroku_record', { author_agent: 'hesper', title: 'T063 live Hesper note: amber', narrative: 'T-HESPER-0063 data-live launch test. Hesper private note. Text: The amber feather waits beside the quiet door. Token live-hesper-amber-063. Not a real family record.', category: 'self_model', visibility: 'private', significance: 'low', tags: ['kiroku-t063', 'data-live'], projects: ['systems_orchestration_manager'], idempotency_key: 't063-hesper-private-1' });
      const rm = await tool('kiroku_record', { author_agent: 'marlowe', title: 'T063 live Marlowe note: cobalt', narrative: 'T-HESPER-0063 data-live launch test. Marlowe private note. Text: The cobalt lantern burns by the west window. Token live-marlowe-cobalt-063. Not a real family record.', category: 'self_model', visibility: 'private', significance: 'low', tags: ['kiroku-t063', 'data-live'], projects: ['systems_orchestration_manager'], idempotency_key: 't063-marlowe-private-1' });
      const sHH = await tool('kiroku_search', { query: tokens.hesper, agent_id: 'hesper', mode: 'fts', limit: 5 });
      const sHM = await tool('kiroku_search', { query: tokens.marlowe, agent_id: 'hesper', mode: 'fts', limit: 5 });
      const sMH = await tool('kiroku_search', { query: tokens.hesper, agent_id: 'marlowe', mode: 'fts', limit: 5 });
      const sMM = await tool('kiroku_search', { query: tokens.marlowe, agent_id: 'marlowe', mode: 'fts', limit: 5 });
      out.assertions = {
        register_ok: log.filter(x => x.tool === 'kiroku_agents').every(x => x.ok),
        record_ok: rh.row.ok && rm.row.ok,
        hesper_search_own_has_token_and_phrase: sHH.text.includes(tokens.hesper) && sHH.text.includes('amber feather waits beside the quiet door'),
        hesper_search_other_absent: !sHH.text.includes(tokens.marlowe),
        hesper_search_marlowe_token_none: !sHM.text.includes(tokens.marlowe),
        marlowe_search_own_has_token_and_phrase: sMM.text.includes(tokens.marlowe) && sMM.text.includes('cobalt lantern burns by the west window'),
        marlowe_search_other_absent: !sMM.text.includes(tokens.hesper),
        marlowe_search_hesper_token_none: !sMH.text.includes(tokens.hesper),
        readback_hesper_text_shown: sHH.text.includes('T-HESPER-0063 data-live launch test. Hesper private note.'),
        readback_marlowe_text_shown: sMM.text.includes('T-HESPER-0063 data-live launch test. Marlowe private note.')
      };
    } else {
      const tokens = { hesper: 'live-hesper-amber-063', marlowe: 'live-marlowe-cobalt-063' };
      out.tokens = tokens;
      const sHH = await tool('kiroku_search', { query: tokens.hesper, agent_id: 'hesper', mode: 'fts', limit: 5 });
      const sHM = await tool('kiroku_search', { query: tokens.marlowe, agent_id: 'hesper', mode: 'fts', limit: 5 });
      const sMH = await tool('kiroku_search', { query: tokens.hesper, agent_id: 'marlowe', mode: 'fts', limit: 5 });
      const sMM = await tool('kiroku_search', { query: tokens.marlowe, agent_id: 'marlowe', mode: 'fts', limit: 5 });
      const parse = (x) => { try { return JSON.parse(x.text); } catch (e) { return null; } };
      const pHH = parse(sHH), pHM = parse(sHM), pMH = parse(sMH), pMM = parse(sMM);
      out.parsed_searches = { hesper_searches_hesper: pHH, hesper_searches_marlowe: pHM, marlowe_searches_hesper: pMH, marlowe_searches_marlowe: pMM };
      const ownHit = (p, tok, phrase, author) => !!p && p.count === 1 && p.hits && p.hits.length === 1 && p.hits[0].author_agent === author && p.hits[0].snippet.includes(tok) && p.hits[0].snippet.includes(phrase);
      const noHit = (p) => !!p && p.count === 0 && p.hits && p.hits.length === 0;
      out.assertions = {
        after_restart_hesper_own: ownHit(pHH, tokens.hesper, 'amber feather waits beside the quiet door', 'hesper'),
        after_restart_hesper_other_absent: noHit(pHM),
        after_restart_marlowe_own: ownHit(pMM, tokens.marlowe, 'cobalt lantern burns by the west window', 'marlowe'),
        after_restart_marlowe_other_absent: noHit(pMH)
      };
    }
    out.harness_alive = true;
  } catch (e) {
    out.failure = { message: e.message, stack: (e.stack || '').slice(0, 2000), stderr: err.slice(0, 4000) };
  }
  out.finished_utc = new Date().toISOString();
  out.stderr = err.slice(0, 8000);
  fs.writeFileSync(lane + '/mcp-live63-' + mode + '.json', JSON.stringify(out, null, 2));
  const summary = { mode, initialize: out.initialize, tools_count: out.tools_list && out.tools_list.count, assertions: out.assertions, failure: out.failure, stderr_len: out.stderr.length, rows: log.map(x => ({ tool: x.tool, ok: x.ok, isError: x.isError, error: x.error && x.error.message, text_head: x.text.slice(0, 1200) })) };
  console.log(JSON.stringify(summary, null, 2));
  child.stdin.end();
  setTimeout(() => { try { child.kill(); } catch (e) {} process.exit(out.failure || Object.values(out.assertions).some(v => !v) ? 1 : 0); }, 500);
})();
