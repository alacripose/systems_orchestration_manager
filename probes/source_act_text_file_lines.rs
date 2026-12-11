/* probe
{
  "name": "source_act_text_file_lines",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to count the resolved replacement text's lines?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 254,
    "end_line": 254,
    "text": "    let replacement_lines = replacement_text.lines().count();",
    "expect_digest": "blake3:54f9daf08c7ff11a6a7cd8be12ae12931d6b5e063e11e539226e9a3b4efaf75b",
    "receipt": "projects/cua_clientside_control/reports/source-text-file-lines.json"
  }
}
*/
