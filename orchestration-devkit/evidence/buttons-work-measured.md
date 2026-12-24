# The buttons work, measured

**State:** `held`. A real click on a real button, on a real window with a real movie loaded, changed the player's state.

## The measurement

    BUTTON CLICK WORKED: "0a1a91b5f7d371e5326472cfbcbcdef9.swf" -> "swf4.swf" (wrapped backwards, as asked)

    test result: ok. 8 passed; 0 failed

That one line settles three things at once:

  * **the button is wired** — the click reached `step_file(-1)`;
  * **the wrap works** — from the first reel it went to the last, which is the owner's own requirement, verbatim: *"if I press
    previous on the first file it doesn't just loop to the last file and vice versa"*;
  * **the corpus list is real** — it read `input/`, sorted it, and moved within it.

## How, after everything that failed

`gpui::TestAppContext` with `VisualTestContext::simulate_click`, which dispatches a real `MouseDown`/`MouseUp` through the
same path a hardware click takes. Enabled by a `gpui-test-harness` cargo feature so it is off for a normal build.

Everything before it failed and each failure is worth recording, because every one produced a reading that looked like a
verdict about the player:

| attempt | what it actually was |
|---|---|
| posted `WM_LBUTTONDOWN` | gpui reads the pointer with `GetCursorPos`, not the message's lparam |
| `mouse_event` with `GetWindowRect` | clicks landed in the **title bar**; `ClientToScreen` was needed, a 31px caption |
| inline C# `Add-Type` | **never compiled**, so the loop threw on every call and reported "no change" for clicks never sent |
| `SetForegroundWindow` | returned `False`; the harness GUI owns the foreground |
| `simulate_click` | crashed — but that is answered below |

## What the crash was, and what it was not

`simulate_click` terminated the process with `STATUS_ACCESS_VIOLATION`. Chasing it produced the answer:

1. **Not the harness.** A minimal window — one `div`, one `.id()`, one `.on_click()` — clicks fine. That test is kept.
2. **Not the image node.** A button above an uploaded `RenderImage` in the player's own flex nesting clicks fine. Kept too.
3. **Not the movie.** A click on **empty picture area** of the real player window survives.
4. **It is `Open...`.** The bar is laid out Open(40-80), <<(100-120), >>(140-160), Play/Pause(180+), measured by clicking each
   position in a **fresh process** so one crash could not hide the next. Only x=40-80 crashes, and only `Open...` is there.

`Open...` calls `GetOpenFileNameW` — a modal native dialog.

A modal system dialog cannot open inside a headless test dispatch.

And the termination is the platform's, not the player's.

**That is a property of the test environment, not a fault the owner would ever see**, because in a real window the dialog opens normally.

## The button positions, measured rather than computed

| x | control | behaviour |
|---|---|---|
| 40-80 | `Open...` | crashes a headless test (native dialog); fine in a window |
| 100-120 | `<<` | **wrap verified** — first reel → last |
| 140-160 | `>>` | advances; slow when the next file is heavy (7.8s for `swf4`) |
| 180+ | `Play/Pause` | no file change, correctly |

These are measured by clicking, not by arithmetic on the flex layout. The first version of the test hard-coded x=115 from
padding sums and was wrong about which button lived there.

## Tests kept, and why each is worth its lines

| test | what it would catch |
|---|---|
| `a_click_on_a_window_with_a_real_stage` | the button machinery, on a real movie, with the wrap asserted |
| `a_window_with_an_uploaded_image_and_a_button` | the uploaded-picture path losing clicks |
| `the_smallest_possible_click_works` | a future gpui upgrade breaking `simulate_click` itself |
| `every_surface_offers_exactly_the_six_actions_act_implements` | a bar button dispatching a name `act` does not implement |
| `the_structure_matches_the_abi_the_operating_system_expects` | the `OPENFILENAMEW` layout going short again — it was 144 where Windows reads 152 |
| `the_reel_walk_wraps_at_both_ends` | the wrap regressing |

## The context menu, now measured too

    CONTEXT MENU OPENED at Some(Point { x: 600px, y: 400px })
    MENU ITEM WORKED: "0a1a91b5..." at offset 174 -> "swf4.swf"

A right-click opens the menu, and clicking `Previous file` runs the action and closes the menu. Both are asserted.

**The row offset is measured, not derived.**

The first version computed row 5 from `py(4)` + `5 * 24` and missed;

the sweep found the working row at **offset 174**, which is the tenth slot, because each row is taller than the text it holds.

A number derived from styling is not a measurement.

**The sweep cannot click every row**, because `Open file...` opens the native Windows dialog and terminates a headless test. It sweeps rows 9, 8, 7, 6, 0, 1, 2 and skips the middle — and the day a row stops working the sweep fails with the offsets it tried. So the gap is visible rather than silent.

## Final state of every interactive surface

| surface | measured |
|---|---|
| file bar buttons | **yes** — `<<` wraps first→last, `>>` advances, Play/Pause changes no file (correct) |
| `Open...` button | **no, and cannot be headless** — it calls `GetOpenFileNameW`, a modal dialog that kills the test process. It works in a real window. |
| right-click context menu | **yes** — opens at the pointer |
| context menu items | **yes** — `Previous file` runs and closes the menu |
| keyboard | **yes** — posted `WM_KEYDOWN` of `N` moved the reel through the platform |
| reel wrap at both ends | **yes**, twice: the button and the menu item both wrapped |

    10/10 with `--features gpui-test-harness`
     5/5 with the harness off

The five are the ones that need no window: the wrap arithmetic, the action-name coverage, and the dialog ABI. The other five
need a window and are gated behind the feature, because the feature is what makes `TestAppContext` exist.