//! Historical probe: the old A/B, kept so it can never run again.
//!
//! It declares a headed, on-screen window and a click on the page's canvas. The page act refuses all three with
//! `window-refused` before any process starts. The recorded receipt `reports/page-ab.json` stays as the history
//! of the old way; this declaration must never be run headed.
/* probe
{
  "name": "page_ab",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the A/B to drive the page the old way, headed with a click, and move the pointer for a few seconds?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "stream": { "frames": 8, "sequence": 80 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 8,
    "frames": 8,
    "sequence": 80,
    "headed": true,
    "on_screen": true,
    "click_lock": true,
    "viewport": [640, 360],
    "selected_at": 3,
    "settle_ms": 120,
    "receipt": "projects/cua_clientside_control/reports/page-ab.json"
  }
}
*/
