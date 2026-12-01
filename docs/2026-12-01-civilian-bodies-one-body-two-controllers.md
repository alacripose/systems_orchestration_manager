# Civilian bodies: what is verified, what is not, and what follows

Third version. The first asserted a GTA VI NPC architecture as fact. The second leaned on a
2019 patent as though it were the modern source, when the game shipped two weeks ago and
post-release reporting exists. Both were rejected by the owner and both were wrong. This
version uses the post-release record and labels every claim with how it was established.

## Verification levels

- **OWNER** — the owner said it. Not checked against anything else.
- **POST-RELEASE** — reporting or interviews about the shipped game, with the outlet named.
- **PRIMARY** — a document read directly this session.
- **UNCONFIRMED** — exists, but nobody has tied it to the shipped game.
- **RETRACTED** — asserted earlier today and found unsupported.
- **INFERENCE** — my reasoning. Not evidence.

## 1. What the owner said

**OWNER:** *"the idea behind civilian bodies is the same as rockstar's rage engine npcs in gta
vi using an expanded and refined version of the player controller."*

## 2. The post-release record

**POST-RELEASE**, from GTA 6 Everything's NPC page (51 facts, 17 attributed to Rockstar,
checked 2026-11-26), plus the outlets it cites:

- Rob Nelson, co-studio head at Rockstar North, told IGN the Wanted system only passes a crime
  to police when **someone sees it or an alarm goes off**, and that dispatch is "extremely
  specific" about what it knows.
- Police hold a **description** built from separate facts: face, clothing, vehicle, whether you
  are armed, and your partner. Each clears independently. Change the outfit and the clothing
  icon clears; keep the hat and the face icon stays.
- Nelson told TGG that Rockstar deliberately ended the old "you lose the cops and they forget
  you" pattern, giving police "a bit more persistent memory". A "hot area" persists on the map
  after you escape.
- **POST-RELEASE**, Digital Foundry (100+ hours): police coordinate — one holds the front while
  two break a locked door; they respond from stations; they need line of sight to identify you;
  a dispatcher reads your description over radio you can listen to.
- **POST-RELEASE**, PC Gamer and the New York Times reporting: **more than 600,000 NPC
  animations**, and personality traits that take "demographic and professional" variables into
  account.
- **POST-RELEASE:** Take-Two CEO Strauss Zelnick said in February 2026 that generative AI has
  "zero part" in GTA 6. Nelson reportedly said the same.

**UNCONFIRMED:** the Take-Two patents on NPC navigation and animation exist. The source page
states plainly that **nobody has confirmed they are in the game.** I read US11684855B2 as
though it were the answer. It is a 2019 filing about road node graphs, and it is not evidence
about the shipped product.

## 3. What this actually establishes, and what it does not

**Established by the post-release record:** NPCs carry **persistent, structured knowledge
about the player** — a description with independent fields, memory that outlives the encounter,
and a hot area that persists. Reactions are differentiated per NPC and per situation. The
animation count is enormous, which is a motion-matching-shaped number: a technique that needs
a huge corpus to search is exactly what 600,000 animations implies.

**Not established:** that NPCs share the player's controller. My source does not say that, and
I could not find a post-release source that does. **The owner's claim remains OWNER.** It is
plausible and it is theirs, and it is not something I have verified, and I will not present it
as if I had.

**RETRACTED:** "An NPC in GTA VI is not a special kind of character. It is the player character,
given input by a different controller." Mine, unsupported, twice.

**RETRACTED:** that US11684855B2 was authoritative for the shipped game.

## 4. What the family can honestly take from this

Not the architecture claim. Three narrower things, each traceable to the record above:

1. **A description is structured, not a blob.** The police description keeps face, clothing,
   vehicle, weapon and partner as *separate fields that clear separately*. The family analogue
   is `dialin.json`, where a civilian has discrete facts (number, package identity, tone state,
   witness status) that go stale independently. That is already how `dialin_witness.state()`
   works: it reports `stale` with a specific reason rather than a single boolean.
2. **Memory must outlive the encounter.** A hot area persists, and police who have your
   description can spot you again later. Family analogue: `calls.json` keeps a closed call, and
   `dialin_witness` keeps a ledger with staleness. The family does not forget a civilian.
3. **Per-NPC differentiation is the goal, not the exception.** The patent's own complaint about
   "NPCs grouped by characteristics [who] perform the same motions", and the shipped game's
   personality traits over demographic variables, both point the same way: uniform bodies are
   the defect. That is the family's position too, and it is why every civilian gets its own
   voice envelope and its own number.

## 5. Motion matching, at the right size

**POST-RELEASE, PC Gamer / NYT:** 600,000 animations. That number only makes sense with a
search over a corpus; you do not author 600,000 transitions.

**INFERENCE:** the family's body has eight presence coordinates and eight authored poses. The
search is the technique; the corpus size is not. `probes/body_motion.py` implements the search
and its determinism is verified by `probes/body_conformance.py`. No network, no mocap, no
borrowed implementation.

## 6. The family-side facts, verified by reading

- **PRIMARY:** `ui/contour.js` is the shape authority. A surface is three layers: `--clip` on
  the paint, `.contour-material` inside it, `.contour-frame` stroked whole as a child.
  `contourInk(width, height)` gives the content inset. `auditSurfaces` refuses a painted
  element without `data-contour` as `surface-not-nine-slice`.
- **PRIMARY:** `window.contour_region(width, height, shape, pad)` is the mask the toast window
  uses; a body masked with it is one outline with the desk at two sizes.
- **PRIMARY:** `contour.json` publishes `controls.plus` with selector `#dpi-up` and radius 0;
  `app_base.PINNED_CONTROL` is `#dpi-up`.
- **PRIMARY:** `ui/controls.css` carries `--control-t-fast: var(--t-fast, 120ms)`.

## 7. The only design claim I am making

**INFERENCE:** a civilian body should carry the three authorities the desk already enforces —
the contour as three layers, the pinned control from `contour.json`, and the desk's motion
token — because a body that does not is a fourth framing authority on a desktop that already
has one. Its pose should be chosen by a search over state, not at random.

That argument needs no game to be true. It follows from the family's own gate, and the game
material only supplied a direction, not a license.
