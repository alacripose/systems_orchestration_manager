/* probe
{
  "name": "source_act_result_halo",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add the halo-surface refusal to result.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/result.rs",
    "start_line": 1,
    "end_line": 312,
    "text_file": "probes/result-halo.body",
    "expect_digest": "blake3:ba28e13b22857a0221236dd06a551feb1df32db0620f33bf882e556f30b5caa9",
    "receipt": "projects/cua_clientside_control/reports/source-result-halo.json"
  }
}
*/
