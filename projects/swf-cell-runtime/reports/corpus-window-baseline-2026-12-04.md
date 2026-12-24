# Corpus, measured through the window: 29 of 41 show a real picture

Measured with `devkit-example film`, which advances the same `stage_live::Stage` the player window holds, one frame per
due tick, sampling across the timeline. And reporting both the frame the window settles on and the richest frame sampled.

    files that show a real picture somewhere in the film   29
    files that do not                                      12
    sweep time                                             ~18 min for 41 files

## The 12, and what each one actually is

| file | reading | what it is |
|---|---|---|
| `60688678` | 19 samples over 40 frames, **all** 100% `#000000` | the whole film is black — not a missed frame |
| `918c274d` | 60 shapes, 60 bitmap fills, **0 images held** | references bitmaps the file does not contain; the legacy importer sees the same `shapes 60, images 0` |
| `dc016cc7` | same shape as `918c274d` | same cause |
| `MSA2 Rainbow` | 484 images held, fills name 481 of them plus 462 dangling | mixed; its 20 frames never rise above one colour |
| `ce85a2dc` | 1 placement, resolves to a placeholder | a loader stub whose content arrives later |
| `AirLoader.swf` ×2 | **0 placements** | places nothing; a loader that fetches its own content |
| `2bb0165d`, `39b85a97`, `812babff`, `ba06505c` | peak 1 | flat frames; not yet investigated individually |
| `btd5.swf` | `swf-signature-refused` — `"(61"` is not FWS, CWS or ZWS | **not a SWF file**: compressed or encrypted, so refusing is correct |

Two of these are correct behaviour (`btd5` refusing, the `AirLoader` pair placing nothing), two are files that reference
bitmaps they do not contain (verified against the legacy importer). And the rest are genuinely flat films that need their
own look.

## Why this number took four attempts

The first three corpus numbers this session were all wrong, and every one was the instrument:

  1. **"5 of 41" through the stream** — the server's 60-second frame TTL expired mid-sweep; the error rows are in that
     run's own output.
  2. **"26 of 41" from settled frames** — a great many of these movies clear their stage as they finish, so the last frame
     is legitimately blank. `695f50aa` settles at 1 colour and peaks at **43090**.
  3. **"23 of 41"** — a one-frame movie never entered the sampling loop. So `peak_colours` stayed at its initialised `0`
     and the tool reported `colours 38` and `peak_colours 0` for the same frame. `44b70fc2` was wrongly counted blank.
  4. **29 of 41** — the current number, with the peak seeded from the settled frame.

## The two readings, and why both are kept

    colours        what the window shows when the movie stops
    peak_colours   whether the film draws anything at all

Neither substitutes for the other. A film that blanks itself at the end really does end blank, and a viewer would see
that; a corpus sweep asking "does this file draw" needs the peak. `film` reports both with their frame numbers, so a claim
cannot quietly pick the convenient one.

## What a person can check

Every file here is one `devkit-example player <file>` window, which is the instrument the owner named. This receipt says
what the window settles on and what its richest sampled frame holds; the owner's eye on the same window is the verdict.

## Not claimed

  * That the 12 are all faults. Six have an identified non-fault cause.
  * That 29 is the ceiling. Every fix in this session moved a file between these two lists. And the corpus is the
    regression set: a change that moves it down is a regression the owner would see in a window.
