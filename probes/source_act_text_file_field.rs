/* probe
{
  "name": "source_act_text_file_field",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add a text_file field so a large replacement can be read from a kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/source.rs",
    "start_line": 41,
    "end_line": 41,
    "text": "    pub text: String,\n    /// Replacement text read from this file, inside the root. When set, it wins over `text`.\n    #[serde(default)]\n    pub text_file: String,",
    "expect_digest": "blake3:2780d52ad3ce817bf94d6a7929c5c1e2fb11dd15f2ec5b4c35b96694257b8704",
    "receipt": "projects/cua_clientside_control/reports/source-text-file-field.json"
  }
}
*/
