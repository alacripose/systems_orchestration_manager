/* probe
{
  "name": "source_act_page_verdict_lock",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to restore the pointer-lock verdict field in page.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 442,
    "end_line": 442,
    "text": "        never_asked_for_pointer_lock: never_asked,\n        no_window: receipt.windows_visible == 0,",
    "expect_digest": "blake3:85f8309ea1621cad0459811c423a1d9f035d0cde25f6690647e0ea6615789025",
    "receipt": "projects/cua_clientside_control/reports/source-page-verdict-lock.json"
  }
}
*/
