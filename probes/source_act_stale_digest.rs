//! Probe: the source act refuses a declared digest that is no longer the file's current digest.
//!
//! The digest below was the fixture's before the accepted write. It is now stale: the accepted write changed the
//! file. The act must return `source-digest-mismatch` with the actual digest, and must not write the file.
/* probe
{
  "name": "source_act_stale_digest",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to replace line 3 only if the digest is the one declared?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/pages/source-fixture.rs",
    "start_line": 3,
    "end_line": 3,
    "text": "pub const SOURCE_ACT_FIXTURE: &str = \"this must not be written\";",
    "expect_digest": "blake3:a170cf6ddc5a83631d24baca0a2eb892117013f1ec7226c0038c9aa4d2667a68",
    "receipt": "projects/cua_clientside_control/reports/source-act-stale.json"
  }
}
*/
