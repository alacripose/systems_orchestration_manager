/* probe
{
  "name": "source_act_runner_halo",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add the halo check and the halo declaration to runner.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/runner.rs",
    "start_line": 1,
    "end_line": 562,
    "text_file": "probes/runner-halo.body",
    "expect_digest": "blake3:96a04beb32dc3a480cdbbb4e9696d94e5899699c46cd6a33ff0fd8d64a92a84e",
    "receipt": "projects/cua_clientside_control/reports/source-runner-halo.json"
  }
}
*/
