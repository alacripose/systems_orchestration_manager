# CLASSIC-0001: the landing page writer carries page standards

Status: open. Owner work, named 2026-12-07. Not started through an authorised door.

Project: `deadlock-classic`. Writer: `tools/landing.py`. Page: `site/index.html`.

## Why this exists

The writer already refuses bad copy. It checks the pins, the family prose register, the machine
reading, the asset digests and the sweep. What it does not check is the **page**. Those are the
shapes that turn generated HTML into the thing the owner's gist calls UI slop. So the page passes
every gate it has and still ships six of the nine smells.

Measured 2026-12-07, before any change, with `python tools/landing.py check`:

```
landing page is the family look rendered from its pins
```

Measured against the new rules on the same page:

```
landing-eyebrow-present: S1-no-eyebrow
landing-index-present: S2-no-index-furniture
landing-context-leak: S3-no-context-leak
landing-badge-on-normal-state: S4-badge-only-for-exception
landing-motion-unmotivated: S5-no-unmotivated-motion
landing-ground-gradient: S6-flat-ground
```

That contrast is the ticket. A green gate and a slopped page in the same run.

## The standard, as a register the writer reads

New file `site/landing-standards.json`, schema `deadlock-classic.landing-standards/1`. One rule
per machine check. A rule names itself, the standard in one sentence, the check, and the refusal
code. Editing that file is how a rule is updated. `check` refuses while the recorded page is
older than the register.

| id | standard | refusal |
|---|---|---|
| `S1-no-eyebrow` | a heading is not preceded by a decorative label | `landing-eyebrow-present` |
| `S2-no-index-furniture` | a card carries no number declared as a series | `landing-index-present` |
| `S3-no-context-leak` | no visible string names the build, host, test count or evidence stack | `landing-context-leak` |
| `S4-badge-only-for-exception` | an emphasised state is one the register calls exceptional | `landing-badge-on-normal-state` |
| `S5-no-unmotivated-motion` | hover and motion attach to a thing a person can act on | `landing-motion-unmotivated` |
| `S6-flat-ground` | the page ground is one flat colour | `landing-ground-gradient` |
| `S7-no-emoji` | no emoji stands in for an icon or a word | `landing-emoji-present` |
| `S8-every-string-attributed` | every visible string comes from a copy key or a pin row | `landing-string-unattributed` |
| `S9-sweep-is-a-value` | the sweep digest rides as data, never as spoken copy | `landing-sweep-absent` |

## What the page has to change to hold them

1. Remove every `.eyebrow`. The build section renders the same string twice, once as an eyebrow
   and once as its `h2`. The status, download and FAQ sections carry a label above a heading that
   already says it.
2. Remove the card index. `01` to `04` is furniture, not order a reader needs.
3. Delete the machine section. `cua-driver answered, and the Axis returned 200`, `TLS is on` and
   `176 unit tests cover the tool suite` are the development stack leaking into a player's page.
4. The sweep stays. It becomes the hidden `data-sweep-digest` and `data-sweep-row` only, which is
   where `S9` checks it.
5. State cells become plain words. Only `partial`, `missing`, `expired` and `refused` get the
   attention colour, because only those are exceptional. `built`, `run`, `published` and `applied`
   are normal and are not badges.
6. The ground becomes `var(--ink)`. The radial gradient is an unmotivated light source. The
   nine-slice panel material stays, because that is the family contour and not decoration.
7. Remove `.surface:hover`. A contour frame that lights up on hover promises an action the card
   does not have. Keep hover on links, buttons and `summary` only.
8. Every visible string moves into `compose()`. `Deadlock`, `Classic`, `Four lanes, one old patch`,
   the table headers, `GitHub` and the terminal bar name are literals today. No rule can update
   them, and the attribution check cannot see them.

## The check that makes attribution real

`S8` renders the page a second time with a sentinel in every copy value. Every visible string must
then contain a sentinel, or match a string the pins supplied. A literal fails the rule and the
refusal names its line. Without this, a rule can be updated and the page can keep the old words.

## The rebuild path

The writer needs a `--rebuild` mode. It regenerates the page from the recorded machine reading,
because the machine probe is not always reachable. It must refuse unless the recorded gate held.
It must also record `reading.source = recorded`, so nobody mistakes it for a fresh probe.

The draft on disk has a defect here. `rebuild()` calls `write(reading)`, and `write()` refuses a
reading whose `state` is not `held`. The recorded reading has no `state` key, so the draft refuses
with `landing-machine-absent: []`. The fix is to check the stored gate and set the state from it,
not to invent it.

## Acceptance

- `python tools/landing.py --rebuild` writes `site/index.html` and `site/landing-copy.json`.
- `python tools/landing.py check` prints the held count and the register digest.
- Editing one rule in `site/landing-standards.json` makes `check` refuse `landing-standards-stale`
  until the page is rebuilt.
- `python -m unittest discover -q` includes a test per rule. It fails when the rule is removed or
  the violating markup is planted. The repo has no landing test today.
- `python tools/prose_check.py` reports no finding for `site/index.html`.
- The page is still generated. No hand edit.

## The draft that exists, and its standing

A draft of all of this is on disk in the checkout. It was written outside the harness on
2026-12-07 and is therefore unrun. Its three files are named with digests in
`docs/2026-12-07-work-outside-devkit-reconciliation.md`. It fails its own gate because its rebuild
path has the defect above. Adopt it through an authorised act and fix that defect, or discard it.
Do not treat it as a result.
