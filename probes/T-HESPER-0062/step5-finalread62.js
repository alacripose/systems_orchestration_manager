const H = require('./door62.js');
const live = 'C:/Users/ala/.gemini/config/mcp_config.json';
H.doorRead(live, 'live-read-final62', 'ala-gemini');
H.doorList('C:/Users/ala/.gemini/config', 'live-config-dir-final-list62', 'ala-gemini');
H.runScript(H.lane + '/free-space62.py', 'free-space-62-close', 'systems_orchestration_manager');
H.doorRead('F:/Documents/civilians/contracts/development_contract.md', 'contract62', 'civilians');
H.doorRead('C:/Users/ala/Documents/shploingus-clean/AGENT-language.md', 'language62', 'shploingus-clean');
H.doorRead('F:/Documents/systems_orchestration_manager/AGENTS.md', 'agents62', 'systems_orchestration_manager');
