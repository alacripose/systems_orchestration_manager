//! Probe: the accepted source write, through the same door as every other act.
//!
//! The whole-file digest below is the fixture as the editor wrote it. The source act checks it, replaces line 3,
//! reads the file back, and writes `reports/source-act.json` with the new digest. A second run of this probe is
//! refused with `source-digest-mismatch`, because the file has already changed: the guard is not a formality.
/* probe
{
  "name": "source_act_write",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to replace line 3 of projects/cua_clientside_control/pages/source-fixture.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/pages/source-fixture.rs",
    "start_line": 3,
    "end_line": 3,
    "text": "pub const SOURCE_ACT_FIXTURE: &str = \"written-through-cua-gater\";",
    "expect_digest": "blake3:a170cf6ddc5a83631d24baca0a2eb892117013f1ec7226c0038c9aa4d2667a68",
    "receipt": "projects/cua_clientside_control/reports/source-act.json"
  }
}
*/
