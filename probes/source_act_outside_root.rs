//! Probe: the source act refuses a path outside the office root before it opens anything.
/* probe
{
  "name": "source_act_outside_root",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to write outside the office root? This must be refused.",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "F:/Documents/source-act-outside.rs",
    "start_line": 1,
    "end_line": 1,
    "text": "// outside the office root",
    "expect_digest": "blake3:0000000000000000000000000000000000000000000000000000000000000000",
    "receipt": "projects/cua_clientside_control/reports/source-act-outside.json"
  }
}
*/
