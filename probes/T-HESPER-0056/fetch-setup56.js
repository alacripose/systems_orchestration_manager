const fs = require('fs');
(async () => {
  const url = 'https://raw.githubusercontent.com/GBMilady/kiroku/v1.4.12/rust/src/setup.rs';
  const res = await fetch(url);
  const text = await res.text();
  fs.writeFileSync('setup-src.txt', text);
  console.log('status', res.status, 'bytes', text.length);
  const lines = text.split('\n');
  const pats = [/mcp_config\.json/i, /antigravity/i, /mcpServers/i, /install_mcp/i, /config\.json/i, /settings\.json/i, /http.*4771/i, /KIROKU_AGENT_ID/i];
  const hits = [];
  lines.forEach((l, i) => { if (pats.some(p => p.test(l))) hits.push(i + 1); });
  const keep = new Set();
  for (const h of hits) for (let k = h - 3; k <= h + 6; k++) if (k >= 1 && k <= lines.length) keep.add(k);
  let prev = 0;
  for (const k of [...keep].sort((a, b) => a - b)) {
    if (k > prev + 1) console.log('...');
    console.log(k + ': ' + lines[k - 1]);
    prev = k;
  }
})();
