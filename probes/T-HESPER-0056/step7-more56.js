const fs = require('fs');
const H = require('./door56.js');
const T = H.T56('ala-gemini');
for (const [p, n] of [
  ['C:/Users/ala/.gemini/config/mcp_config.json', 'hash-agy-mcp-config'],
  ['C:/Users/ala/.gemini/config/config.json', 'hash-agy-ide-config'],
  ['C:/Users/ala/.gemini/config/projects/outside-of-project.json', 'hash-agy-outside']
]) {
  const r = H.runDoor(['hash', '--path', p, '--ticket', T]);
  H.save(r, n);
}
H.doorRead('tickets/T-HESPER-0055.md', 'read-t56-t55-ticket', 'systems_orchestration_manager');
H.doorRead('probes/T-HESPER-0055/read-corpus-mjs.json', 'read-t56-corpus-receipt', 'systems_orchestration_manager');
H.doorRead('probes/T-HESPER-0055/oracle-wrap.py', 'read-t56-oracle-wrap', 'systems_orchestration_manager');
