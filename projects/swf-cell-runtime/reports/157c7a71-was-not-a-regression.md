# `157c7a71` did not regress: the still showed frame 0 of 3, the window settles on frame 2

The owner said *"157c7a71 regressed"*, and *"without measurement your final check did not check the full input"*. Both
were right about the process. Neither was true about the code, and this record says which and why.

## What I reported, and why it was wrong

I rendered the file with `devkit-example stills`, looked at `frame-0000.png`, saw a near-white frame with **47 distinct colours**. And wrote that it had regressed because it "drew a near-full frame" earlier. My "final check" had consisted of printing `wrote 2 frame(s)` and treating that as a pass — it measured nothing.

Measured now through the **window's own state** (`devkit-example film`):

    showing        2 of 3
    playing        false
    finished       true
    held_itself    true
    colours        627
    detail         window state: frame 2 of 3, finished, 627 colour(s)

The file has three frames. Frame 0 paints 98 pixels and frame 1 paints 0 — that is the file's own state, a title card
building — and **frame 2 paints 189570 pixels with 5 masks applied**. The window plays through to frame 2, shows a real
picture, and the movie holds itself there.

So the file plays correctly. What regressed was nothing; what was wrong was that I judged a three-frame movie from its
first frame and called the result a regression.

## The two instrument faults behind it

**1.

A still is not the window.**

`stills` renders frame N through `Stage::paint`;

it says nothing about which frame the window settles on.

A movie whose first frame is nearly empty and whose last frame is full looks broken through a still of frame 0 and looks correct through the window.

The owner's rule — *"a version is only judged from a window the owner has seen"* — predicted this exactly.

**2.

`wrote N frame(s)` is not a check.**

My "final verification" printed it and moved on.

A count of files written says nothing about their contents, which is the same fault as the colour-count comparison and the `Lowering.native` read: an instrument that reports success while measuring nothing.

## The instrument that answers it

`devkit-example film <file>` (and the `film` tool over the devkit surface) advances the same `stage_live::Stage` the window holds, one frame per due tick, stopping when the movie holds itself, and reports the settled state. It is the reading that would have prevented this whole exchange. And it exists now because the owner refused the PNG.

## Also corrected: the first corpus sweep through the stream was invalid

The first attempt swept all 41 files through the stream surface and reported **"5 of 41 files show a real picture"**.

That number is withdrawn.

The server had a 60-second frame TTL and the sweep took nineteen minutes.

So most requests hit an expired frame and errored — the `(error)` rows are visible in that run's own output.

A sweep is not a measurement when the instrument's timeout is shorter than the sweep. `film` is now callable directly (`devkit-example film <file>`), which takes the TTL out of the loop instead of lengthening it. And the corpus number is being re-read that way.

## What is not claimed

  * That the re-run corpus sweep has finished. It is running; its number is not in this record.
  * That `157c7a71` is fixed by anything. It was never broken. No change this session targeted it, and none was needed.