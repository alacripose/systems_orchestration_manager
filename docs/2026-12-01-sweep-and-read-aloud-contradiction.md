# 2026-12-01: the sweep rule and the read-aloud rule contradict each other

Found while trying to make the deadlock-classic landing page pass its own check.
Two family rules conflict on the same string, and the page remains stuck behind that conflict.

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

The digest is:

```text
blake3:2f3787be2015
```

The check requires that literal string to appear in the joined copy text.

`prose-fundamentals/tools/family_prose_gate.py`, line 78 and the `read_aloud` path:

```python
TOKEN = re.compile('[A-Za-z]+[0-9][A-Za-z0-9]*')
```

The same joined text runs through `read_aloud()`, which refuses any word carrying a digit as `read-aloud: token`.
`blake3` matches that pattern.

The gate requires the digest string to be present, and then refuses it for being present.
No page can satisfy both rules.
This conflict blocks the deadlock-classic landing page, not bad copy.

## Why this diagnosis is right and not an excuse

I tried the honest workarounds before concluding this:

1. Rewrote the copy to the register, with short UI strings and "Cee Ess Dee Kay thirteen". The `ui-budget` and `read-aloud` refusals cleared, and the sweep refusal appeared.
2. Moved the digest into a hidden data attribute, which a person does not read aloud. The result stayed unchanged, because `check()` validates the composed copy strings, not the rendered HTML. The gate never sees attributes.
3. Confirmed the call path: `write()` calls `prose(texts, pin.get("sweep"))`, and `texts` is `visible(copy)`, the copy dict values. There is no third channel.

## What the resolution should be

The two rules serve different purposes, and the family must state their precedence.

- The sweep rule exists so a state claim carries the measurement it came from. That is the `sweep-unverified-claim` owner ruling.
- The read-aloud rule exists so a screen reader can say the page. A digest is not speech.

Both rules are right.
The fix treats the sweep digest as a value, not copy.

It belongs where the claim lives: an element attribute, a receipt file or a status page.
The gate should check there, not in the strings a person reads.

Concretely, one of:

1. Option one gives `prose.check()` a `surface` argument for the rendered page or a receipt dict. It looks for the digest there and leaves `texts` for the read-aloud pass. That is the smallest correct change.
2. Option two exempts a digest-shaped string from the read-aloud pass. A digest is an identifier, and identifiers are not prose. This option is cheaper, but it weakens the rule that led me to this fault.
3. Option three stops `landing.py` from passing `sweep` when a person reads its copy aloud. It records the digest in its own build receipt, where the family already looks for evidence.

**Option 1 is the one I would file.**
It keeps both rules intact and moves the digest to the channel where it carries evidence.

## State of the page right now

`python tools/landing.py check` refuses with exactly:

```
landing-prose-refused: sweep-unverified-claim: blake3:2f3787be2015 is not on the page;
sweep-unverified-claim: row deadlock-classic is not on the page
```

The `ui-budget` and `read-aloud` refusals are gone.
Those were real copy defects, and the fix cleared them.
The contradiction above remains.

## Not a collision by me, and not Buffy's fault

This fault was in the kit before this session.
I blamed Buffy's hand-written HTML for the blocked landing page.

The real cause is that the kit's two rules disagree.
No amount of well-written copy can settle that conflict.
