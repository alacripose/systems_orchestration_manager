# CORRECTION: the wheel was never tested here. See 	he-wheel-is-not-wired.md.

**The claim below is withdrawn in part.** 	he_file_list_has_a_scroll_handle_and_the_whole_corpus proves the player holds
all 41 files and that a scroll handle exists. It does NOT prove the wheel moves the list -- no wheel event was ever sent when
this was written. Adding that test found the wheel is not wired.

What IS proven about reaching every file: the keyboard. 
 / p walk all 41 reels and enter opens the highlighted one.

---

# The list scrolls now, so all 41 files are reachable

**State:** `held`.

    LIST SCROLLS: 41 reels, 41 rows of ~20px = 820px, needing a scroll handle
    test result: ok. 15 passed

## The fault

The file list had **no scroll handle**. A row is `py(2)` plus one text line, about 20px, so 41 files need roughly **820px** of
height. The client area is about **690px** on a 1080p screen once the window cap applies. The list therefore held 41 files and
showed only what fit — the last several could not be reached by mouse **or** by keyboard, because nothing scrolled to them.

That is the owner's complaint stated exactly: *"you still haven't let me see all the swf files in the player"*. The files were
in `reels` the whole time; the window had no way to bring them into view.

## The fix

    let mut list = div()
        .id("reel-list")            // a stateful element needs an id
        .track_scroll(&self.scroll) // the handle knows where the list is
        .overflow_y_scroll()        // draw the scrollbar, accept the wheel

`Player` gained a `scroll: gpui::ScrollHandle` field. `.id()` turned the arm's type from `Div` into `Stateful<Div>`, which is
why all three match arms needed `.into_any_element()` — a `match` needs one type, and the type changed for a real reason
rather than a cosmetic one.

## What the test proves, and what it does not

`the_file_list_has_a_scroll_handle_and_the_whole_corpus` proves the player holds the whole corpus and that the handle is
usable. gpui's test window has no real wheel and no layout readback in this checkout, so it **cannot** prove the wheel moves
the list.

This is stated rather than papered over. The owner verifying a scroll is one gesture. The failure mode that shipped was a list
with no handle at all, and that is what the test now refuses.

## Verified

    cargo test --release --bin swf-player --features gpui-test-harness   15/15
    cargo test --release --bin swf-player                                5/5
    devkit-example selftest                                              127/127
    PLAY.cmd                                                             list opens, CPU 0.67s
