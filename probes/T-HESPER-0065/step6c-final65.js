const H = require('./door65.js');
const fs = require('fs');
const live = H.doorRead('C:/Users/ala/.gemini/config/mcp_config.json', 'live-config65-after', 'ala-gemini');
console.log('live after', live.held, live.bytes, live.digest);
const cfg = H.doorRead('lives/hesper/tools/kiroku/data-live/config.toml', 'data-live-config65-final', 'systems_orchestration_manager');
console.log('config final', cfg.held, cfg.bytes, cfg.digest);
const list = H.doorList('lives/hesper/tools/kiroku/data-live', 'list-data-live65-final', 'systems_orchestration_manager');
console.log('data list final', list.held, list.count, list.digest);
