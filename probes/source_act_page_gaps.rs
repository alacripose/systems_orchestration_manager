/* probe
{
  "name": "source_act_page_gaps",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to write the endpoint classification and the two screenshots into page.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 1,
    "end_line": 1842,
    "text_file": "probes/page-gaps.body",
    "expect_digest": "blake3:b96f8cdb684475c64905fc3f7a01d730a4342a3e91033adee416734dbb6cdbec",
    "receipt": "projects/cua_clientside_control/reports/source-page-gaps.json"
  }
}
*/
