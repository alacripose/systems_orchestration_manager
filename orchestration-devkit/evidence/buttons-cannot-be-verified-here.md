# The buttons cannot be verified from here, and the instrument is why

**State:** `refused`. The bar's buttons may work. This session could not prove it either way, and this note records the
instrument's limit rather than dressing it as a verdict about the player.

## What was built and never clicked

The owner, verbatim:

> *"fantastic it's awesome that you added buttons to the ui that you didn't test"*

Correct. Six buttons and a context menu were added in one pass and none was clicked. That is the fault this note answers,
and the answer is not "they work" — it is "here is exactly how far verification got".

## What IS verified

| check | result |
|---|---|
| `act` implements every action name a surface dispatches | **test, 5/5 pass** |
| every implemented action has a button, so none is key-only | **test, 5/5 pass** |
| a button dispatching an unknown name fails the test | **proved by injecting `typo_action`** → `FAILED` |
| a div with `on_click` gets a hitbox | **read from gpui source**: `should_insert_hitbox` returns true on `!self.click_listeners.is_empty()` (`div.rs:1706`) |
| a click fires only when the hitbox `is_hovered` at mouse-up | **read from gpui source**: `div.rs:2221` — otherwise `pending_mouse_down.take()` discards it |
| keys reach the window | **measured** — a posted `WM_KEYDOWN` of `N` moved the player from `157c7a71` to `2bb0165d` |
| a real mouse click reaches a button | **NOT MEASURED** |

## Why the mouse could not be driven

Three faults in the harness were found and fixed, and the fourth is a wall:

1. **Clicking the title bar.** `GetWindowRect` includes the caption, so `origin + (x, 15)` was 15px into the *title bar*, not
   the file bar. Fixed with `ClientToScreen`, which reports the client origin at (510, 213) — a 31px caption.
2. **`Add-Type` never compiled.** Several inline C# blocks failed to parse in a PowerShell one-liner, so the loop ran with no
   `Mouse` type, threw on every call, and reported "no change" for clicks that were **never sent**. A measurement that cannot
   be true is a fault in the instrument, and this was it twice.
3. **Hover was never built.** gpui fires a click only when `hitbox.is_hovered(window)` is true at mouse-**up**
   (`div.rs:2221`). Teleporting the cursor onto a button and clicking leaves the hit test stale, so a correctly delivered
   click is discarded. The probe now moves away and back to populate hover.
4. **The window cannot be focused.** `SetForegroundWindow` returns `False` — the DSH GUI owns the foreground — and
   `AttachThreadInput` + `BringWindowToTop` do not override it from a background process. A click sent to an unfocused
   window goes somewhere else, and the probe reports `REFUSED` for a reason that says nothing about the player.

The probe is kept at `orchestration-devkit/probes/drive_player_buttons.ps1`. It reports `HELD` when a bar click changes the
file and `REFUSED` otherwise, and it names which of the four faults above it hit.

## Why this is a refusal and not a failure of the player

The two facts that decide whether a button works are both read out of gpui's own source: the element registers a hitbox, and
the click path requires hover. Nothing in the wiring looks wrong. But "looks wrong to me" is what produced six unclicked
buttons in the first place, so it is not a verdict.

**The instrument that settles it is the owner's mouse.** One click on `>>` in a running window answers in a second what this
session could not answer in an hour.

## The launcher, which is also relevant

`projects/swf-cell-runtime/PLAY.cmd` opens the player on `input\` with no argument, or on a dragged file. Its first version
was broken — `REM` does not protect a line beginning with `=`, so the decorated comment banners executed as commands and the
script printed `'DOUBLE-CLICK' is not recognized`. Fixed and re-tested; the banner lines are gone.
