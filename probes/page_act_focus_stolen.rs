//! Probe: a page act whose target takes focus. `focus-stolen` must fire before the browser starts.
/* probe
{
  "name": "page_act_focus_stolen",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the control to take focus for this page act?",
  "prompt_shown": true,
  "focus": true,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 12, "sequence": 1 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 2,
    "frames": 2,
    "sequence": 1,
    "receipt": "projects/cua_clientside_control/reports/page-act-focus-stolen.json"
  }
}
*/
