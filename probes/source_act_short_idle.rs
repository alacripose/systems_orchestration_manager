/* probe
{
  "name": "source_act_short_idle",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to set the short page probe's idle wait to zero?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "probes/page_act_short.rs",
    "start_line": 18,
    "end_line": 18,
    "text": "    \"settle_ms\": 10,\n    \"idle_wait_ms\": 0,",
    "expect_digest": "blake3:f97fe5cde5dbc70f99b4dc5f100c0a80b162b85b2cf5387a1977971a83cfb95c",
    "receipt": "projects/cua_clientside_control/reports/source-short-idle.json"
  }
}
*/
