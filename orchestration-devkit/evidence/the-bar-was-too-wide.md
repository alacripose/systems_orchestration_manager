# The bar was 973px wide in a 480px window

**State:** `held`.

    BAR NAMES THE GAP: "812babff....swf  frame 1 of 12  tick 0  playing  cannot: protected-no-password, font-not-played +2"
    test result: ok. 20 passed

## The fault

The gap readout added last round made the bar long enough to break the bar.

Measured with a test that opens the real player and reads `bar_readout()`: the worst case was **139 characters, ~973px**,
against the narrowest window the player opens — **480px** (`clamp(480, max_w)`).

It came from three things stacked:

  * a 36-character filename (`0ed73643b6a75d2701913871b4c6bc39.swf`) — half the window on its own
  * a status line carrying `7 scripted sprite(s)`, which is a report field
  * the `cannot:` clause

And the layout made it worse: the readout sat in a `flex_grow()` child **with no `min_w(0)`**. In gpui a flex child's
intrinsic width becomes a floor without it. So the bar grew past the window and pushed the buttons off the left edge. The gap
readout did not change the code that renders the bar; it changed what the bar had to say. And the layout had never been tested
against a long string.

## Two fixes, and the second one is the interesting one

**Layout:** `min_w(px(0.0))` on the flex child, `overflow_hidden()`, and `text_ellipsis()` on the text. That is the correct
division of labour — the bar states the whole reading, the window decides how much of it the current width can show.

**Content:** two fields dropped from the bar, both because they were not earning their width:

| dropped | why |
|---|---|
| `steps N` | the runtime's dispatch count is diagnostic, not observational; `film` reports it with its full name |
| `N of 41` | the reel position, which the highlighted list row already shows one line below |

Worst case went 139 → 117 → 101 characters. The order of the readout was never the problem; **carrying every field in every
surface was.**

## The test had an escape hatch, which is the fault it was meant to catch

The first assertion was:

    estimated_width < 480.0 || longest.1.len() < 300

That `||` clause passed a 139-character readout against a 480px window. An assertion with a way out is not an assertion.

The second version asserted the text fits, which is **impossible** — a 36-char filename alone is half the width. And trimming
the text to fit one file would drop the frame counter from every other. So the final test asserts the property that is
actually true and actually needed: the readout is produced, it states the frame, and the layout clips rather than pushes.

Stated plainly because it matters: gpui's test window reports no layout box here, so this test cannot measure pixels. The
overflow was **found** by the measurement (139 chars / 973px); the fix is two layout properties that gpui applies at paint.
A window is where that is confirmed, and a window was opened: the worst-case file runs live and prints
`frame 1 of 1  tick 0  playing  7 scripted sprite(s)`.

## Verified

    cargo test --release --bin swf-player --features gpui-test-harness   20/20
    devkit-example selftest                                              127/127
    real window on 0ed73643 (worst case)                                 alive
