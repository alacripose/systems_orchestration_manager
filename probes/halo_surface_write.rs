//! Probe: create the halo surface module through the door.
//!
//! A new file has no prior digest, so the source act's guard cannot apply to its first creation. The write act
//! writes the kept body and returns the BLAKE3 digest of what it wrote. Every later change to `halo.rs` goes
//! through the source act with that digest.
/* probe
{
  "name": "halo_surface_write",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the write act to create the painted halo surface module?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "write": {
    "path": "projects/cua_clientside_control/framework/src/halo.rs",
    "body_file": "probes/halo-surface.body"
  }
}
*/
