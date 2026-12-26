const H = require('./door61.js');
H.runScript(H.lane + '/free-space61.py', 'free-space-61-start', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0056.md', 'ticket-0056', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0054.md', 'ticket-0054', 'systems_orchestration_manager');
H.doorRead('lives/hesper/tree/tickets/T-HESPER-0053.md', 'ticket-0053', 'systems_orchestration_manager');
H.doorList(H.root + '/lives/hesper/tools', 'list-tools', 'systems_orchestration_manager');
H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'real-mcp-config-read', 'systems_orchestration_manager');
