/* probe
{
  "name": "source_act_main_halo_mod",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to declare the halo module in main.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/main.rs",
    "start_line": 8,
    "end_line": 8,
    "text": "mod cursor;\nmod halo;",
    "expect_digest": "blake3:fc0f43fe8592beed6c75a6ef04c59985a672f92c071e1c8c8fd2b26b9a01c428",
    "receipt": "projects/cua_clientside_control/reports/source-main-halo-mod.json"
  }
}
*/
