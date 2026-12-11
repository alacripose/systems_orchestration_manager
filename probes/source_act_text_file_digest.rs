/* probe
{
  "name": "source_act_text_file_digest",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to digest the resolved replacement text in its receipt?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 271,
    "end_line": 271,
    "text": "        text_digest: digest(replacement_text.as_bytes()),",
    "expect_digest": "blake3:78e523568a4bb9ec7678614bad5a875db9aa66e88ac4474d2d6b2d4e0f62482b",
    "receipt": "projects/cua_clientside_control/reports/source-text-file-digest.json"
  }
}
*/
