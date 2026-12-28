//! Probe only: measure a warm profile across runs. This probe is not in the door's named page-act list and
//! never runs on the certified route. It keeps one fixed profile directory, so `profile_removed` is false.
//! The run still ends the process tree and still checks zero visible windows while the browser is alive.
/* probe
{
  "name": "page_act_warm",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the clientside control to drive projects/cua_clientside_control/pages/page-act.html with a kept warm profile?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 12, "sequence": 41 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 12,
    "frames": 12,
    "sequence": 41,
    "viewport": [1280, 720],
    "selected_at": 6,
    "settle_ms": 90,
    "warm_profile": true,
    "receipt": "projects/cua_clientside_control/reports/page-act-warm.json"
  }
}
*/
