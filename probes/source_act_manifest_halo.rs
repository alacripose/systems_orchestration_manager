/* probe
{
  "name": "source_act_manifest_halo",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to add the halo policy to manifest.rs from the kept payload?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/manifest.rs",
    "start_line": 1,
    "end_line": 212,
    "text_file": "probes/manifest-halo.body",
    "expect_digest": "blake3:f7632e4d153dcff7a7a87275ee3e77ddb926a52d9ce6b94331487386bba90fad",
    "receipt": "projects/cua_clientside_control/reports/source-manifest-halo.json"
  }
}
*/
