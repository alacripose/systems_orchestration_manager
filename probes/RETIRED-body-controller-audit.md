# Retired: the body controller audit

The owner retired this audit at the start of December, and the owner was right. Here are the owner's words, as written:

```
wow your previous audit of the gta 6 player controller was extremely bad.
```

## What the retired file did

It read a body's source text and looked for three words. It printed one row as `conforms` and another as `refused`.

That measures whether words appear in a file. It measures nothing about a controller, a body, an NPC, or a body's behaviour. The word `conforms` reads like a verification result, and it stood for a substring match.

It also carried a reference model that the same session invented. The model came from an older patent. The post-release record calls that patent unconfirmed for the shipped game.

The owner deleted it rather than kept it. A misleading instrument in a probe folder is worse than none. The next session would run it and trust the output.

## What replaced it

The replacement measures behaviour, not vocabulary.

| Check | What it does |
|---|---|
| `contour-mask` | It calls the contour region at several sizes and asserts that each returned box fits its own frame. |
| `ink-inset` | It recomputes the ink inset from constants copied out of the contour file and compares the body's answer. |
| `pinned-control` | It reads the published pin and asserts the control name and a radius of zero. |
| `motion-token` | It parses the motion token out of the controls sheet and compares it to the body's own constant. |
| `pose-search` | It calls the pose search twice on one state and asserts the same answer. It then asserts the expected pose for four states. |
| `no-dice` | It tokenises the body, strips comments and strings, and asserts that no random call remains in code. |
| `controller-frame` | It calls the frame builder and asserts the schema, the controller name, and that attention carries the cursor. |

Every check imports the module and calls a function. A check that cannot run reports `not-run`, never `pass`. The last run passed every check, and that run is the record.

## The rule this earns

An audit may not be a grep. If a check's evidence is that a string appears in a file, it is not evidence about behaviour. Such a check may not print a word that means verification.

The family probe convention already says this: the family refuses a probe that only prints a pass. This file is the case the convention addresses.
