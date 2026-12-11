/* probe
{
  "name": "source_act_page_phase",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add the phase timings and cut the fixed sleeps in page.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 1,
    "end_line": 1876,
    "text_file": "probes/page-phase.body",
    "expect_digest": "blake3:55742f518cf9d913c362f7d8b378726c09e6b2706a67eaea84ffdc6bfade6329",
    "receipt": "projects/cua_clientside_control/reports/source-page-phase.json"
  }
}
*/
