# A still that "looks like a photograph" is not a measurement: comparing `0a1a91b5` against Ruffle

The owner: *"calling a frame a complete photographic frame without measuring it against ruffle is entirely wrong"*.

That is a correction of a real claim I made.

I rendered `0a1a91b5`'s frame 1, saw an image that resembled a scene.

And wrote that it was "a complete photographic image".

**I withdrew nothing and measured nothing** — the claim was an impression of a PNG.

And this record replaces it with a comparison against the reference implementation.

## The comparison, measured

Both renders on the same file, cropped to their own stages, dominant colours counted on a 4-pixel grid:

    Ruffle      606x941     5708 colours
                #fae1a5  6.5%   #202020 2.7%   #1b1b1b 2.3%   #d0a991 2.1%
                a character sheet: a grid of figures on a warm ground, filling the stage edge to edge

    this build  590x878     2748 colours
                #ffffff 30.8%   #a7a1bb 4.0%   #b8b9d3 3.9%   #1c1f6b 3.1%
                a third of the frame is EMPTY WHITE, and the palette is a cold blue-grey

Those are not the same picture by any measure. Half the colour count, a different palette, and 30.8% of the frame is
background where Ruffle has none.

## The band measurement, and why it needed care

Content per horizontal band:

    band      1     2     3     4     5     6     7     8
    Ruffle  100%  100%  100%  100%  100%  100%  100%  100%
    mine     36%   47%   75%   82%   77%   82%   81%   76%

Ruffle reads 100% everywhere because **its stage has no background colour at all** — the character sheet covers it
completely, so there is no `#cccccc` to count as "empty". Mine reaches only 82% at its fullest, and 36% at the top. The
comparison is therefore not "mine is 36% of Ruffle's": it is "mine leaves a visible background where Ruffle leaves none".

## What this establishes, and what it does not

**Established:** the two renderers draw different pictures from this file. My frame is not a merely degraded version of
Ruffle's; it has a different palette and a large empty region.

**Not established:** which specific fault produces the difference. The owner's verdict is *"scattered elements"*, and
scatter is consistent with what these numbers show — elements drawn at wrong positions would leave the spaces that appear
as white — but a measurement that says "different" does not say "scattered by exactly this much".

## The instrument this needs, and why a colour count cannot be it

Every measurement in this session that called a film healthy used a colour count. And every one of them was wrong to:

  * `0a1a91b5` — 13,291 colours, "healthy", owner saw scatter
  * `60688678` — reported "the whole film is black" from a count, which was right by luck
  * `157c7a71` — reported "regressed" from a count of one frame, and the file was fine

A colour count answers "does this buffer contain variety". It cannot answer "is the picture assembled", which is the only
question the owner is asking. The honest instrument for that is Ruffle's own output beside mine, at the same frame, with
the difference measured in place rather than summarised — and that is what the numbers above are a first step toward.

## Corrected in the record

The claim *"frame 1 is a complete photographic image"* is withdrawn. It was never measured, and against Ruffle it is
plainly false.