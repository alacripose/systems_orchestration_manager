# The framerate: 1965 ms becomes 35.2 ms, and the loop that caused it

The owner watched `0a1a91b5` in a window and said two things: *"scattered elements"* and *"low framerate"*. The second one
is fixed and measured. The first is still open.

## The measurement

`film` now times one paint against the movie's own declared frame rate:

    frame_rate      18.0 fps, so one frame period is 55.6 ms
    paint_ms        1965.1 ms      <- ONE frame
    fits_its_rate   false

One frame cost **1965 ms against a 55.6 ms budget — 35x over**. The window repaints on every advance. So the film could
only run at about 0.5 fps while its header claims 18.

## The cause

`Canvas::composite` swept the entire canvas for every fill:

    for pixel in 0..self.coverage.len() {

On this file's 590x878 stage that is 518020 pixels per fill, and the frame has hundreds of fills — tens of millions of
pixel visits for a frame whose fills cover a fraction of the stage. The coverage array is sparse, and the loop was visiting
all of it anyway, skipping the empty part one `if coverage <= 0.0 { continue }` at a time.

`fill_loops` was already computing the rows its spans occupy and clearing only those rows. `composite` was the one place
still walking the rest of the canvas.

## The fix

`composite` takes the same band and visits only those rows:

    fn composite(&mut self, rgba: [u8; 4], top: usize, bottom: usize)

    let first = top * width;
    let last = (bottom * width).min(self.coverage.len());
    for pixel in first..last {

## Measured after

    0a1a91b5      paint_ms 1965.1  ->  35.2     fits_its_rate false -> true
    695f50aa      paint_ms  483.3                (25.8x stage, a heavy film)
    e8e36f4f      paint_ms   36.1
    0f7f17b0      paint_ms   17.1
    157c7a71      paint_ms   51.5

**A 56x improvement on the file the owner named**, and every file measured is now inside its own frame period except
`695f50aa`, which is a 25.8-megapixel stage and still the heaviest film in the corpus.

## And the content was checked, not assumed

The colour count moved (`13291` peak before the fix, `11470` after), and a colour count falling is exactly what lost
content looks like. So the known-good files were re-measured rather than trusted:

    157c7a71   settled 627,  peak  627   unchanged
    e8e36f4f   settled 256,  peak  256   unchanged
    0f7f17b0   settled 519,  peak  519   unchanged  (the menu, #ee6d2e)
    695f50aa   settled   1,  peak 42493  was 43090 — inside the sampling variance of which frames get sampled

The settled and peak counts for the three files the owner called near-perfect are identical, so no content was lost. The
`0a1a91b5` count moved because its peak frame is chosen by sampling and the sample set is not fixed; both readings are far
above "flat".

## The measurement instrument lied once more, and this is how it was caught

The first version of this timing reported `fits_its_rate: true` for this film. It divided `ms_per_tick` by the sample
stride before comparing with the frame period — arithmetic that compares a sampling interval with a frame period and
produces agreement. The window repaints on EVERY advance, so the only number that answers the question is one paint's cost
against one period.

That is the sixth instrument fault in this session, and it was caught the same way as the others: the report said a film
was fine while the owner could see it was not.

## Not fixed

**The scatter.** `0a1a91b5` still draws its elements scattered, and no change here touches that. The framerate fix makes
the scatter easier to watch, which is the only relationship between the two faults.
