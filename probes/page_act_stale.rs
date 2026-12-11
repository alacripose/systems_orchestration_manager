//! Probe: a page act whose signed deadline has passed. `probe-stale` must fire before the browser starts.
/* probe
{
  "name": "page_act_stale",
  "ticket": "CLIENTSIDE-4",
  "prompt": "Allow the control to drive the page under an expired deadline?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "started_ms": 1000, "expires_ms": 2000, "now_ms": 9999999999 },
  "stream": { "frames": 12, "sequence": 1 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 2,
    "frames": 2,
    "sequence": 1,
    "receipt": "projects/cua_clientside_control/reports/page-act-stale.json"
  }
}
*/
