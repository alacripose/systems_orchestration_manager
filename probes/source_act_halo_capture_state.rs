/* probe
{
  "name": "source_act_halo_capture_state",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to record the surface state at the moment of the desktop capture in halo.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 1,
    "end_line": 827,
    "text_file": "probes/halo-capture.body",
    "expect_digest": "blake3:13bea882ac1c92474bbfa716a58944151ecc003af69b4f65f320fb9979d45a6b",
    "receipt": "projects/cua_clientside_control/reports/source-halo-capture-state.json"
  }
}
*/
