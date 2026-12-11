/* probe
{
  "name": "source_act_halo_click",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to deliver the click test to the window under the halo, not to the halo?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 1,
    "end_line": 759,
    "text_file": "probes/halo-surface-3.body",
    "expect_digest": "blake3:88f35896e026ad7dae914299c047617cbdf2e54c6a273cff5b5ad6cd965cc53d",
    "receipt": "projects/cua_clientside_control/reports/source-halo-click.json"
  }
}
*/
