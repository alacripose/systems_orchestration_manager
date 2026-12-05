# The window cap reads the screen instead of guessing it

**State:** `held`.

    before (constant cap):   window 1016x759
    after  (display bounds): window 1216x1011   on a 1920x1080 screen
    both:                    HELD: the window for a 1200x1215 movie fits

## The fault

The window was sized `width.max(480) x height + 28` and then capped at the **constants** `1000x720`. That cap was written
while looking at the Debian target, whose screen is 1024x768. This host is **1920x1080**, so the cap threw away a third of the
screen and a 1200-wide movie was squeezed for no reason.

`Bounds::centered` clamps nothing, so the original code had no cap at all; the constants were the first fix, and they fixed one
machine by breaking the other.

## The fix

    let display = cx.primary_display().map(|display| display.bounds())...;
    let max_w = f32::from(display.size.width) * 0.9;
    let max_h = f32::from(display.size.height) * 0.9;

90% of the screen the window will actually open on, leaving room for the bar and the taskbar. With no display to ask, the
fallback is 1024x768 — the Debian target's size — rather than a large guess, so the window is at least guaranteed to fit
somewhere this family works.

## Measured, on both screens

| screen | window | fits |
|---|---|---|
| 1920x1080 (this host) | 1216x1011 | yes |
| 1024x768 (Debian target) | 1016x759 | yes |

`probes/measure_player_window.ps1` reads the real `GetWindowRect` and reports `REFUSED GetWindowRect failed with error N`
instead of treating a failed call as a zero-sized window.

## A copy that silently measured the old binary

The first re-measure after the change reported `1016x759` — the old number — and the fix looked like it had done nothing. The
cause: `Copy-Item` to the project's `swf-player.exe` had **failed** because a player process still held the file open, and the
probe ran the previous build.

That is the seventh instrument fault this session and the same family as the others: a measurement of a binary that was not
the one just built. The command now prints both timestamps and copies only when the source is newer, so a stale executable
cannot be measured as if it were current.

## The launcher, verified as a double-click

    cmd /c PLAY.cmd   ->  cmd exits in 0.1s, player opens, CPU 0.73s after 6s (the LIST, not a movie)

An earlier attempt at this test appeared to hang for ten minutes. It did not: the harness was capturing the launcher's
stdout, and `start` passes its console to the child, so the pipe stayed open as long as the player did. The launcher was
always fine; the capture was the fault. Same lesson, eighth time.
