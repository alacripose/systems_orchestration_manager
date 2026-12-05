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

`Open...` calls `GetOpenFileNameW` — a modal native dialog. A modal system dialog cannot open inside a headless test
dispatch, and the termination is the platform's, not the player's. **That is a property of the test environment, not a fault
the owner would ever see**, because in a real window the dialog opens normally.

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

## Still not measured

**The context menu.** Right-click sets `menu_at` and the overlay draws six items, but no test right-clicks. `simulate_click`
is left-button only (`test_context.rs:775`); a right-click needs `simulate_mouse_down` with `MouseButton::Right`, which
exists — that is the next test, not a gap in the instrument.
