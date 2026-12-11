/* probe
{
  "name": "source_act_page_verdict_gap",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to initialise the endpoint class in the page verdict?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 442,
    "end_line": 442,
    "text": "        halo_painted: false,\n        endpoint_class: String::new(),",
    "expect_digest": "blake3:5f80af319060140dbcca0338fb5c07354ae5dc42bcc873544beeb8235c049364",
    "receipt": "projects/cua_clientside_control/reports/source-page-verdict-gap.json"
  }
}
*/
