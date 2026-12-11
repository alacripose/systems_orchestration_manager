/* probe
{
  "name": "source_act_page_selftest_idle",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to initialise the idle-wait field in the page selftest plan?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 1824,
    "end_line": 1824,
    "text": "        settle_ms: 10,\n        idle_wait_ms: 2000,",
    "expect_digest": "blake3:f6e253cc4a092cd8f7e7c2f2cf40f195337b456ba57cfc6f00db17392836d253",
    "receipt": "projects/cua_clientside_control/reports/source-page-selftest-idle.json"
  }
}
*/
