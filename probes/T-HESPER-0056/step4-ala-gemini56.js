const H = require('./door56.js');
H.doorList('C:/Users/ala/.gemini', 'list-alagemini', 'ala-gemini');
H.doorList('C:/Users/ala/.gemini/antigravity-cli', 'list-alagemini-cli', 'ala-gemini');
H.doorList('C:/Users/ala/.gemini/config', 'list-alagemini-config', 'ala-gemini');
H.doorRead('C:/Users/ala/.gemini/antigravity-cli/settings.json', 'read-agy-cli-settings', 'ala-gemini');
H.doorRead('C:/Users/ala/.gemini/config/config.json', 'read-agy-ide-config', 'ala-gemini');
H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'read-agy-mcp-config', 'ala-gemini');
H.doorRead('C:/Users/ala/.gemini/antigravity-cli/mcp_config.json', 'read-agy-cli-mcp-config', 'ala-gemini');
