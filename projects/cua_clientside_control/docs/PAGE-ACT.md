# The page act

**Act name:** `page`
**Probe file:** `probes/page_act.rs`
**Receipt:** `projects/cua_clientside_control/reports/page-act.json`
**A/B probe:** `probes/page_ab.rs`, kept as a refused historical declaration; receipt `projects/cua_clientside_control/reports/page-ab.json`

## What it does

`cua-gater probe --root <office> --probe page_act --ticket CLIENTSIDE-2` launches the system Edge or Chrome
headless, drives `projects/cua_clientside_control/pages/page-act.html` over the DevTools protocol on
`127.0.0.1`. And reports the page's own pointer as the halo through `cursor::Cursor::place`.

The act never calls `requestPointerLock`. The page has a click-to-lock door, and the act does not click it.
Nothing the act does calls `SendInput` or `SetCursorPos`, so the owner's pointer cannot be moved by the act.

## Headless only, for every run

`page::headless_only` refuses any plan with `headed`, `on_screen` or `click_lock` **before** the manifest and
**before** a process exists, with `window-refused`. `launch_args` adds `--headless=new` unconditionally and has no
window-position argument, even if a malformed caller reaches it. The old A/B declaration,
`probes/page_ab.rs`, is kept and is now refused:

```
refused window-refused headed, on-screen, click-lock requested; every run is headless and no visible window may exist
```

While the browser is alive, the act counts the visible and total top-level windows owned by the browser process
tree (`CreateToolhelp32Snapshot` for the tree, `EnumWindows`/`IsWindowVisible` for the windows). `windows_visible`
must be 0 or the act refuses with `window-refused` after writing the receipt. It then ends the whole tree with
`taskkill /T /F`, not just the launcher, and removes the profile directory; `process_tree_ended` and
`profile_removed` are in the receipt.

The four constraints are `manifest::Act::check`, unchanged and in the same order:

| constraint | refusal | probe that fires it |
|---|---|---|
| user-guided permission prompt | `permission-prompt-absent` | `probes/page_act_no_prompt.rs` |
| separate cursor that does not change focus | `focus-stolen` | `probes/page_act_focus_stolen.rs` |
| no non-streamed format | `non-streamed-format` | `probes/page_act_not_streamed.rs` |
| signed start/end deadline | `probe-stale` | `probes/page_act_stale.rs` |
| no window, no on-screen window, no pointer lock | `window-refused` | `probes/page_ab.rs` |

Each refusal is returned before the browser starts.

## The accepted clean run

The run the owner accepted, before the window check was added: headless, `all_held: true`.

| measurement | value |
|---|---|
| frames | 58 received, sequence 41..98, strictly increasing |
| moves | 12 `Input.dispatchMouseEvent` calls, 12 page pointer samples |
| halo | page pointer equals halo for all 12 moves; 24 bands; selected at move 6 |
| `GetClipCursor` before / during / after | `0,0,1920,1080` for every sample |
| real pointer before / after | `1154,1060` / `1154,1060` |
| foreground before / after | `1185260` / `1185260` |
| input-window hook | 0 events, 0 injected, 0 moved |
| launch-window hook | 116 events, 0 injected, 99 moved (the owner at the machine) |
| page asked for lock | false |
| page pointer locked | false |

The input window is the click (A/B only) and the moves. The launch window is the browser's start and close; it is
reported separately so the owner's own mouse activity during startup is not attributed to the act.

## The window-check rerun

`projects/cua_clientside_control/reports/page-act.json` is now a rerun under owner activity. The window proof held:

| measurement | value |
|---|---|
| `windows_visible` | 0 |
| `windows_total` | 9 hidden helper windows owned by the browser tree |
| `process_tree_ended` | true |
| `profile_removed` | true |
| `no_window` | true |
| `frames_received` | 52, strict sequence |
| `GetClipCursor` before / during / after | `0,0,1920,1080`; `clip_constant` and `clip_full_screen` true |
| real pointer before / after | `1619,465` / `1314,412` |
| input-window hook | 140 events, 0 injected, 131 moved (the owner at the machine) |
| `all_held` | false, only on `real_pointer_equal` |

A second window-check run before this one also had `windows_visible: 0`, tree ended and profile removed, with
212 owner events and 0 injected. The pointer moved in both reruns because the owner was using the mouse; the
hook saw **0 injected events**, so the act did not move it. The accepted run above is the one with the owner idle
and `all_held: true`.

## The A/B

`projects/cua_clientside_control/reports/page-ab.json`, headed, on screen at `40,40`, with a click:

| measurement | value |
|---|---|
| `GetClipCursor` before | `0,0,1920,1080` |
| `GetClipCursor` after the click | `57,125,687,475` (the locked window's client area) |
| `GetClipCursor` during moves | `57,125,687,475` then `0,0,1920,1080` (the lock is lost after three moves) |
| real pointer before / after | `771,517` / `1065,267` |
| pointer restored to | `771,517` |
| pointer lock held after the click | true |
| input-window hook | 215 events, 0 injected, 211 moved |

The old way clips the pointer to a box and moves it. The new act keeps the full screen and sees no mouse event.
The earlier `probes/cursor-watch` A/B measured the same symptom on the served Civilians page: 15 jumps over
100 px headed against 2 headless, with a clip box of `27,95,1297,805`. This receipt is history: the A/B probe is
now refused with `window-refused` and no headed run may be repeated.

## What is still missing

- The control does not draw the permission prompt. The probe declares it (`prompt_shown`) and the receipt says
  `prompt_drawn_by_control: false`.
- The halo is the control's cursor state (position, reason, bands). This act does not open a visible overlay
  window; the contour surface that would paint it is a separate piece.
- The browser is the system Edge/Chrome through DevTools, not the family CUA driver.
- The A/B loses the pointer lock after three moves, which is recorded in `clip_during`. The clip box and the
  pointer move are still measured.
