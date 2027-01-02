//! Probe: the missing-page live refusal for the door's page route. The page path does not exist, so the
//! route must refuse with `page-act-failed` before any browser starts.
/* probe
{
  "name": "page_act_missing",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the clientside control to drive a missing page through a headless browser?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 12, "sequence": 41 },
  "page": {
    "url": "projects/cua_clientside_control/pages/missing-page.html",
    "moves": 12,
    "frames": 12,
    "sequence": 41,
    "viewport": [1280, 720],
    "selected_at": 6,
    "settle_ms": 90,
    "receipt": "projects/cua_clientside_control/reports/page-act-missing.json"
  }
}
*/
