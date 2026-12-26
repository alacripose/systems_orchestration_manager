const fs = require('fs');
const cp = require('child_process');
const H = require('./door63.js');
const lane = H.lane;
const before = JSON.parse(fs.readFileSync(lane + '/data-live-after-stop163.json', 'utf8'));
const after = JSON.parse(fs.readFileSync(lane + '/data-live-after-stop263.json', 'utf8'));
const restart = JSON.parse(fs.readFileSync(lane + '/mcp-live63-restart.json', 'utf8'));
const map = (j) => Object.fromEntries(j.files.map(f => [f.rel, { bytes: f.bytes, sha256: f.sha256 }]));
const b = map(before), a = map(after);
const all = Array.from(new Set([...Object.keys(b), ...Object.keys(a)])).sort();
const rows = all.map(rel => ({ rel, before: b[rel] || null, after: a[rel] || null, equal: !!b[rel] && !!a[rel] && b[rel].sha256 === a[rel].sha256 && b[rel].bytes === a[rel].bytes }));
const changed = rows.filter(r => !r.equal);
const locks = after.lock_files || [];
const out = {
  before_restart_snapshot: { source: 'probes/T-HESPER-0063/data-live-after-stop163.json', stop_receipt: 'probes/T-HESPER-0063/stop63-stop1.json', checked_at_utc: before.checked_at_utc, total_bytes: before.total_bytes, file_count: before.file_count, files: b },
  after_restart_snapshot: { source: 'probes/T-HESPER-0063/data-live-after-stop263.json', stop_receipt: 'probes/T-HESPER-0063/stop63-stop2.json', checked_at_utc: after.checked_at_utc, total_bytes: after.total_bytes, file_count: after.file_count, files: a },
  all_files_equal: changed.length === 0,
  changed_files: changed,
  rows,
  fresh_start_readback: { assertions: restart.assertions, initialize: restart.initialize, tools_count: restart.tools_list && restart.tools_list.count, searches: restart.parsed_searches ? Object.fromEntries(Object.entries(restart.parsed_searches).map(([k, v]) => [k, { caller_agent: v.caller_agent, query: v.query, count: v.count, hits: (v.hits || []).map(h => ({ item_id: h.item_id, author_agent: h.author_agent, snippet: h.snippet, title: h.title })) }])) : null },
  lock_files_after_stop2: locks,
  lock_content_files_after_stop2: after.lock_content_files,
  note: 'Snapshots are taken after clean sentinel stops so SQLite is closed. Restart searches returned both notes with same episode ids and voice isolation; changed_files lists any data-file differences, if any.'
};
fs.writeFileSync(lane + '/restart-survival63.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify({ before_total: before.total_bytes, after_total: after.total_bytes, file_count: before.file_count + '/' + after.file_count, all_files_equal: out.all_files_equal, changed_files: changed.map(x => x.rel), locks: locks.map(l => ({ rel: l.rel, bytes: l.bytes, has_content: l.has_content, readable: l.readable })), lock_content: after.lock_content_files, readback_assertions: restart.assertions }, null, 2));
if (!Object.values(restart.assertions).every(Boolean) || after.lock_content_files.length) process.exit(1);
