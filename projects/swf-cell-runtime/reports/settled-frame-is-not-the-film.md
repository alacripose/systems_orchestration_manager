# The settled frame is not the whole film: two sweeps, two instrument faults

Two corpus numbers were produced by `film` and **both are withdrawn**. This records what each measured, and why neither
was a reading of the corpus.

## Sweep 1 — through the stream: "5 of 41" — invalid, expired frames

The sweep went through the signed stream surface, which serves frames with a **60-second expiry**. The sweep took nineteen
minutes, so most requests arrived after their frame had expired and errored. The run's own output carries the evidence:

    files the window shows a real picture for: 5
    and not: 36
        2bb0165d905cc6d01fa4587c7979c3f9.swf (colours 1)
        ...
         (error)
         (error)

Those `(error)` rows are the TTL, not the files. A sweep whose timeout is shorter than the sweep is not a measurement.
Fixed by making `film` callable directly (`devkit-example film <file>`), which takes the TTL out of the loop instead of
lengthening it.

## Sweep 2 — settled frames: "26 of 41" — invalid, looked at the END of each film

`film` advanced each movie exactly as the window does, stopping when the movie holds itself, and reported the frame it
settled on. That is the right question for "what does the window end up showing" and the **wrong question for "does this
film draw"**, because a great many of these movies clear their stage as they finish.

`695f50aa` is the clearest case, and it is one of the files the owner named:

    settled frame   112 of 113   colours 1
    frame 108                     colours 48353

The film draws a full photographic scene and then blanks itself. Reporting it as "shows nothing" is the same mistake as
judging `157c7a71` from its near-empty **first** frame — made from the opposite end of the timeline.

## The fix: measure the peak as well as the settle

`film` now samples across the timeline at a stride of `frames/12` while it advances, and reports both readings:

    showing          112 of 113
    colours          1            the settled frame
    peak_colours     48353        the richest sampled frame
    peak_at          108
    frames_sampled   12
    detail           window state: settled at frame 112 of 113 (1 colour(s));
                     richest sampled frame 108 has 48353 colour(s)

Both numbers are needed and neither substitutes for the other:

  * **`colours`** answers *what the window is showing when the movie stops* — which is what a person sees last, and a
    movie that blanks itself really does end blank.
  * **`peak_colours`** answers *whether this film draws anything at all* — which is what a corpus sweep is asking.

## The pattern, now at three

  1. `157c7a71` judged from frame 0 — a title card building — and called a regression.
  2. `695f50aa` and 14 others judged from their last frame — a movie clearing its stage — and called blank.
  3. Both were the instrument, not the code, and both were caught by the owner before I caught them.

The rule that would have prevented all three: **a film is a sequence of states, and any single frame is one state.** A
verdict about a file has to name which state it was read from. `film` now reports the settled frame AND the richest
sampled frame, with the frame numbers, so a claim cannot quietly choose the convenient one.

## What is not claimed

  * That the re-run corpus number is known. The sweep is running; its result is not in this record.
  * That either withdrawn number was ever reported to the owner as a finding. The first was caught by its own error rows,
    the second by the owner naming `695f50aa` as a file that draws.
