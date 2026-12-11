/* probe
{
  "name": "source_act_page_idle",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add the page idle-wait field and cut the page-load settle in page.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 1,
    "end_line": 1903,
    "text_file": "probes/page-phase.body",
    "expect_digest": "blake3:79b6ebbd503674843fa0ffe23deecbc03d924594bddd23627cc3b3aea54617b4",
    "receipt": "projects/cua_clientside_control/reports/source-page-idle.json"
  }
}
*/
