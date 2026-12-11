/* probe
{
  "name": "source_act_text_file_use",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to write the resolved replacement text instead of the inline text?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 231,
    "end_line": 231,
    "text": "    let updated = replace_region(&content, plan.start_line, plan.end_line, &replacement_text)",
    "expect_digest": "blake3:8f3537bfcfa90cc3e6493826f758f0156a0227fc4bafb4a7f7271740d697e22d",
    "receipt": "projects/cua_clientside_control/reports/source-text-file-use.json"
  }
}
*/
