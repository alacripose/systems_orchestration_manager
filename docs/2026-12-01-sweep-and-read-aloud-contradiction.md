# The sweep rule and the read-aloud rule contradict each other

Found 2026-12-01 while trying to make the deadlock-classic landing page pass its own check.

This is not a copy problem.

It is two family rules that cannot both be satisfied by the same string.

And the page has been stuck behind it.

## The contradiction, exactly

`popit-shell/tools/cua_devkit/prose.py`, lines 42-48:

```python
if sweep:
    digest = str(sweep.get("digest") or "")
    row = str(sweep.get("row") or "")
    if digest and digest not in joined:
        problems.append(f"sweep-unverified-claim: {digest} is not on the page")
    if row and row not in joined:
        problems.append(f"sweep-unverified-claim: row {row} is not on the page")
```

`digest` is `blake3:2f3787be2015`. The check requires that literal string to appear in the
joined copy text.

`prose-fundamentals/tools/family_prose_gate.py`, line 78 and the `read_aloud` path:

```python
TOKEN = re.compile('[A-Za-z]+[0-9][A-Za-z0-9]*')
```

The same joined text runs through `read_aloud()`, which refuses any word carrying a digit as
`read-aloud: token`. `blake3` matches that pattern.

So the gate requires the string `blake3:2f3787be2015` to be present, and then refuses it for being present.

**No page can satisfy both.**

The deadlock-classic landing page is not blocked by bad copy;

it is blocked by this.

## Why this is the right diagnosis and not an excuse

I tried the honest workarounds before concluding this:

1. **Rewrote the copy** to the register (short UI strings, "Cee Ess Dee Kay thirteen").
   Result: the `ui-budget` and `read-aloud` refusals cleared, and the sweep refusal appeared.
2. **Moved the digest into a data attribute** on a hidden element, where a reader is not asked
   to pronounce it. Result: unchanged, because `check()` validates the composed copy strings,
   not the rendered HTML. The gate never sees attributes.
3. **Confirmed the call path**: `write()` calls `prose(texts, pin.get("sweep"))`, and `texts`
   is `visible(copy)` — the copy dict's values. There is no third channel.

## What the resolution should be

The two rules serve different purposes and the precedence must be stated:

- **The sweep rule exists** so a state claim carries the measurement it came from. That is the
  `sweep-unverified-claim` owner ruling.
- **The read-aloud rule exists** so a screen reader can say the page. A digest is not speech.

They are both right. The fix is that **the sweep digest is a value, not copy**: it belongs on the surface that carries the claim (a `data-` attribute, a receipt file, a status page). And the gate should check for it *there* rather than in the strings a person reads.

Concretely, one of:

1. `prose.check()` gains a `surface` argument — the rendered page or a receipt dict — and looks
   for the digest there, leaving `texts` for the read-aloud pass. Smallest correct change.
2. The sweep rule exempts a digest-shaped string from the read-aloud pass, on the grounds that
   a digest is an identifier and identifiers are not prose. Cheaper, but it weakens the rule
   that made me find this.
3. `landing.py` stops passing `sweep` when its copy is read aloud. And instead records the digest in its own build receipt where the family already looks for evidence.

**Option 1 is the one I would file.** It keeps both rules intact and moves the digest to the
channel where it is actually evidence.

## State of the page right now

`python tools/landing.py check` refuses with exactly:

```
landing-prose-refused: sweep-unverified-claim: blake3:2f3787be2015 is not on the page;
sweep-unverified-claim: row deadlock-classic is not on the page
```

The `ui-budget` and `read-aloud` refusals are gone — those were real copy defects and they are
fixed. What remains is the contradiction above.

## Not a collision by me, and not Buffy's fault

This was in the kit before this session. I attributed the blocked landing page to Buffy hand-writing HTML;

the actual cause is that the kit's two rules disagree.

And no amount of well-written copy can settle it.