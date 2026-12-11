/* probe
{
  "name": "source_act_page_surface_shot",
  "ticket": "CLIENTSIDE-2",
  "prompt": "Allow the source act to capture the halo surface's own pixels in page.rs?",
  "prompt_shown": true,
  "focus": false,
  "deadline": { "ttl_ms": 600000 },
  "source": {
    "path": "projects/cua_clientside_control/framework/src/page.rs",
    "start_line": 673,
    "end_line": 673,
    "text": "    halo_surface.screenshot_surface(&screenshot)?;",
    "expect_digest": "blake3:ee24dfbf777f5e6d36076e7ff0fc3bef27fd175369730abe91c9972d7b9f2548",
    "receipt": "projects/cua_clientside_control/reports/source-page-surface-shot.json"
  }
}
*/
