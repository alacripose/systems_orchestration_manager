//! The named warm route: one managed headless browser process across acts, one fresh browser context
//! per act. Only this route keeps its profile, and it lives inside the Wick life worktree.
//! One command cleans it:
//!   orchestration-devkit/target/release/cua-gater.exe warm-clean --root F:/Documents/systems_orchestration_manager --profile lives/wick/T-BUFFY-0045/projects/cua_clientside_control/framework/target/page-profiles/warm
/* probe
{
  "name": "page_act_warm",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the clientside control to drive projects/cua_clientside_control/pages/page-act.html through the named warm page route?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 12, "sequence": 41 },
  "page": {
    "url": "lives/wick/T-BUFFY-0045/projects/cua_clientside_control/pages/page-act.html",
    "moves": 12,
    "frames": 12,
    "sequence": 41,
    "viewport": [1280, 720],
    "selected_at": 6,
    "settle_ms": 90,
    "warm_profile": true,
    "profile_path": "lives/wick/T-BUFFY-0045/projects/cua_clientside_control/framework/target/page-profiles/warm",
    "receipt": "lives/wick/T-BUFFY-0045/projects/cua_clientside_control/reports/page-act-warm.json"
  }
}
*/
