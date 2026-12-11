//! Probe: a halo request that would make the surface focusable, clickable or taskbar-visible is refused.
/* probe
{
  "name": "halo_surface_refused",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow a halo that can take focus, receive a click and appear in the taskbar? This must be refused.",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "halo": { "focusable": true, "clickable": true, "taskbar": true },
  "stream": { "frames": 2, "sequence": 1 },
  "page": {
    "url": "projects/cua_clientside_control/pages/page-act.html",
    "moves": 2,
    "frames": 2,
    "sequence": 1,
    "viewport": [640, 360],
    "settle_ms": 30,
    "receipt": "projects/cua_clientside_control/reports/halo-surface-refused.json"
  }
}
*/
