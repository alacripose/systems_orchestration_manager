# The stub view shows the list. It never did.

**State:** `held`, measured.

    no file named:   frames painted 0, CPU 0.72s in 8s
    a named file:    frames painted 3, frame 3 of 3

## The fault

`PLAY.cmd` with no argument, and `swf-player <folder>`, both opened the **first movie** rather than the list — the exact
opposite of "a stub view so I can select a file to load".

`run` computed `first = None` for both of those shapes, then this line threw that away:

    let path = first
        .clone()
        .or_else(|| reels.get(at).cloned())     // <- opens the first reel anyway
        .unwrap_or_else(|| root.join("-- no .swf found --"));

So the file list was never on screen when it mattered most. Measured before the fix: launching with a folder argument started
a **108-frame** movie (`0a1a91b5`) and the list never appeared.

After: `path` is empty when nothing was named, `opened` is `None`, the list is the view, and **0 frames are painted**.

## Two measurements I got wrong, and what corrected them

**1. "The stub view spins at 45% CPU."** It did not — the process was not the stub view at all, it was a 108-frame movie
playing, because of the fault above. The CPU reading was real; my label for it was fabricated. A number attached to the wrong
subject is worse than no number.

**2. The first attempted fix did nothing.** I fixed the `picture.is_none()` re-notify loop and re-measured "6.64s, unchanged,
so my hypothesis was wrong" — and the conclusion was right for the wrong reason: that loop was not running because a movie
was playing. Both edits were still improvements (see below) but neither was the cause of the reading.

## What the two fixes actually did

The stub-view CPU **did** fall from ~3.6s per 8s to **0.72s**, once it genuinely showed the list:

  * `if self.picture.is_none()` → `if self.picture.is_none() && self.stage.is_some()`. With no stage, `repaint()` returns
    early leaving `picture` at `None`, so the window re-notified every frame forever.
  * `self.playing` is set false when `stage.finished || stage.held`, so a movie that has ended stops asking for frames. The bar
    then says `held` rather than claiming to still be playing.

Both are correct and both are now measured on the right subject.

## The lesson this session keeps charging for

The instrument faults so far: a title bar clicked instead of the file bar; a C# `Add-Type` that never compiled so "no change"
was read from clicks never sent; hover state never built; `SetForegroundWindow` silently returning `False`; an inline
`Measure` reporting a 0x0 window from a failed `GetWindowRect`; and now a CPU reading attributed to the wrong screen.

Every one produced a confident false statement about the player. The rule that catches them is the same each time: **a
measurement that cannot be true is a fault in the instrument** — and its close relative, **a measurement of the wrong subject
is not a measurement.**
