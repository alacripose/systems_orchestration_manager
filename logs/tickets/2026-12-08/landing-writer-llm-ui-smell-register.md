# Landing writer: finish the LLM-UI-smell register the gist defines

**Repository:** `alacripose/deadlock-classic` (measured: `git -C F:/Documents/deadlock-classic remote -v` → `https://github.com/alacripose/deadlock-classic.git`)

## Owner direction, verbatim (2026-12-08)

> "looking at the deadlock classic page and make sure the landing page writer meets a few specific standards that I need to outline so evidence can be located and updated for rules"

> "Landing pages are devkit generated: landing pages are built by the devkit and cua system with the family look and the full family prose registers, not hand-authored html"

The standards the owner points at are the gist at `https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb` — *LLM UI Smells & How to Avoid Them*, fetched 2026-12-08 11:23Z, **10,250 bytes / 129 lines**, sha256 `4f94db0285b3905b201250fd84bf1df88824e6ed69b26076d910746c356f5011`.

The writer already cites that gist as its register source (`site/landing-standards.json` → `"source": "https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb"`, `"measured": "2026-12-07"`). This ticket is about what the gist defines and the register does **not** yet carry.

## What is measured today

`python tools/landing.py check` (run 2026-12-08 on this checkout) — exit 0:

```
landing page is the family look rendered from its pins
11 standards held, register sha256:10b3d43984dc2940b283bfae4d882f9a7b3067641b8c31054345ac209a9021db
```

The eleven held rules, each naming the refused check and the file:line it read:

| Rule | Gist section it encodes |
|---|---|
| `S1-no-eyebrow` (refusal `landing-eyebrow-present`) | §3 Smell 1 — Monospace "Eyebrows" & Tactical Furniture |
| `S2-no-index-furniture` (refusal `landing-index-present`) | §3 Smell 1 — `01 — FUNCTION` series numbering |
| `S3-no-context-leak` (refusal via `words` list: `axis`, `blake3`, `cua`, `devkit`, `digest`, `family`, `heartbeat`, …) | §3 Smell 2 — Context Leakage in Copy & Headers |
| `S4-badge-only-for-exception` (`states.exceptional = ["partial","missing","expired","refused"]`) | §3 Smell 3 — Pulsing Badges & Fake Telemetry |
| `S5-no-unmotivated-motion` | §1 The Motivated Move; §4 Motivation row |
| `S6-flat-ground` | §3 Smell 4 — Generic Purple / Aurora Monoculture |
| `S7-no-emoji` | §3 Smell 6 — Emoji & Icon Over-Decoration |
| `S8-every-string-attributed` | §4 Leakage row |
| `S9-sweep-is-a-value` (`data-sweep-digest`, `data-sweep-row`) | §3 Smell 2 — a digest is a value, not prose |
| `S10-plain-copy` (`words`: `cutting-edge`, `elevate`, `empower`, `intuitive`, `next-generation`, `seamless`, `streamline`, `supercharge`, `transform`, `unleash`, `unlock`) | §3 Smell 7 — Performative Marketing Copy; §4 Copy Voice row |
| `S11-no-card-grid` (`<div class="grid">` runs, `min: 3`) | §3 Smell 5 — "Fingernail" Cards & Card Inception |

### The two gaps, measured against the gist

1. **Smell 8 — "The Second-Order 'Tasteful AI' Trap" is absent.** The gist names it at §3 Smell 8: *"Background: Warm oatmeal / cream paper (`#FBF9F5`), Typography: High-contrast editorial serif (Fraunces, Playfair, Cormorant) paired with JetBrains Mono, Accents: Terracotta, clay, or sage green, Decorative double slashes (`//`) on tech headings"*, fixed by *"Match the design language to the actual medium and problem domain."* No rule id covers a cream-paper ground, an editorial serif pairing or terracotta/sage accents; `S6-flat-ground` refuses gradients, not the indie-hacker palette, and `S2-no-index-furniture` refuses numbering, not `//` on headings.
2. **Smell 5's "fingernail" notch is absent.** `S11-no-card-grid` counts `<div class="grid">` runs (`min: 3`); the gist's actual smell is *"Cards featuring a curved notch or colored pill tab sticking out of the top edge ('fingernails')"*. A page with one notched card and no grid passes S11.

### The evidence-locator gap the owner named

`site/landing-standards.json` records `id`, `rule`, `check`, `max`/`words`, `refusal` — a rule does not carry where in the gist it comes from, so an owner updating a rule has to search the gist by hand. The check output does name `file:line` at refusal time (e.g. `site/index.html:1-250`, `site/landing-copy.json:1-1185`), which is the "evidence can be located" half;

the "and updated for rules" half has no anchor.

## Acceptance gates for this ticket

1. **Rule gate** — `site/landing-standards.json` carries `S12` for gist §3 Smell 8 and `S13` for gist §3 Smell 5's notch, each with a `refusal` code, and `python tools/landing.py check` refuses by those names when a page carries the smell.
2. **Anchor gate** — every rule carries the gist section it comes from (a `gist` field naming the section, e.g. `§3 Smell 8`), so a rule can be updated from the gist without searching it, and the register's own digest moves when a rule changes.
3. **Negative test gate** — removing a page element that satisfies a rule, or adding the smell, makes `check` fail; a rule that only asserts the page exists does not satisfy this gate.
4. **Generation gate** — the page is still produced by `tools/landing.py` from pins; a hand-edited `site/index.html` is refused (`landing-pages-are-devkit-generated`).
5. **Held count gate** — `check` reports 13 standards held with the same exit-0 behaviour and a new register digest, not a hand-written count.

## Evidence paths

- `F:/Documents/deadlock-classic/tools/landing.py` — the generator and its `check`
- `F:/Documents/deadlock-classic/site/landing-standards.json` — 3,486 bytes, `schema: deadlock-classic.landing-standards/1`, 11 rules, `source` = the gist
- `F:/Documents/deadlock-classic/site/landing.json`, `site/landing-copy.json`, `site/index.html` — pins and rendered page
- `F:/Documents/systems_orchestration_manager/projects/basement-chat/contract/references/gist-llm-ui-smells.md` — the fetched gist, sha256 `4f94db0285b3905b201250fd84bf1df88824e6ed69b26076d910746c356f5011`
- `https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb` — §1, §3 Smells 1–8, §4 checklist, §5 summary rule
- `F:/Documents/systems_orchestration_manager/logs/authority/2026-12-01-owner-work-becomes-a-github-ticket.jsonl`

## Open questions the registers do not answer

1. Smell 8 is a *positive* palette judgement (what ground, serif and accent are acceptable), not a word or a count. Should S12 refuse the named `#FBF9F5`/terracotta/sage/editorial-serif combination by value, or assert the family web-dark tokens (`#0c0e11` ground, one gold attention) as the only admitted palette?
2. Should the gist's §4 checklist become the page's own visible audit table, or stay a generator-side register only?

## Status

Opened 2026-12-08. Eleven rules held; two gist smells and the per-rule gist anchor are the work.

No page was changed by this ticket.