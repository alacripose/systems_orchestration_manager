/* probe
{
  "name": "source_act_halo_taskbar_top",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to place the exposed-point scan at the top edge of the taskbar?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 305,
    "end_line": 305,
    "text": "            let mut y = height - 40;",
    "expect_digest": "blake3:3627e8eac9b77de974e7a853468563f1ecd1d8eec3e269de237072112d994877",
    "receipt": "projects/cua_clientside_control/reports/source-halo-taskbar-top.json"
  }
}
*/
