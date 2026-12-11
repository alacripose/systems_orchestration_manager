/* probe
{
  "name": "source_act_runner_text_file",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to keep the runner's source selftest plan complete with the new text_file field?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/runner.rs",
    "start_line": 501,
    "end_line": 501,
    "text": "        text: \"replacement\".into(),\n        text_file: String::new(),",
    "expect_digest": "blake3:5997478ac8e5219f47b1ffba531614a4228a0b1c06bff8c70815fd47b6cee903",
    "receipt": "projects/cua_clientside_control/reports/source-runner-text-file.json"
  }
}
*/
