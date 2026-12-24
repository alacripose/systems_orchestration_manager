# The list is browsable, and one function was serving two views

**State:** `held`.

    LIST STEPPED: highlight 0 -> 1, nothing loaded
    BUTTON CLICK WORKED: "0a1a91b5..." -> "swf4.swf" (wrapped backwards, as asked)
    test result: ok. 14 passed

## The fault

`step_file` is what `n`, `p`, `<<` and `>>` all call. It ended in `show_reel(next)` unconditionally, and `show_reel` **loads
the file**. So in the list view — the stub view whose entire purpose is choosing a file — every keypress opened a movie and
left the list. The list could not be browsed at all.

It also made the bar text added earlier this session (`click a row, or n / p then enter`) false, because `enter` could never
be reached: `n` had already opened something.

## The fix

The two views mean different things by "next". And now say so:

    if self.stage.is_none() {
        self.at = next;                       // move the highlight, load nothing
        self.status = format!("{name}  {} of {}  enter to open", ...);
        return;
    }
    self.show_reel(next);                     // with a movie open, stepping loads the next reel

## The mistake I made fixing it, which the tests caught

The first version of that edit **deleted `show_reel(next)` entirely** — the insertion went in at the wrong line and replaced
it. The click tests failed immediately:

    clicking `<<` at (110, 15) did not wrap to the last reel: still on "0a1a91b5..."
    test result: FAILED. 12 passed; 2 failed

Both the button test and the menu-item test caught it, because both assert a reel actually changed. That is the value of the
tests being about observable state rather than about code paths: a function losing its last statement is invisible in review
and instant in a test.

## Why focus mattered in the test

`cx.simulate_keystrokes` sends a key that reaches a handler only through the **active dispatch node**. And gpui panics at
`active_node_id().unwrap()` when nothing holds focus (`key_dispatch.rs:594`). The real window focuses the player on open via
`window.focus(&handle)` (`window.rs:1386`); a test window does not. The test now does what `run` does, which is also the
honest shape: it exercises the same focus path the shipped window uses rather than a bypass.
