# The page act

**Act name:** `page`
**Probe files:** `probes/page_act.rs`, `probes/page_act_missing.rs` and `probes/page_act_warm.rs`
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
- A cold browser opens a blank page first.
- The cold route prewarms the fixture once in a disposable fresh context.
- Readiness waits for the parsed document and the page tracker, not the load event.
- The stream starts after the moves, so input avoids JPEG encoding contention.
- The work removes the fixed per-move settle wait because each snapshot already reads the page pointer.
- The frame wait blocks on the next DevTools message instead of polling.
- The fixture caches its grid tile and starts painting on the first move.

The gate still requires the halo samples, the frame sequence and the `undisturbed` endpoint class.

## Fixture and prose note

The fixture changed as its own step. The note overlay stays off because the prose gate rejected it. The timing report records the fixture change.

## Timing spread

Thirty fresh certified runs keep the same page, probe and checks. The report lives under `projects/cua_clientside_control/reports/spread-study/`.

The slow tail tracks browser frame waiting in prewarm and in the act. Host busy cores, launch and close do not drive it.

A person usually waits three point seven to four point five seconds. The worst run took about five point zero seconds.

## Door page act limits

The door bounds `act_ms` at three thousand milliseconds. The goal is eight of ten runs under that bound.

The door bounds `launch_ms` at one thousand two hundred milliseconds. It bounds `close_ms` at nine hundred milliseconds.

The door judges the launch and close bounds on the median of ten runs. The certified route meets the act target on every run.

The spread report gives the range a person should expect. A usual run takes three point seven to four point five seconds. The worst run takes about five point zero seconds.

## Certified route cold prewarm

The certified `page_act` route still runs one cold browser per act. It still ends the browser tree and removes the profile after each act.

The browser opens a blank page first. The route probes that fresh blank context. It then loads the fixture to first paint and keeps that page for the measured act.

The act ends the browser tree and removes the profile after each run. The receipt records the prewarm time in `prewarm_ms` and its parts in `prewarm_parts`.

That time sits inside `elapsed_ms` and outside `act_ms`. The route keeps every safety check and the same launch and close bounds.

The receipt also carries a `load` block beside each run. The block records logical cores, busy cores, busy percent and the top processes by CPU. It covers a short window before the act starts.

## Warm route page act warm

The door route `cua --act page --probe page_act_warm` runs beside `page_act`. The door never selects it by default. It is the only route that may keep a browser profile.

The route class keeps one managed headless browser process across acts. Each act opens a fresh browser context and a new page target. The route then closes that target and disposes that context.

One process stays warm while page state, cookies and storage stay separate for each act. The receipt records `profile_kept: true`, `browser_reused`, `profile_path` and `fresh_context`. It also records `context_probe`, `browser_context_id`, `profile_lock_state`, `stale_lock_cleared` and `browser_processes`.

The profile lives inside the Wick life worktree under `lives/wick/`. It never lives in a home folder.

One command cleans the warm browser and its profile:

```
orchestration-devkit/target/release/cua-gater.exe warm-clean --root F:/Documents/systems_orchestration_manager --profile lives/wick/T-BUFFY-0045/projects/cua_clientside_control/framework/target/page-profiles/warm
```

Before every act the route checks the profile lock. A live browser that holds the profile makes the route refuse with `warm-profile-refused` before any launch. The route never lets Edge hand off to a live browser.

A dead process can leave a stale lock or port file. The route clears that file. The route then launches its own browser and records `stale_lock_cleared: true`.

The route keeps these bounds and checks. Every run keeps `act_ms` under three thousand milliseconds. The total median stays under two thousand five hundred milliseconds.

Every run keeps `all_held: true` and the `undisturbed` endpoint class. Every run also keeps twelve halo samples and twelve strictly ordered frames. Every run shows zero visible windows and one managed browser root process.

A cold launch prewarms the page in a disposable fresh context. The route disposes that context before the measured act.

The receipt records the prewarm time in `prewarm_ms`. The first act avoids the Edge first-run page cost.

The missing-page refusal still returns before any browser starts. The certified `page_act` route keeps its cold profile removal and its process-tree end.

## Readiness change

The fixture sets `window.__cua.ready` at the end of its own script and `window.__cua.painted` after the first frame. Readiness waits for the first painted frame. The fixture no longer draws text and starts painting at load.

## First paint floor

The cold prewarm waits for the first painted frame. The report records a mode and setting check on that wait. The current route already uses new headless, and the window check refuses headed plans before launch.

No compositor setting kept a place in the route. The frame-rate limit switch failed to lower the paint wait. So did the TreesInViz switch and the CDP begin-frame request.

The table and run receipts live under `projects/cua_clientside_control/reports/first-paint-floor/`.

## Known gaps

The control does not draw the permission prompt. The probe declares it and the receipt says `prompt_drawn_by_control: false`.

The halo is the control cursor state. This act does not open a visible overlay window.

The browser is the system Edge or Chrome over DevTools, not the family CUA driver.

The old A/B loses the pointer lock after three moves. The receipt records that history in `clip_during`.
