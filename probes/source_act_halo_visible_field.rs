/* probe
{
  "name": "source_act_halo_visible_field",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to record whether the halo surface is visible?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 37,
    "end_line": 37,
    "text": "    pub taskbar_absent: bool,\n    pub visible: bool,",
    "expect_digest": "blake3:c893038e9ce46a02b5f31ae16dd760d6ed5ec2d1cf961990ed6be1e3beb7d592",
    "receipt": "projects/cua_clientside_control/reports/source-halo-visible-field.json"
  }
}
*/
