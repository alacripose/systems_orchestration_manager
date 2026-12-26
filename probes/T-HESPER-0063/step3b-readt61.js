const H = require('./door63.js');
const files = ['config61-patched.toml', 'step11-init61.js', 'step12-config61.js', 'mcp-harness61.js', 'step24-stop-autodaemon61.js', 'step22-stop61.js', 'step25-configsim61.js', 'osprobe61.py'];
for (const f of files) {
  H.doorRead(H.root + '/probes/T-HESPER-0061/' + f, 't61-' + f.replace(/[^a-zA-Z0-9]/g, '_') + '-63', 'systems_orchestration_manager');
}
