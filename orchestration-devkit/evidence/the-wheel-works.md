# The wheel works, and the reason it did not was that I had the wrong subject

**State:** `held`.

    WHEEL MOVED THE LIST: scroll_top 0 -> 100 (positive is further down)
    test result: ok. 18 passed

This closes the refusal recorded in `the-wheel-is-not-wired.md`. And the correction in `the-list-scrolls.md` stands as
written — this round earned the claim the last one withdrew.

## What was actually wrong

Not a sign. Not a clamp. **The `ScrollHandle` was the wrong place to keep the value.**

Three attempts failed in the same way. And each looked like an arithmetic bug:

| attempt | measured | why it failed |
|---|---|---|
| `.track_scroll(&handle)` only | offset stayed `0px` | the handle only *reports*; nothing applies a delta |
| `+= delta` | `Set y: 0px` on `+100px` | a positive value is outside the handle's `-max..0` range |
| `-= delta` | `handler wrote 230px, handle re-read 0px` | the paint clamp (`div.rs:1754`) rewrites the handle's cell from the element's own `scroll_offset` |

That third line is the one that names the fault: the handler and the window were reading **different values of the same
thing**, because the handle is a reporting channel that paint owns, not state the element owns.

## The fix, from gpui's own `List`

    let new_scroll_top = (self.scroll_top(scroll_top) - delta.y).max(px(0.)).min(scroll_max);

`List` keeps the position **in its own state, as a positive pixel offset from the top of the content**, clamped to
`0..scroll_max`. The player now does the same: a `scroll_top: f32` field, positive, clamped. And the list is shifted up by
`-scroll_top` so the value is visible rather than merely stored.

The test asserts on `scroll_top` — a value the element owns. A value the element owns cannot be overwritten by a paint it
does not share. That is the difference between this test and the one that failed: the failing test asserted on the wrong
subject, and an assertion on the wrong subject cannot be fixed by a better assertion, only by moving the state.

## The three earlier failures were one mistake, three times

Each was diagnosed as arithmetic and each was a **choice of subject**. This session has paid for that confusion before — a
title bar clicked instead of a file bar, a `?` filename read from an empty path, an inline `Measure` reporting a 0x0 window.
The pattern is consistent enough to state as the rule it is: **when a measurement keeps reading zero, check that you are
measuring the thing you think you are, before checking the maths.**

## Verified

    cargo test --release --bin swf-player --features gpui-test-harness   18/18
    cargo test --release --bin swf-player                                5/5
    devkit-example selftest                                              127/127
    PLAY.cmd                                                             list opens, CPU 0.61s

Both routes to the files now work: the wheel moves `scroll_top`, and `n` / `p` + `enter` reach every reel (tested in
`the_list_is_browsable` and `enter_opens_the_highlighted_file`).
