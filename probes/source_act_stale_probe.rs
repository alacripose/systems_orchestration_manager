//! Probe: the source act refuses a stale probe, as the page act does.
//!
//! The deadline ended at 2000 ms. The file is not read and no receipt is written.
/* probe
{
  "name": "source_act_stale_probe",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to replace line 3 under a deadline that has already passed?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "started_ms": 1000, "expires_ms": 2000 },
  "source": {
    "path": "projects/cua_clientside_control/pages/source-fixture.rs",
    "start_line": 3,
    "end_line": 3,
    "text": "pub const SOURCE_ACT_FIXTURE: &str = \"this must not be written\";",
    "expect_digest": "blake3:a170cf6ddc5a83631d24baca0a2eb892117013f1ec7226c0038c9aa4d2667a68",
    "receipt": "projects/cua_clientside_control/reports/source-act-stale-probe.json"
  }
}
*/
