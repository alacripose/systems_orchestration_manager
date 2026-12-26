const fs = require('fs');
const cp = require('child_process');
const path = require('path');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0053';
const exe = lane + '/build/kiroku.exe';
const env = Object.assign({}, process.env, {
  KIROKU_DATA_DIR: lane + '/data', TMP: lane + '/intermediate', TEMP: lane + '/intermediate', TMPDIR: lane + '/intermediate',
  KIROKU_NO_UPDATE_CHECK: '1', HOME: lane + '/home', USERPROFILE: lane + '/home',
  LOCALAPPDATA: lane + '/home/AppData/Local', APPDATA: lane + '/home/AppData/Roaming'
});
const child = cp.spawn(exe, ['mcp', '--data-dir', lane + '/data', '--standalone'], { cwd: lane, env, stdio: ['pipe', 'pipe', 'pipe'] });
let buf = '', lines = [], err = '';
const pending = new Map();
child.stderr.on('data', d => { err += d.toString(); });
child.stdout.on('data', d => {
  buf += d.toString();
  let idx;
  while ((idx = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, idx).trim();
    buf = buf.slice(idx + 1);
    if (!line) continue;
    lines.push(line);
    try { const msg = JSON.parse(line); if (msg.id != null && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); } } catch (e) {}
  }
});
function send(obj, waitId) {
  child.stdin.write(JSON.stringify(obj) + '\n');
  if (waitId == null) return Promise.resolve();
  return new Promise((resolve, reject) => { pending.set(waitId, resolve); setTimeout(() => reject(new Error('timeout waiting ' + waitId)), 20000); });
}
(async () => {
  try {
    const init = await send({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'hesper-trial', version: '1' } } }, 1);
    await send({ jsonrpc: '2.0', method: 'notifications/initialized' });
    const tools = await send({ jsonrpc: '2.0', id: 2, method: 'tools/list', params: {} }, 2);
    fs.writeFileSync(lane + '/mcp-init.json', JSON.stringify(init, null, 2));
    fs.writeFileSync(lane + '/mcp-tools.json', JSON.stringify(tools, null, 2));
    console.log('init server', JSON.stringify(init.result && init.result.serverInfo));
    const list = (tools.result && tools.result.tools) || [];
    console.log('tools', list.length, list.map(t => t.name).join(','));
    const rec = list.find(t => t.name === 'kiroku_record');
    console.log('record schema', JSON.stringify(rec && rec.inputSchema).slice(0, 1800));
    const boot = list.find(t => t.name === 'kiroku_boot');
    console.log('boot schema', JSON.stringify(boot && boot.inputSchema).slice(0, 800));
    const search = list.find(t => t.name === 'kiroku_search');
    console.log('search schema', JSON.stringify(search && search.inputSchema).slice(0, 800));
  } catch (e) {
    console.error('ERR', e.message, err.slice(0, 1000));
  } finally {
    child.stdin.end();
    setTimeout(() => { try { child.kill(); } catch (e) {} process.exit(0); }, 500);
  }
})();
