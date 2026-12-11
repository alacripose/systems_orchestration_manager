/* probe
{
  "name": "source_act_fix_duplicate_close",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to delete the duplicated elapsed_ms and closing brace in source.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 278,
    "end_line": 279,
    "text": "",
    "expect_digest": "blake3:5d3f3cdc181347e68d4c72df1fed1477a26019a7cd0d8df3dfaad8765e73a6fc",
    "receipt": "projects/cua_clientside_control/reports/source-fix-duplicate-close.json"
  }
}
*/
