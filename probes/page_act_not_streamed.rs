//! Probe: a page act that offers one still frame. `non-streamed-format` must fire before the browser starts.
/* probe
{
  "name": "page_act_not_streamed",
  "ticket": "CLIENTSIDE-3",
  "prompt": "Allow the control to show one still frame?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 1, "sequence": 0 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 1,
    "frames": 1,
    "sequence": 0,
    "receipt": "projects/cua_clientside_control/reports/page-act-not-streamed.json"
  }
}
*/
