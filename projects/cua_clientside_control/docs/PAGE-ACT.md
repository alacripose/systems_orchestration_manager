# The page act

**Act name:** `page`
**Probe files:** `probes/page_act.rs` and `probes/page_act_missing.rs`
**Receipt:** `projects/cua_clientside_control/reports/page-act.json`

## What the act does

The door route `cua --act page` runs the page act. The default probe is `page_act`.

The route accepts only the named probes `page_act` and `page_act_missing`. Any other probe name returns `cua-page-probe-refused`.

The act launches the system Edge or Chrome in headless mode. It drives `projects/cua_clientside_control/pages/page-act.html` over the DevTools protocol on the loopback interface. It reports the page pointer as the halo through `cursor::Cursor::place`.

The act never calls `requestPointerLock`. The page has a click-to-lock door. The act leaves that door untouched.

Nothing in the act calls `SendInput` or `SetCursorPos`. The act cannot move the owner pointer.

## Headless only

`page::headless_only` refuses any plan with `headed`, `on_screen` or `click_lock`. The refusal name is `window-refused`. The check runs before the manifest and before any process starts.

`launch_args` adds `--headless=new` for every run. It has no window position argument. The old A/B declaration `probes/page_ab.rs` stays in the tree and the route refuses it.

The act counts visible and total top-level windows owned by the browser process tree. The visible count must stay at zero. A non-zero count refuses with `window-refused` after the receipt write.

The act ends the whole tree with `taskkill /T /F`. It removes the profile directory. The receipt records `process_tree_ended` and `profile_removed`.

## Constraints and refusals

The four constraints are `manifest::Act::check`. They run in the same order.

| constraint | refusal | probe |
|---|---|---|
| user-guided permission prompt | `permission-prompt-absent` | `page_act_no_prompt` |
| separate cursor that does not change focus | `focus-stolen` | `page_act_focus_stolen` |
| no non-streamed format | `non-streamed-format` | `page_act_not_streamed` |
| signed start and end deadline | `probe-stale` | `page_act_stale` |
| no window, no on-screen window, no pointer lock | `window-refused` | `page_ab` |

Each refusal returns before the browser starts.

The missing probe `page_act_missing` names a page path that does not exist. The route refuses it with `page-act-failed`. The refusal happens before any browser starts.

## Measured clean run

The accepted run holds `all_held: true`. It keeps zero visible windows. It ends the process tree and removes the profile.

| measurement | value |
|---|---|
| frames | streamed sequence from `41`, strictly increasing |
| moves | twelve `Input.dispatchMouseEvent` calls with twelve page pointer samples |
| halo | page pointer equals halo for every move, with selection at move six |
| `GetClipCursor` | full screen at every sample |
| real pointer | unchanged before and after |
| foreground | unchanged before and after |
| input-window hook | zero events, zero injected, zero moved |
| page asked for lock | false |
| page pointer locked | false |

The input window covers the moves. The launch window covers browser start and close. The receipt reports those windows apart.

## Door route and timing work

The door route keeps the office-root receipt path and the door bound. It accepts only the named probe list and records a row in `logs/records/cua-page-rows.jsonl`.

The receipt records per-move timings, per-frame reads, act parts, launch parts and close parts. The work removed costs one change at a time:

- Software raster and `--no-sandbox` cut launch and move stalls.
- The browser opens the page as its first URL.
- Readiness waits for the parsed document and the page tracker, not the load event.
- The stream starts after the moves, so input avoids JPEG encoding contention.
- The work removes the fixed per-move settle wait because each snapshot already reads the page pointer.
- The frame wait blocks on the next DevTools message instead of polling.
- The fixture caches its grid tile and starts painting on the first move.

The gate still requires the halo samples, the frame sequence and the `undisturbed` endpoint class.

## Fixture and prose note

The fixture changed as its own step. The note overlay stays off because the prose gate rejected it. The timing report records the fixture change.

## Timing spread

Five repeat runs keep the same page, probe and checks. The report is `projects/cua_clientside_control/reports/page-act-timing-spread.json`.

Page readiness varies most and moves total time most. Launch varies less and stays almost entirely in the wait for the DevTools target. Close varies with process-tree teardown and disk pressure.

## Door page act limits

The door bounds `act_ms` at three thousand milliseconds. The goal is eight of ten runs under that bound.

The door bounds `launch_ms` at one thousand two hundred milliseconds. It bounds `close_ms` at nine hundred milliseconds.

The door judges the launch and close bounds on the median of ten runs. The act target is not yet met.

## Warm profile probe

`probes/page_act_warm.rs` is a probe only. It stays out of the named door route.

The warm probe keeps one profile across runs. It reports `profile_removed: false` and `process_tree_ended: true`. It keeps zero visible windows and the `undisturbed` class.

## Readiness change

The fixture sets `window.__cua.ready` at the end of its own script and `window.__cua.painted` after the first frame. Readiness waits for the first painted frame. The fixture no longer draws text and starts painting at load.

## Known gaps

The control does not draw the permission prompt. The probe declares it and the receipt says `prompt_drawn_by_control: false`.

The halo is the control cursor state. This act does not open a visible overlay window.

The browser is the system Edge or Chrome over DevTools, not the family CUA driver.

The old A/B loses the pointer lock after three moves. The receipt records that history in `clip_during`.
