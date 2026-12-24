# The owner's window verdicts, 2026-12-04 second pass

**This sheet is filled by the owner looking at windows. It is not filled by me.**
The `film` numbers beside each file are what the *instrument* says; the verdict column is what the *owner* saw. Both are
kept, and neither replaces the other. A verdict here is the standard the family rule names:

> *"a version is only judged from a window the owner has seen"*

## How to judge a file

    devkit-example player <file.swf>

One window per file. `space` plays or pauses, `right` steps one frame, `r` restarts, `n` / `p` moves to the next or
previous file. The bar states the file, the frame, the tick and whether the movie held itself, so a verdict can cite
a frame.

Say it in your own words — "near perfect", "bands", "scatter", "grey where content should be", "stops itself wrongly",
"never reveals" — and name the frame if the fault only appears at one point. I will record it verbatim.

## The 41 files

`film` columns are: **settled** = the frame the window stops on and its colour count; **peak** = the richest frame sampled
and where. A file with a low settled count and a high peak clears its stage as it ends.

| # | file | settled | peak (at frame) | the owner's verdict |
|---|---|---|---|---|
| 1 | `0a1a91b5f7d371e5326472cfbcbcdef9` | — | 13291 | **scattered elements; low framerate** |

### `0a1a91b5` — the two faults behind the verdict, measured

**Scattered elements.** The instrument said this file was healthy: 12,356-13,291 distinct colours on every one of its 108
frames, 0% alpha-zero, no frame over 50% black. All of that is true and none of it can see scatter — a colour count says
content exists somewhere, not that it is assembled. This is the third time in this session that a colour count reported a
film as fine while the owner saw it broken, and it is the instrument's limit rather than the file's fault.

**Low framerate.** Measured, and it is not close:

    frame_rate      18.0 fps, so one frame period is 55.6 ms
    paint_ms        1965.1 ms per frame     <- one paint
    ms_per_tick     314.2 ms                <- including the frames not sampled
    fits_its_rate   false

One frame costs **1965 ms against a 55.6 ms budget — 35x over**. The window repaints on every advance, so the film can only
run at about 0.5 fps while claiming 18. That is the whole cause of the framerate, and it is this renderer, not the file.

**And the first version of this measurement lied.** It reported `fits_its_rate: true` for this film by dividing
`ms_per_tick` by the sample stride — arithmetic that compared a sampling interval with a frame period and produced
agreement. The window repaints on EVERY advance. So the only number that answers the question is one paint's cost against
one period. Corrected, and the same film now reports `false`.
| 2 | `0a91a1ee056bdc9f94e1772832e470ee` | — | 17 | |
| 3 | `0ed73643b6a75d2701913871b4c6bc39` | 0 (1 frame) | 0 | |
| 4 | `0f7f17b06a21fbe58148c329972b3a45` | 2 of 13, 519 | 519 (2) | |
| 5 | `157c7a71ae4a32cc785b623a13d61027` | 2 of 3, 627 | 627 (2) | |
| 6 | `2bb0165d905cc6d01fa4587c7979c3f9` | 2 of 3, 1 | 1 (2) | |
| 7 | `39b85a9795b393e8af259fecbe1df019` | 0 of 434, 1 | 1 (0) | |
| 8 | `43cd0f38320fee7b525b810fd75611ce` | 2 of 2735, 0 | 0 | |
| 9 | `44a5c0896c8c1bc31fd437395e39aa76` | — | 2514 | |
| 10 | `44b70fc2eb4144f0cb59cf31941b7502` | 0 of 1, 38 | 38 (0) | |
| 11 | `49dce3465e844102d7be707238667a65` | — | 15552 | |
| 12 | `5c070e95017987e0c087f221478982cf` | — | 255 | |
| 13 | `60688678aba6b6686b1e84c9d5311683` | 39 of 40, 1 | 1 (2) | |
| 14 | `695f50aa881e7e903d32300a4d5526d3` | 112 of 113, 1 | 43090 (108) | |
| 15 | `7793ee01841011d13d68917ec4db94ef` | — | 97 | |
| 16 | `805f98ca1db9ebbff8aa95849cdff02e` | — | 126059 | |
| 17 | `812babff390c558f3520d3d2343cd39c` | 0 of 12, 1 | 1 (0) | |
| 18 | `918c274df4f905def24a7a6ad8c8d269` | 59 of 60, 1 | 1 (59) | |
| 19 | `9a1a10cb32ea8b4cbd33d9dc0f9dace7` | — | 48887 | |
| 20 | `a7d6844d168ef40a1fbc8c7f2c4ba7c9` | — | 68931 | |
| 21 | `ae72508f0784abc7288d18613f51a78c` | 1752 of 1753, 5 | 1619 (270) | |
| 22 | `af489ca82c981af9d767986c8b09a450` | — | 131 | |
| 23 | `AirLoader` (`input/`) | 0 of 1, 1 | 1 (0) | |
| 24 | `b3f238587a2c64e5d38971c66ab21262` | 0 of 12194, 0 | 0 | |
| 25 | `ba06505c56125d3ab6ccfff0cb536b35` | 43 of 44, 1 | 1 (43) | |
| 26 | `be1cf62fa5a70fca41d8546c33ee324d` | 0 of 3356, 0 | 0 | |
| 27 | `caf0a0f92f7ceb3e6d2ab4e2319370cd` | 352 of 353, 9796 | 22126 | |
| 28 | `ce85a2dc5abd180b708bf9df76676587` | 29 of 30, 1 | 1 (29) | |
| 29 | `d250b53dd3308ac483905dbaa8188558` | 62 of 63, 0 | 0 | |
| 30 | `dc016cc7411ee803c0feb8c8a4148fdd` | 59 of 60, 1 | 1 (59) | |
| 31 | `e8e36f4f84b4a5868aefff85faacfdc7` | — | 256 | |
| 32 | `e9ca61e108a6050cfa9afc9c70d662d7` | — | 205 | |
| 33 | `f04be388ddd8898797dc01cbdccc464e` | — | 208 | |
| 34 | `f87bbefde1ca34eac0cc6f62265206d6` | — | 6 | |
| 35 | `MSA2 Rainbow` | 19 of 20, 1 | 1 (19) | |
| 36 | `swf1` | 0 of 12, 7 | 7 (0) | |
| 37 | `swf2` | 0 of 12, 7 | 7 (0) | |
| 38 | `swf3` | — | 713 | |
| 39 | `swf4` | — | 1161 | |
| 40 | `AirLoader` (`BTD5Dfree/…/`) | 0 of 1, 1 | 1 (0) | |
| 41 | `btd5` (`BTD5Dfree/…/assets/`) | **refused**: `swf-signature-refused`, `"(61"` is not FWS, CWS or ZWS | — | |

Blank `settled` cells are files the sweep measured before the peak column existed; the peak is the reading that matters
for "does this draw".

## Accepted already, from the owner's earlier list

Recorded in `owner-verdicts-2026-12-04.md` and not re-opened here:

| file | verdict |
|---|---|
| `34-e8e36f4f` | draws near perfectly |
| `19-9a1a10cb` | draws near perfectly |
| `05-157c7a71` | draws near perfectly |

If any of these three looks wrong in a window now, say so — they are the regression set and a change that broke one is a
regression worth naming.
