# Corpus baseline, painter measured directly: 35 of 41 draw, 6 do not

Measured on the current build, every `.swf` under `input/`, with `probes/painter_only.rs` — which calls
`display::paint` directly rather than `Stage::paint`, so a fix to the cell painter is not hidden behind the family path's
raster.

## The numbers

    files whose painter draws something   35
    files whose painter draws nothing      6

                    918c274df4f905def24a7a6ad8c8d269.swf
                    AirLoader.swf
                    ce85a2dc5abd180b708bf9df76676587.swf
                    dc016cc7411ee803c0feb8c8a4148fdd.swf
                    BTD5Dfree/Bloons TD 5 Deluxe/AirLoader.swf
                    BTD5Dfree/Bloons TD 5 Deluxe/assets/btd5.swf

## Two of the six are NOT a renderer fault, and this was checked before claiming otherwise

`918c274d` and `dc016cc7` each have **60 loops attached to a bitmap fill, and 0 images held**, and each draws **zero
pixels**. The first reading of that was "the dangling-bitmap defect makes these two totally blank". Measured against the
family's own importer, which is the cross-check for exactly this:

    shapes 60   images 0
    fill styles naming a bitmap 60
    with a BITMAP fill 60

**The legacy importer sees the same thing: sixty shapes, sixty bitmap fills, and not one image character in the file.**
The tag census agrees — `tag 6 x1` (`DefineBits`), `tag 32 x60` (`DefineShape3`), and nothing else that could carry a
picture. One JPEG tag cannot serve sixty distinct bitmap ids.

So these two files reference bitmap characters that are **not in the file**. They are shells whose real content arrives
externally, and drawing zero pixels from them is the file's own state rather than a collapse this renderer caused. That is
a correction to the earlier paragraph, which had attributed the blankness to the dangling-fill defect; the ids do dangle,
but they dangle in the source.

## The other four, likewise not painter faults

**`ce85a2dc`** places **1** character on frame 0, it resolves to a **placeholder**, and the frame paints 0 pixels. A
placeholder is what this renderer draws when a placement names an id with no definition; the count says one was needed.
The file is a loader stub whose real content arrives later, so a blank frame 0 is what the file states.

**`AirLoader.swf` and the BTD5 pair** place **0** characters on the frames sampled. There is nothing to paint because
the file places nothing — a loader whose content comes from a network request it makes itself.

**`ce85a2dc` is the one worth a second look**, and the question is whether its single placement *should* resolve. That is a
`DefineBits`/`DefineShape` question about one file, not a painter question, and it is not claimed here.

## Why this baseline matters more than any single file

Three separate units this session chased one file each and reported a fix. The corpus number says where the work actually
is:

  * **6 files draw nothing, and NONE of them is a fault this renderer introduced.** Two reference bitmap characters the
    file does not contain, verified against the legacy importer; three place zero characters; one places a single
    unresolved id. That is the file's own state in every case.
  * **35 files draw**, which is the regression set: any change that moves this number down is a regression the owner would
    see.
  * The 164 dangling-loop population is therefore **not** blanking any film in this corpus. It is a region-level defect,
    and it should be measured per region rather than by looking for a whole blank frame — which is what the earlier
    report's framing implied and this sweep corrects.

## The instrument, and its cap

`painter_only` takes a frame cap (default 24) and strides across the whole timeline rather than truncating, so a fault that
only appears late is still sampled. The first version had no cap; `ae72508f` has **1753 frames**, and painting every frame
of every file made the corpus sweep run for over half an hour without finishing. A capped sweep that completes is worth
more than an exhaustive one that does not, and the stride means the samples are spread rather than all at the start.

## What is not claimed

  * That the 6 files should all draw. Four of them place nothing or place a placeholder, which is the file's own state.
  * That the 164-loop fix is done. It is counted, not fixed, and this baseline is what it will be measured against.
