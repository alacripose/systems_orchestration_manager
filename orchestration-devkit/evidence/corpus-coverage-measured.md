# SUPERSEDED by corpus-32-of-41-render.md.
#
# This file recorded 26 of 41. That number was itself produced by a measurement fault: the coverage
# probe classified on the SETTLED frame instead of the RICHEST one, so a movie that ends on a white
# frame was called blank while its earlier frames rendered fine. Re-measured with peak_colours, the
# count is 32. The three faults found while getting there are worth reading; the headline number is not.

# The corpus, measured: 26 of 41 paint a picture

**State:** `held`, measured once over the whole folder with a kept probe.

    corpus:   41
    opened:   40
    painted:  26   (stage opens and the painted frame has at least 3 distinct colours)
    blank:    14
    refused:  1

Probe: `orchestration-devkit/probes/measure_render_coverage.ps1`.

## Two instrument faults this probe found in itself and in `film`

### 1. The probe swept 5193 files while claiming to sweep 41

The parameter was named `$Input`, which is a **PowerShell automatic variable** holding the pipeline enumerator. A parameter
of that name silently yields whatever the enumerator already holds instead of the value passed in.

First run: `corpus: 5193`, sweeping all of `docs/ruffle-master` alongside this project's files. And reporting coverage numbers
about a corpus nobody asked about. Renamed to `$Corpus`.

Same fault family as the failed `Measure` that reported a 0x0 window: **an instrument whose variable was not the thing it was
named after.**

### 2. `film` reported `paints: 0` about a frame with 58 colours

    "colours": 58, "paints": 0, "paint_ms": 0.0, "showing": 0, "of": 1

The sampling loop is `while stage.playing`, and a one-frame movie that holds itself is **already finished before the loop
starts**. The body never ran, so the counter stayed 0 while the frame it never painted had 58 distinct colours.

A zero paint count beside a non-zero colour count is arithmetically impossible. It was hidden because both fields looked
plausible on their own, and the coverage probe built on them classified five good files as `blank`:

| file | before | after |
|---|---|---|
| `0ed73643` | `paints=0 colours=58` → blank | `paints=1 colours=58` → **painted** |
| `b3f23858` | `paints=0 colours=64` → blank | `paints=1 colours=864` → **painted** |
| `be1cf62f` | `paints=0 colours=68` → blank | `paints=1 colours=68` → **painted** |
| `44b70fc2` | `paints=0 colours=38` → blank | `paints=1 colours=38` → **painted** |
| `d250b53d` | `paints=0 colours=6` → blank | `paints=1 colours=6` → **painted** |

The fix is one sample before the loop, which covers every already-settled case. Coverage went **21 → 26**.

## What the 26 are

Real pictures, with colour counts from 5 to 118,879:

| file | stage | colours |
|---|---|---|
| `805f98ca` | 1015x864 | 118,879 |
| `9a1a10cb` | 1200x730 | 47,490 |
| `f04be388` | 800x600 | 42,856 |
| `49dce346` | 900x645 | 39,958 |
| `0a1a91b5` | 590x878 | 17,872 |
| `caf0a0f9` | 500x702 | 9,796 |
| `60688678` | 720x480 | 6,485 |
| `44a5c089` | 589x328 | 1,530 |
| `caf0a0f9`… `swf3` `swf4` | — | 713 / 583 |

## What the 14 blank are

Every one of them paints **1 colour**: a cleared background. `2bb0165d` (1200x1215), `39b85a97` (1280x752), `AirLoader`,
`MSA2 Rainbow`, `swf1`, `swf2`, `918c274d`, `a7d6844d`, `ce85a2dc`, `dc016cc7`, `ba06505c`, `af489ca8`, `812babff`.

A single-colour frame is not a rendering claim: it says the stage opened and drew nothing. The differences between these files
are what they would need — text, script-created clips, video codecs — and that list is carried in `PLAYER-STATUS.md`, not
asserted here.

## The one refusal

`BTD5Dfree/Bloons TD 5 Deluxe/assets/btd5.swf` — `stage-refused`. 30 MB, entropy 7.95, no `FWS`/`CWS`/`ZWS` header: it is
the encrypted payload `AirLoader` extracts, not a SWF. Ruffle cannot read it either.

## Note on the duplicate `AirLoader`

The corpus holds `input/AirLoader.swf` and `input/BTD5Dfree/Bloons TD 5 Deluxe/AirLoader.swf`. Both are 500x375 and both
paint 1 colour. They are counted separately because `find_reels` walks the folder as it is; that is the honest count, not a
deduplicated one.
