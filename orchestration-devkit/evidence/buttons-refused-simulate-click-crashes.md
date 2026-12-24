# The buttons: a real test now exists, and it found a crash instead of a click

**State:** `refused`. `simulate_click` in gpui's own test harness **crashes the process** with
`STATUS_ACCESS_VIOLATION` (0xc0000005) on the first click. The player's bar buttons remain unverified by measurement, and the
reason is now specific rather than a guess.

## What was tried, in order, and what each attempt proved

| attempt | outcome |
|---|---|
| Posted `WM_LBUTTONDOWN`/`WM_LBUTTONUP` to the window | no effect |
| Posted a `WM_KEYDOWN` of `N` | **worked** — the player moved from `157c7a71` to `2bb0165d`. So message posting reaches gpui. |
| Real `mouse_event` clicks after `SetCursorPos` | no effect; and `GetWindowRect` was used where `ClientToScreen` was needed, so the first clicks landed in the **title bar** |
| Inline C# `Add-Type` for the interop | **failed to compile**, so the loop threw on every call and reported "no change" for clicks that were never sent |
| `SetForegroundWindow` | returned **False** — the DSH GUI owns the foreground; `AttachThreadInput` + `BringWindowToTop` do not override it from a background process |
| `gpui::TestAppContext` + `VisualTestContext::simulate_click` | **crashes** — `STATUS_ACCESS_VIOLATION` |

Four faults in the instrument before the fifth attempt reached the actual question. Each one produced a reading that looked
like a verdict about the player and was a verdict about the harness. That pattern has now appeared often enough in this
project to be worth naming as the standing hazard: **a measurement that cannot be true is a fault in the instrument.**

## What IS verified

| check | how |
|---|---|
| `act` implements every action name any surface dispatches | test, passing |
| every implemented action has a button | test, passing |
| a surface dispatching an unknown name fails the build's test | proved by injecting `typo_action` → `FAILED` |
| a div with `on_click` registers a hitbox | read from gpui: `should_insert_hitbox` → `!self.click_listeners.is_empty()` (`elements/div.rs:1706`) |
| a click fires only when the hitbox `is_hovered` at mouse-up | read from gpui: `elements/div.rs:2221` |
| keys reach the window and change state | **measured** through the platform |
| a click reaches a button | **NOT MEASURED** — every instrument either could not deliver a click or crashed delivering one |

## The crash, precisely

    cargo test --release --bin swf-player    (one window, one simulate_click at x=25, y=15)
    process didn't exit successfully: swf_player-....exe
    (exit code: 0xc0000005, STATUS_ACCESS_VIOLATION)

With the click removed the same test runs and reports its ordinary failure.

So the crash is `simulate_click`, not the window, not the state construction, not the file corpus.

Reduced to **one** click on **one** window, and it still crashes;

opening 39 windows in one test crashed for a second reason and that was fixed first (test windows are real platform windows).

This is a fault in gpui 0.2.2's test harness, not in the player. It is also not something to route around by inventing a
sixth instrument: four have already been invented and each produced a false reading.

## What would settle it

**One click with the owner's mouse on `>>` in a running window.**

It costs a second and answers what this session could not answer in two hours.

`PLAY.cmd` opens the player on the corpus;

the bar's `>>` button is the third control.

If that click does nothing, the fault is in gpui's hit-testing for this window. And the next instrument is to read the window's own hitbox table with `InspectorElementId` rather than to guess at another way to synthesise a click.

## Files

  * `orchestration-devkit/src/player_click_tests.rs` — the test that crashes, kept because it is the closest the session
    came to a real click and it records the exact failure
  * `orchestration-devkit/probes/drive_player_buttons.ps1` — the platform-driving probe, which names which of the four
    instrument faults it hit
  * `orchestration-devkit/Cargo.toml` — `gpui` with `features = ["test-support"]`, which is what makes
    `TestAppContext` exist at all. Enable it on the **main** dependency: a `[dev-dependencies]` entry does not turn the
    feature on for a bin target's own tests, and the first attempt failed with `no method named simulate_click` because of it.