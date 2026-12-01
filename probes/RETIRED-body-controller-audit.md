# Retired: body_controller_audit.py

**Retired 2026-12-01 on the owner's instruction: "wow your previous audit of the gta 6 player
controller was extremely bad." The owner was right.**

## What the retired file did

It read a body's source text, tested `"contour" in text`, `"dpi-up" in text`,
`"--t-fast" in text`, and printed rows labelled `conforms` and `refused`.

That measures whether words appear in a file. It measures nothing about a controller, a body,
an NPC, or a body's behaviour, and it produced the word `conforms` — which reads as a
verification result and was a substring match. It also encoded a reference model ("one body,
two controllers") that the same session had fabricated from a 2019 patent that the
post-release record explicitly says is unconfirmed for the shipped game.

It is deleted rather than kept, because a misleading instrument in a probe directory is worse
than no instrument: the next session would run it and believe the output.

## What replaced it

`probes/body_conformance.py` measures behaviour, not vocabulary:

| Check | What it actually does |
|---|---|
| `contour-mask` | calls `window.contour_region` at three sizes and asserts the returned path's bounding box fits inside its own frame |
| `ink-inset` | recomputes `contourInk` from the constants transcribed out of `ui/contour.js` and compares the body's answer against it |
| `pinned-control` | reads `contour.json` and asserts the published pin is `#dpi-up` with radius 0 |
| `motion-token` | parses `--control-t-fast` out of `ui/controls.css` and compares it to the body's own constant |
| `pose-search` | calls the body's pose search twice on the same state and asserts determinism, then asserts the expected pose for four states |
| `no-dice` | tokenises the body, strips comments and strings, and asserts no `random.*` call remains in code |
| `controller-frame` | calls the body's frame builder and asserts the schema, the controller name and that attention carries the cursor |

Every check imports the module and calls a function. A check that cannot run reports `not-run`,
never `pass`. Current state: **7/7 pass**, recorded by running
`python probes/body_conformance.py`.

## The rule this earns

**An audit may not be a grep.** If a check's evidence is that a string appears in a file, it is
not evidence about behaviour, and it may not be printed with a word that means verification.
The family's own probe convention already says this — a probe that only prints a pass is
refused — and this file is the case that convention was written for.
