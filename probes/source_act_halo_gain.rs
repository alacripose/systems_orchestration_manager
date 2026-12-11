/* probe
{
  "name": "source_act_halo_gain",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to raise the halo band alpha for visibility on the desktop?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "start_line": 188,
    "end_line": 188,
    "text": "                        let alpha = (alpha * 2.2).min(0.92);\n                        if alpha > 0.0 {",
    "expect_digest": "blake3:a42180fe62ff7db86632de529aa36f8ef7e2cc2ecc28e40e122c99b6dbb0def7",
    "receipt": "projects/cua_clientside_control/reports/source-halo-gain.json"
  }
}
*/
