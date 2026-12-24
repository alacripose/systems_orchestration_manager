# SWF-0002 — a player a person can actually operate

**State:** open. The file bar, the system dialog and the wrapping are built. Click delivery into the movie is a separate
capability and is not.

## Why this ticket exists

The owner said:

> *"why the fuck have you never once asked me a question about the things I'm telling you or put in ticket as i tell you
> things like the family says because the only fucking way for me to interact with the movies is your own invention of a
> control scheme with no mouse controls no file bar no context menu"*

That is the failure this ticket records: a control scheme was **invented** and shipped without asking what the player should
be operated like. And requirements were carried in chat instead of in a ticket.

## The owner's answers, verbatim

| question | answer |
|---|---|
| Which picker? | **Windows' own file dialog** |
| What does a click on the movie do? | *"are you fucking estupido? flash games don't advance crudely one frame when you click they handle clicking each in their own way; quesrtioned me before measurement"* |
| Context menu items? | **Play/Pause, Step, Restart, Open file…, Next, Previous** |
| What is the player for? | *"extendng the family c/c++ shokado devkit mcp framework for finding refusal patterns for covering rules such as the rule of three. a benchmark to see how well agents will actually use code that works from known third party repos over legacy, unproven and unsanitized code."* |

## The mouse answer, which was a correction of my model

The question I asked — "what should a click on the movie do" — was the wrong question. Treating a click as a transport
control is a video player's model, not a Flash player's. In a SWF **a click is an input event delivered into the movie's own
script**: a button symbol handles it, a game reads it where its own code chooses, and the movie decides what it means.
Advancing one frame on click is an invention belonging to nothing.

**So this is not a control-scheme question, it is a missing capability.** Verified by search — the runtime has no input
surface at all:

    Select-String -Path src/stage_live.rs -Pattern "pub fn (click|mouse|pointer|input|press|hover)"
    (no matches)

No hit-testing, no button dispatch, no ActionScript mouse handlers. Delivering a click honestly requires, in order:

  1. **Hit-testing a point against the display list** — Ruffle tests the deepest object containing the pointer.
  2. **Clip-level button behaviours** — a SWF associates handlers with a character's area.
  3. **ActionScript mouse events** — `on(release)`, `on(press)`, AS2/AS3 listeners are what a game actually reads.
  4. **Whatever the file says.**

None of 1-3 exists, so any behaviour attached to a click would be fabricated. That is why it is not built, and why it is not
a bullet in this ticket but its own work item.

## Built this round

| requirement | state |
|---|---|
| `n` / `p` **wrap** at both ends | **built** — `rem_euclid`, so first→last and last→first in both directions |
| **Windows' own file dialog** | **built** — `src/dialog.rs` calls `GetOpenFileNameW` from `comdlg32`, no new dependency |
| **A file bar** | **built** — `Open…`, `◀`, `▶`, play/pause, `step`, `restart`, then the file name and position |
| **Mouse controls on the bar** | **built** — every button is a click target with `cursor_pointer` |
| `o` opens the dialog | **built** — the same action as `Open…` |
| **Context menu** | **not built** — the six actions exist as keys and bar buttons; the right-click menu is next |
| **Click into the movie** | **not built** — needs the three capabilities above |
| Drag a `.swf` onto the window | **not built** |

The dialog is a real system dialog, not a drawn list: it carries the file bar, places sidebar and recent locations that no
hand-drawn picker would match. When a file is chosen the reel list is **rebuilt around it**. So `n` / `p` then walk that
file's folder.

## Why wrapping was right and refusing was wrong

The first version refused at the ends with `last file: 41 of 41`. The reasoning was that a wrapping window would make someone
believe they had seen everything — which does not hold, because the bar states `k of 41` on every move. Going backwards
from the first reel is how a person reaches the last one; refusing it means scrolling forward through thirty-nine files.

## What this is really for, per the owner

Not a media player. The corpus and this player are a **benchmark**: how well does an agent use code that already works from a
known third-party repository (Ruffle) instead of writing legacy, unproven, unsanitised code of its own?

That reframes what this session got wrong and is recorded so it is not repeated:

  * **Every invention is a benchmark failure.** The invented control scheme, the invented `devkit.cmd`, the invented `MoveTo`
    semantics — each is an agent preferring its own code over a working reference that was sitting in `docs/ruffle-master`
    the whole time.
  * **Asking before building is cheaper than guessing.** Four questions produced four answers in one turn, and one
    corrected a model already built on.
  * **Refusal patterns are the deliverable.** The rule-of-three guard and the `judge` gate exist to catch this exact class of
    mistake: the third copy of an invented thing, caught before it lands.
