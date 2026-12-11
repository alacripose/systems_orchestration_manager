/* probe
{
  "name": "source_act_page_verdict_fix",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to remove the duplicated halo_painted field from the page verdict?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 442,
    "end_line": 445,
    "text": "        no_window: receipt.windows_visible == 0,\n        halo_painted: false,\n        endpoint_class: String::new(),",
    "expect_digest": "blake3:c0f33fa24801959f93b58a9a5a767fe88d99d422008e8839d6e9939ba0a1d3c5",
    "receipt": "projects/cua_clientside_control/reports/source-page-verdict-fix.json"
  }
}
*/
