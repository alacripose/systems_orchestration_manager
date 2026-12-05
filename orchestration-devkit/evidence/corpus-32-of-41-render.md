# The corpus, re-measured properly: 32 of 41 render

**State:** `held`, whole-folder sweep, kept probe.

    corpus:   41
    opened:   40
    painted:  32
    blank:     8
    refused:   1

This supersedes `corpus-coverage-measured.md` (which said 26). The number went **21 → 26 → 32** across three rounds, and
every increase came from fixing a *measurement*, not from touching the renderer. That is worth stating plainly.

## The three faults, and each one was mine

### Fault 1 — the probe swept 5193 files while saying 41

A parameter named `$Input`, which is a **PowerShell automatic variable** holding the pipeline enumerator. Renamed `$Corpus`.

### Fault 2 — `film` reported `paints: 0` about a frame with 58 colours

The sampling loop is `while stage.playing`; a one-frame movie that holds itself is already finished before the loop starts.
One sample before the loop fixed it. That alone moved 21 → 26.

### Fault 3 — "blank" was classified on the SETTLED frame, not the richest one

    swf1:  colours: 1, dominant #ffffff 100%, peak_colours: 7 at frame 1

`swf1` genuinely renders. It settles on white. Classifying on `colours` called it blank. Classifying on `peak_colours` calls it
what it is.

The proof that the label was the fault and not the movie: `swf1`'s own tag stream holds **300+ tags** including
`DefineShape`, `PlaceObject2`, `DefineSprite`, `DefineBitsJPEG2`, `DefineText` and `DefineButton2`. A file with all that
cannot plausibly be "blank", and the fact that I was prepared to believe it was is the finding.

## The tag decoder, which took four attempts

`why_blank.ps1` reads the tag stream to answer "what do the blanks contain that the painted ones do not". Getting it wrong
produced four successive histograms that each looked like a finding:

| attempt | what it printed | why it was wrong |
|---|---|---|
| read `FWS` only | codes up to `1020` | 36 of 41 files are `CWS`; uncompressed bytes were parsed as tags |
| inflated, parsed from byte 0 | codes up to `1023` | the stream starts with RECT + frame rate + frame count, not a tag |
| counted tag instances | `in 19537 painted file(s)` | a count larger than the corpus |
| skipped `Compressed` files | 4 files analysed | the flag meant "inflated OK", not "unreadable" |

The correct walk is: skip 8 bytes of file header, inflate the `CWS` body with `DeflateStream` after its 2-byte zlib header,
**then** skip the RECT (`5 + 4*nbits` bits, rounded up to a byte) plus 4 bytes of frame rate and frame count, and only then
read 16-bit little-endian tag headers — 10 bits of code, 6 bits of length, with `0x3F` long form.

## What the 8 remaining blanks are

Every one paints a single colour across every frame — `peak_colours: 1`, so no frame anywhere in the run has more than one
colour:

| file | stage |
|---|---|
| `2bb0165d` | 1200x1215 |
| `39b85a97` | 1280x752 |
| `812babff` | 876x671 |
| `918c274d` | 900x740 |
| `AirLoader` (×2, the same file at two paths) | 500x375 |
| `ce85a2dc` | 1080x1080 |
| `dc016cc7` | 885x682 |

These are the genuine remaining gap. The tag analysis shows the blank set contains `DoInitAction` (59), `SymbolClass` (76),
`DefineBitsLossless2` (36) and `DefineFont2` (48) in files that paint nothing — which points at script-driven content
(`SymbolClass` binds AS3 classes; `DoInitAction` runs AVM1 at definition time) and at lossless bitmaps, not at shape
rendering. That is the next round's work, and it is named here rather than guessed at.

## The one refusal

`BTD5Dfree/Bloons TD 5 Deluxe/assets/btd5.swf` — `stage-refused`. 30 MB, entropy 7.95, no `FWS`/`CWS`/`ZWS` header. It is
the encrypted payload `AirLoader` extracts, not a SWF.
