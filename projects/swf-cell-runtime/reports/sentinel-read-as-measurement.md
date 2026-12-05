# `peak_colours 0` next to `colours 38`: a sentinel read as a measurement

Fifth instrument fault in this session, and the same shape as the other four.

## What happened

The corrected `film` tool reported this for one file:

    pixels          345600
    colours         38        the settled frame
    peak_colours    0         the richest sampled frame
    peak_at         0
    detail          window state: settled at frame 0 of 1 (38 colour(s));
                    richest sampled frame 0 has 0 colour(s)

Two readings of the **same single frame**, disagreeing. And a corpus sweep took the zero at face value and counted the file
as drawing nothing.

## The cause

`44b70fc2` has one frame. The sampling loop is entered only after `stage.advance()` returns true, and on a one-frame movie
it returns false immediately — so the loop body never ran, `peak` stayed at its initialised `(0, 0)`, and the tool reported
the sentinel as if it were a measurement.

Meanwhile `colours` is computed from `stage.paint()` outside the loop, so it was correct at 38.

## The fix

The settled frame is seeded into the peak before the peak is reported:

    if peak.0 == 0 && colours > 0 {
        peak = (colours, stage.showing);
        sampled = sampled.max(1);
    }

Now both readings agree — `colours 38, peak_colours 38, peak_at 0` — which is what a one-frame movie should say.

## Why this is the fifth of a pattern and not a stray bug

The pattern, across this session: **a failed read reports a fault in the thing it was reading.**

  1. The gate's reads — four reader bugs, each reported as a file that would not parse.
  2. `Lowering.native` — read as "no raster" when the raster had moved to `native_block`.
  3. The colour-count comparison — two different window shapes divided into the same grid.
  4. `crop_cmp`'s band metric — reported `0.0%` everywhere because window chrome gave every row three colours.
  5. **This one** — an uninitialised peak reported as a frame with no content.

Each was caught by noticing that the instrument's own output contradicted itself, and each was caught late. The check that
finds them cheaply is the one that found this: **two readings of the same thing in one report must agree, and when they do
not, the instrument is wrong before the subject is.**

## What the corrected sweep will say

The number is being re-measured with the fix. The previous run said 23 of 41, and that figure included at least one file
wrongly counted as blank, so it is not the answer — the corrected run is.

## Recorded because the pattern is the finding

Five instances is not five accidents. A probe that reports a value it did not measure is indistinguishable, in a report,
from a probe that measured zero, and every one of these five wrote a plausible-looking number into a record before being
caught. The standing rule this session has earned: **a sentinel is not a measurement, and a zero needs a provenance
before it may be quoted.**
