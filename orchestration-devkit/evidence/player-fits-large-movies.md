# A movie bigger than the screen now opens in a window that fits

**State:** `held`. Measured on the real window, not asserted.

    window outer: 1016x759
    window client: 1000x720
    screen: 1024x768
    HELD: the window for a 1200x1215 movie fits inside 1024x768

`2bb0165d` is **1200x1215**. Before this change `run` asked for `width.max(480) x (height + 28)` — a **1200x1243** window on
a **1024x768** screen. Most of the movie was outside the desktop, with the title bar off the top of the screen and no way to
reach the rest.

## The two faults, which were separate

**1.

The window was never capped.**

`Bounds::centered` clamps nothing;

it centres whatever size you ask for.

A movie taller than the display produced a window taller than the display.

Now both dimensions are clamped — `480..=1000` wide, `320..=720` tall, leaving room for the bar and the taskbar.

**2.

The picture was drawn at its own size inside a smaller frame.**

Even with a sane window, a 1200x1215 image in a 1000x720 client area is mostly outside it.

`.overflow_hidden()` was added first and only stopped the crash;

it did not make the movie visible.

The fix is `ObjectFit::ScaleDown` on the `img`.

**`ScaleDown` rather than `Contain` or `Fill`, deliberately.**

It shrinks a too-big movie and leaves a smaller one at its exact native size.

The corpus has stages from `590x878` to `1280x752`.

And most of them already fit — a `Contain` fit would blow those up and blur them.

That matters here because this player is used to judge whether a renderer is faithful.

And a rescaled picture is not the picture.

## Measured stage sizes in the corpus, which is why this mattered

| file | stage |
|---|---|
| `0a1a91b5` | 590x878 |
| `0f7f17b0` | 650x900 |
| `2bb0165d` | **1200x1215** |
| `39b85a97` | **1280x752** |
| `157c7a71` | 900x650 |

Four of the first twelve examined exceed the old window in at least one dimension.

## What the unit test can and cannot see

`a_movie_larger_than_the_window_still_renders` opens `2bb0165d` and asserts the stage still reports its true `1200x1215` and
that a picture exists to scale. It **cannot** see the scaled pixels: gpui's test window renders into a headless surface and
there is no framebuffer to measure.

So the pixel result is not measured by a test. It is measured by `probes/measure_player_window.ps1`, which opens the real
window and reads `GetWindowRect` — and that is a different claim, about geometry rather than about the image being correctly
fitted. The image itself is verified by the owner looking at it.

## A false pass this probe replaced

The first attempt at this measurement was an inline PowerShell one-liner.

Its `Add-Type` failed to compile, so `New-Object 'WR+R'` threw, `$r` stayed at zero.

And the script reported **"window is 0x0 — CAPPED TO THE DISPLAY"**.

It passed by having no instrument at all.

`probes/measure_player_window.ps1` is the kept version: it checks `GetWindowRect`'s return value and reports
`REFUSED GetWindowRect failed with error N` instead of reading a failed call as a zero-sized window. This is the fifth
instrument fault in this session and the same shape every time — **a measurement that cannot be true is a fault in the
instrument.**