//! Probe: a page act with no permission prompt. `permission-prompt-absent` must fire before the browser starts.
/* probe
{
  "name": "page_act_no_prompt",
  "ticket": "CLIENTSIDE-1",
  "prompt": "",
  "prompt_shown": false,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 12, "sequence": 1 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 2,
    "frames": 2,
    "sequence": 1,
    "receipt": "projects/cua_clientside_control/reports/page-act-no-prompt.json"
  }
}
*/
