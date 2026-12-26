const fs = require('fs');
const lane = 'F:/Documents/systems_orchestration_manager/probes/T-HESPER-0063';
const log = JSON.parse(fs.readFileSync(lane + '/mcp-live63-first.json', 'utf8'));
const tokens = { hesper: 'live-hesper-amber-063', marlowe: 'live-marlowe-cobalt-063' };
const phrases = { hesper: 'amber feather waits beside the quiet door', marlowe: 'cobalt lantern burns by the west window' };
const searches = log.log.filter(x => x.tool === 'kiroku_search').map(x => {
  let p = null; try { p = JSON.parse(x.text); } catch (e) {}
  return { ok: x.ok, query: x.args.query, caller: x.args.agent_id, count: p && p.count, hits: p && p.hits ? p.hits.map(h => ({ item_id: h.item_id, author_agent: h.author_agent, snippet: h.snippet, title: h.title, visibility: h.metadata && h.metadata.visibility })) : null };
});
const find = (caller, query) => searches.find(s => s.caller === caller && s.query === query);
const sHH = find('hesper', tokens.hesper), sHM = find('hesper', tokens.marlowe), sMH = find('marlowe', tokens.hesper), sMM = find('marlowe', tokens.marlowe);
const own = (s, tok, phrase, author) => !!s && s.count === 1 && s.hits.length === 1 && s.hits[0].author_agent === author && s.hits[0].snippet.includes(tok) && s.hits[0].snippet.includes(phrase);
const none = (s) => !!s && s.count === 0 && Array.isArray(s.hits) && s.hits.length === 0;
const records = log.log.filter(x => x.tool === 'kiroku_record').map(x => { let p = null; try { p = JSON.parse(x.text); } catch (e) {} return { ok: x.ok, author: x.args.author_agent, title: x.args.title, narrative: x.args.narrative, episode_id: p && p.episode_id, recorded: p && p.recorded, visibility: p && p.episode && p.episode.visibility }; });
const out = {
  mode: 'first',
  tokens,
  records,
  searches: { hesper_searches_hesper: sHH, hesper_searches_marlowe: sHM, marlowe_searches_hesper: sMH, marlowe_searches_marlowe: sMM },
  assertions: {
    register_ok: log.log.filter(x => x.tool === 'kiroku_agents').every(x => x.ok),
    record_ok: records.length === 2 && records.every(r => r.ok && r.recorded && r.visibility === 'private'),
    hesper_readback_own: own(sHH, tokens.hesper, phrases.hesper, 'hesper'),
    hesper_search_other_absent: none(sHM),
    marlowe_readback_own: own(sMM, tokens.marlowe, phrases.marlowe, 'marlowe'),
    marlowe_search_other_absent: none(sMH),
    each_voice_only_own: own(sHH, tokens.hesper, phrases.hesper, 'hesper') && none(sHM) && own(sMM, tokens.marlowe, phrases.marlowe, 'marlowe') && none(sMH),
    text_shown_hesper: sHH && sHH.hits[0] && sHH.hits[0].snippet,
    text_shown_marlowe: sMM && sMM.hits[0] && sMM.hits[0].snippet
  },
  note_on_prior_assertion_bug: 'The first harness exit was 1 because its raw-text assertion searched the whole JSON response, which includes the query string of a zero-hit search. Correct isolation is count=0 and hits=[] as recorded here.',
  launch_shape: log.launch_shape,
  initialize: log.initialize,
  tools_list: log.tools_list,
  started_utc: log.started_utc,
  finished_utc: log.finished_utc,
  stderr: log.stderr
};
out.pass = Object.entries(out.assertions).filter(([k]) => !k.startsWith('text_shown')).every(([, v]) => v === true);
fs.writeFileSync(lane + '/voice-isolation63.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify({ pass: out.pass, assertions: out.assertions, records: records.map(r => ({ author: r.author, episode_id: r.episode_id, recorded: r.recorded })), counts: { hh: sHH && sHH.count, hm: sHM && sHM.count, mh: sMH && sMH.count, mm: sMM && sMM.count } }, null, 2));
if (!out.pass) process.exit(1);
