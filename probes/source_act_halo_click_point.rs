/* probe
{
  "name": "source_act_halo_click_point",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to pass a fresh point to the second click hit test?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 379,
    "end_line": 379,
    "text": "            let after = native::WindowFromPoint(native::HaloPoint { x, y });",
    "expect_digest": "blake3:51ae8c4164b35f1f55fa3ef7e54f8adfb801fe94d9c44975116294fe22741cdb",
    "receipt": "projects/cua_clientside_control/reports/source-halo-click-point.json"
  }
}
*/
