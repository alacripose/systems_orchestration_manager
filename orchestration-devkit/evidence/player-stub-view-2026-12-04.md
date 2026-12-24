# The player opens a stub view, and lists every file

The owner, twice:

> *"you still haven't let me see all the swf files in the player nor does the launcher open a stub view for loading files"*

Both were real and neither was there.

## Before

`swf-player` required a file and refused otherwise:

    let Some(path) = args.next() else {
        eprintln!("REFUSED swf-file-absent: the player needs a path to a .swf");
        std::process::exit(2);
    };

So a double-click — the most common way a person starts a player.

And what a shortcut with no argument does — produced no window and a line of usage text on a stderr nobody reads.

And `n` / `p` walked only the folder of the current file.

So `input/BTD5Dfree/Bloons TD 5 Deluxe/assets/` was a one-entry world and the nested corpus was unreachable.

## After

Three shapes, all useful:

    swf-player                 the list of every .swf it can find, ready to step through
    swf-player <folder>        the list under that folder, recursively
    swf-player <file.swf>      that movie, with the list built around it

**The stub view is a list.**

With no movie loaded the window renders every reel it found, relative to the folder the player opened on, with the current one marked `>`.

`n` / `p` move the highlight, `enter` or `right` opens one, `escape` returns to the list without losing the place.

The bar carries `name  k of 41` so a pass over the corpus is locatable.

**The list is recursive and built once.** `input/` nests three deep — `BTD5Dfree/Bloons TD 5 Deluxe/assets/btd5.swf` — and a
non-recursive scan finds 40 of the 41 files. The reels are collected when the window opens and kept, because a directory read
per frame is what makes a window feel slow.

**A file that will not open no longer refuses the window.**

`btd5.swf` is not a SWF at all;

six other files draw nothing.

The honest response is to list them with the reason in the bar, not to refuse to exist — a player that blanked its whole view on one bad file would hide the corpus it exists to show.

## The two borrow faults this exposed, and why they were worth fixing properly

`stage` became `Option<Stage>`, and two places then tried to hold a `&mut` borrow of `self.stage` while assigning to another
field of `self`:

    error[E0499]: cannot borrow `*this` as mutable more than once at a time
    error[E0596]: cannot borrow `*stage` as mutable, as it is behind a `&` reference

The compiler was right and the fix was not a workaround: both take the stage out with `self.stage.take()`, do the work, and
put it back on every path, including the early return that skips a repaint when the frame has not changed. Taking the value
makes the window state unambiguous for the length of the paint.

## Verified

**The window paints real frames.** Captured from the player's own log, opening `157c7a71`:

    ...157c7a71...swf  frame 1 of 3  tick 0  playing
    ...157c7a71...swf  frame 2 of 3  tick 1  playing
    ...157c7a71...swf  frame 3 of 3  tick 2  playing

**The stub view opens clean** from `input/`, window alive, no stderr, and `find_reels` returns **41** files.

    devkit-example selftest   127/127 held

## What a screenshot could not show, and what did

`CopyFromScreen` returns a black rectangle for this window: gpui composites on the GPU.

So the desktop capture does not see it.

Two captures came back black and neither was evidence of a broken window — the paint log was, and it shows frames advancing.

A capture that cannot see a surface is not a report about the surface, which is the same lesson as the `window-less-verdict` rule from the other direction.