# Text is read: 22 of 41 files were carrying it and drawing nothing

**State:** `held`. The reader now parses `DefineText` and `DefineText2`; drawing the glyphs is the next step and is named below.

    text blocks parsed:  0f7f17b0 = 39    157c7a71 = 262    2bb0165d = 5
    text-not-played:    cleared on all three files that carry DefineText

## What was wrong

Three arms of the tag reader returned a constant string and never looked at the body:

    11 => Ok(Tag::Unsupported("text-not-played")),
    37 => Ok(Tag::Unsupported("text-not-played")),
    33 => Ok(Tag::Unsupported("text-not-played")),

Measured over the corpus: **22 of 41 files** carry one of these tags, and every one reported `text-not-played`. That is the
largest single fidelity gap in the renderer, and it was invisible because a constant reason code says a tag was not used
without ever saying what it held.

## The format, ported from Ruffle

`docs/ruffle-master/swf/src/read.rs:1577` (`read_define_text` / `read_text_record`).

**A text block is not a string.** It is:

    id, bounds, matrix, glyph_bits, advance_bits
    then a list of records, each ending when a flags byte is 0

and each record states:

    font id (bit 0b1000)   colour (bit 0b100)   x-offset (bit 0b1)
    y-offset (bit 0b10)    height (bit 0b1000)  glyph count, then glyphs

The glyphs are `(index, advance)` pairs packed at `glyph_bits` and `advance_bits` wide, and the **index addresses the glyph
table of the font the record names**. A glyph is itself a shape — the same vocabulary `shape::parse` already decodes. That is
why reading the block is the step that makes drawing it possible, and why it was worth doing before touching the painter.

Tag 11 states colours as RGB and tag 33 as RGBA, which is the only difference. `text::read(body, version_two)` takes it as a
flag rather than duplicating the reader — the rule of three would want that after two copies, and two copies is one too many.

## Ruffle's own bug comment, kept with the port

Bit `0b1000` is read twice: once as "font present" and once as "height present".

    // TODO(Herschel): font_id and height are tied together. Merge them into a struct?
    //                                         swf/src/read.rs:1642

The fields are read in Ruffle's order — font, colour, offsets, height — because that is the order that keeps the stream
framed. A different order desynchronises every record after the first, which is the fault that produced four wrong tag
histograms earlier in this work.

## What is drawn now, and what is still not

**Read and reported:** every block, its records, its fonts, its colours, its height, and the glyph/advance pairs. Measured on
`157c7a71`:

    text 3: 1 record(s), 7 glyph(s), fonts [2], colours [[191, 131, 247, 255]]
    height Some(700) at (None, Some(580)) glyph/advance: 44/199 47/412 33/279 36/323 41/152 46/340 39/315

Purple at height 700 twips (35 px), seven glyphs with real advances. That is a string, read from the file.

**Not yet done, and named rather than implied:**

  1. `DefineFont`/`DefineFont2` glyph tables are not read, so a glyph index cannot yet be resolved to its shape.
  2. Nothing draws a text block: `display` collects `texts` by id and no painter walks them.

Both are the next step, and both are now possible because the block's own geometry (matrix, offsets, height, advances) is
read. Before this, there was nothing to draw *with*.

## `DefineEditText` (37) stays a named gap, deliberately

Its text is assigned by ActionScript at runtime and is not in the body. What the tag carries is the box, the font, the colour
and an initial string a script usually replaces. Reading it as if it were static would draw a caption the movie overwrites —
a false picture rather than a hole, which is the family rule's exact prohibition.

## Verified

    cargo test --release --lib        33/33
    cargo test --release --bin swf-player --features gpui-test-harness   20/20
    devkit-example selftest           127/127
    0f7f17b0  peak 519 colours (unchanged)
    157c7a71  peak 627 colours (unchanged)
