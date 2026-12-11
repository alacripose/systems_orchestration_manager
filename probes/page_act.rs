//! Probe: drive `pages/page-act.html` through the page act and require the run's own measurements.
//!
//! This file is the kept declaration. The JSON between `/* probe` and `*/` is what `runner::load_probe` reads;
//! `cua-gater probe --probe page_act` performs it. Nothing in this file is executed, so a worker names a probe
//! and never opens a file or a browser itself.
//!
//! What the receipt must show, or the run is refused:
//!
//!   - frames arrive through `manifest::Stream`, with the sequence given here (41, 42, ...);
//!   - the page's own pointer is the halo, placed with `cursor::Cursor::place`;
//!   - the real pointer is equal before and after;
//!   - `GetClipCursor` is the full screen for the whole run;
//!   - the page never asked for the pointer lock;
//!   - the foreground window did not change;
//!   - the low-level hook saw no injected event and no move.
/* probe
{
  "name": "page_act",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the clientside control to drive projects/cua_clientside_control/pages/page-act.html through a headless browser?",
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
    "receipt": "projects/cua_clientside_control/reports/page-act.json"
  }
}
*/
