const H = require('./door56.js');
const paths = [
  ['C:/Users/ala', 'list-home'],
  ['C:/Users/ala/.claude.json', 'list-claudejson'],
  ['C:/Users/ala/.claude', 'list-claude'],
  ['C:/Users/ala/.codex', 'list-codex'],
  ['C:/Users/ala/.codex/config.toml', 'list-codex-config'],
  ['C:/Users/ala/.grok', 'list-grok'],
  ['C:/Users/ala/.grok/config.toml', 'list-grok-config'],
  ['C:/Users/ala/.config/opencode', 'list-opencode'],
  ['C:/Users/ala/.gemini', 'list-gemini'],
  ['C:/Users/ala/.gemini/antigravity-cli/settings.json', 'list-agy-settings'],
  ['C:/Users/ala/.cursor', 'list-cursor'],
  ['C:/Users/ala/.omp', 'list-omp'],
  ['C:/Users/ala/.pi', 'list-pi'],
  ['C:/Users/ala/.hermes', 'list-hermes'],
  ['C:/Users/ala/.hermes/config.yaml', 'list-hermes-config'],
  ['C:/Users/ala/AppData/Roaming', 'list-appdata-roaming']
];
for (const [p, n] of paths) H.doorList(p, n, 'systems_orchestration_manager');
