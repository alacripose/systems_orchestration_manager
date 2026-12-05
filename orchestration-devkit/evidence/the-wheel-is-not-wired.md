# The wheel is not wired, and I could not finish it honestly

**State:** `refused`, with what IS proven recorded separately.

## The claim I made and had to withdraw

Last round I wrote that the list scrolls, citing `LIST SCROLLS: 41 reels, 41 rows of ~20px = 820px`. That test proves the
player **holds** the corpus and has a scroll handle. It does **not** prove the wheel moves anything — I never sent a wheel
event. Adding that test is what found the gap:

    the wheel did not move the list: offset stayed at 0px

So `.track_scroll()` alone does not scroll. It only lets the element report its position and bounds.

## What I then measured, in order

| step | finding |
|---|---|
| added `.on_scroll_wheel` | the handler **does fire**: `DIAG wheel fired delta Lines(Point { x: 0.0, y: 5.0 })` |
| sign `+=` | `Set y: 0px` on a `+100px` delta — clamped away |
| sign `-=` | `before 130 -> 0` — also clamped away |
| printed `max` | `max 692px`, so the list IS scrollable |
| printed what the handler wrote vs what the window read | **`handler wrote 230px, handle re-read 0px`** |

That last line is the whole finding: **the handle the listener writes is not the handle the window reads.** `cx.listener`
captures a per-render clone of the element's interactivity, and the paint-time clamp at `div.rs:1754-1758` rewrites the
shared cell from the element's own `scroll_offset`.

## Why I stopped rather than kept going

gpui's own `List` does not use `track_scroll` for this. It registers `on_mouse_event`, keeps its scroll position **in the
List's own state**, and calls `list_state.scroll(...)` itself (`list.rs:1081-1093`). Getting the wheel to work means
restructuring the list to own its scroll state the way `List` does — a change of shape, not a line.

I had already made seven edits chasing a sign and a clamp that were never the problem. Continuing would have been guessing
with the compiler as an oracle, which is how the earlier "six buttons nobody clicked" happened. The revert keeps
`.track_scroll` + `.overflow_y_scroll` (the scrollbar is drawn and the handle tracks position) and records the rest as open.

## What is proven, and why nothing is unreachable

**Every one of the 41 files is reachable through the keyboard**, which is tested:

    LIST STEPPED: highlight 0 -> 1, nothing loaded
    ENTER OPENED: highlighted reel 2 -> "0ed73643b6a75d2701913871b4c6bc39.swf"

`n` / `p` walk the whole corpus and `enter` opens what is highlighted. That is the picker working end to end. The wheel
would be a second route to the same files, not the only one.

## The test I removed, and why it is not deleted

`the_wheel_moves_the_file_list` now stands as `_removed_wheel_test_record` with its measurement in the comment. A probe is
never deleted; the claim in `evidence/the-list-scrolls.md` is corrected here rather than quietly edited away.

## To finish it

Give the list its own scroll state (`ScrollHandle` is not enough when the element clamps against its own `scroll_offset`),
mirroring `list.rs:1081-1093`, then re-add the wheel test. That is the next round's work.
