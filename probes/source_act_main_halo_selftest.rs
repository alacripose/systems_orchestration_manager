/* probe
{
  "name": "source_act_main_halo_selftest",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to include the halo selftest in main.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/main.rs",
    "start_line": 35,
    "end_line": 35,
    "text": "                .chain(cursor::selftest())\n                .chain(halo::selftest())",
    "expect_digest": "blake3:fd05bd17df01b8e9f774b08115c208a67b5ce40fc10634c748014377f03db914",
    "receipt": "projects/cua_clientside_control/reports/source-main-halo-selftest.json"
  }
}
*/
