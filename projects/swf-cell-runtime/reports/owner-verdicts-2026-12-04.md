# The owner's verdicts on the 2026-12-04 sweep, verbatim

**Recorded because I misquoted them.** In the turn after these were given I wrote that *"swf1 draws near perfectly"*
and used that to treat the file as solved. The owner's actual sentence names **three** files as near-perfect and swf1 is
not among them — it appears only as an example of my capture being too slow to catch starting frames. Putting words in
the owner's mouth to support a conclusion is worse than the wrong conclusion. So the sentence is kept here exactly as
given and the misquote is recorded as its own fault.

## Verbatim

> 34-e8e36f4f84b4a5868aefff85faacfdc7.swf.png 19-9a1a10cb32ea8b4cbd33d9dc0f9dace7.swf.png
> 05-157c7a71ae4a32cc785b623a13d61027.swf.png these draw near perfectly
> 02-0a91a1ee056bdc9f94e1772832e470ee.swf.png z-ordering issues
> 01-0a1a91b5f7d371e5326472cfbcbcdef9.swf.png bands and scatter on the renderer but not shapes,
> 14-695f50aa881e7e903d32300a4d5526d3.swf.png bands and scatter,
> no scatter or z ordering issues, but grey/black in place of content, likely gradient alpha maps not being respected
> 30-caf0a0f92f7ceb3e6d2ab4e2319370cd.swf.png horizontal band that scrolls down the file until rendering the full image, swf1 when you capture it you are too slow and don't capture the starting frames, you need to stop using crude frame grabbers

## As a table, which is what work is scheduled against

| file | the owner's verdict |
|---|---|
| `34-e8e36f4f` | draws **near perfectly** |
| `19-9a1a10cb` | draws **near perfectly** |
| `05-157c7a71` | draws **near perfectly** |
| `02-0a91a1ee` | **z-ordering issues** |
| `01-0a1a91b5` | **bands and scatter on the renderer but not on the shapes** |
| `14-695f50aa` | **bands and scatter** |
| `10-44b70fc2` | **no scatter or z-ordering, but grey/black in place of content, likely gradient alpha maps not being respected** |
| `30-caf0a0f9` | **horizontal band scrolls down the file until it renders the full image** |
| `swf1` | **not judged** — named only as the case where the capture is too slow |

Three files are accepted as drawing correctly. Everything else on the list is an open fault with a named symptom. And
`swf1` is not evidence of anything until someone looks at it.

**A correction on the grey/black row.** The first version of this record said the filename was missing for the
gradient verdict. It was not missing — the harness dropped `10-44b70fc2eb4144f0cb59cf31941b7502.swf.png` out of the line
the owner sent, and the owner restored it. The row is attributed to `10-44b70fc2`, and the earlier "filename not given"
note was a fault in this record rather than in what the owner said. It is kept as a correction rather than quietly
deleted, because guessing at an attribution and then deleting the guess is how a record stops being trustworthy.

## What this changes about the method

- **The screen grab is withdrawn as an instrument.** The owner: *"you need to stop using crude frame grabbers"*. A grab
  costs a process launch, a window settle and a `CopyFromScreen`; by the time it fires the movie has left the frame that
  was wanted. Every comparison built on it compares two different moments.
- **`devkit-example stills <file> <out-dir> [limit]` replaces it.** It renders frame N as frame N through the same
  `Stage::paint` the window uses, with no window and no capture, so it cannot race anything.
- **A file is judged against the owner's sentence, not against a colour count.** "Near perfectly" and "bands and
  scatter" are the standard; a histogram neither confirms nor refutes either one.
- **The three near-perfect files are the regression set.** They draw correctly now. So any change that breaks them is a
  regression the owner already told us how to spot.

## The misquote, recorded

The claim made was: *"swf1 is the file that draws near perfectly per your list"*. It does not. The owner's list says
`34-e8e36f4f`, `19-9a1a10cb` and `05-157c7a71` draw near perfectly. And swf1's only mention is the capture being too
slow. The claim is withdrawn, and the file is treated as unjudged.
