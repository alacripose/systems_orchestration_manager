/* probe
{
  "name": "source_act_halo_gaps",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to write the endpoint, desktop-capture and exposed-point changes into halo.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 1,
    "end_line": 748,
    "text_file": "probes/halo-gaps.body",
    "expect_digest": "blake3:06df7ffda53dff126ac5472a6b748f8e37c1a91ff7e63bd6be0a4e51b7d8969a",
    "receipt": "projects/cua_clientside_control/reports/source-halo-gaps.json"
  }
}
*/
