/* probe
{
  "name": "source_act_halo_visible_empty",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to initialise the halo receipt's visible field to false?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 58,
    "end_line": 58,
    "text": "            taskbar_absent: false,\n            visible: false,",
    "expect_digest": "blake3:2a880fcc6c72c8de118067e833615cf6cdec69e4960cd32d70243c5ba8f49ed7",
    "receipt": "projects/cua_clientside_control/reports/source-halo-visible-empty.json"
  }
}
*/
