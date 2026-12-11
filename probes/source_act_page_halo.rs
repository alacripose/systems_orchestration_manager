/* probe
{
  "name": "source_act_page_halo",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to write the halo painting into page.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 1,
    "end_line": 1787,
    "text_file": "probes/page-halo.body",
    "expect_digest": "blake3:48fa0eeafb344b50517b8378f0f8659183140e800ee1905a421c73e44504584b",
    "receipt": "projects/cua_clientside_control/reports/source-page-halo.json"
  }
}
*/
