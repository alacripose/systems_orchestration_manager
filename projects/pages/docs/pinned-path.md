# Pinned path

The writer pin has two parts. The first part is the digest of the writer source. The second part is the digest of the pins file.

`writer-pin.json` records both digests. A repo CI fetches that pinned writer revision. It emits every page from the pins file.

CI checks each page and audits the contour. It publishes the emitted bytes.

## Pages in the set

- landing page
- build page
- status page
- FAQ page
- readme page

## Theme case

The writer emits the Settings window for each themed page. The window carries the Settings frame, title bar, sections and rows. The theme switch cycles midnight, paper and dawn. It stores the choice.

The contour audit still holds after the switch.

```
Writer source:  orchestration-devkit/src/page.rs
Source digest:  blake3:43f6430576e74e3d736aed5998db3a586350a1292a5fa1a0fa40aa4f55e7a974
Proof pins:     projects/pages/proof/pages.pins.json
Pins digest:    blake3:efe1dd34ddf954eaa95123db4b8ee8c1b8e43c833da0a40714d5cdd140374fdb
Public writer:  alacripose/orchestration-devkit commit 6aa1315
Live proof:     https://alacripose.github.io/orchestration-devkit/
```

## Proof pages

The proof pins live in `projects/pages/proof/pages.pins.json`. The emitted pages live in `projects/pages/proof/site/`. Every page passes `page --check`.

## Base look

`docs/settings-window-base.md` records the Settings window parts. Those parts come from the popit-shell sources read through the door.

## Retired copy

`projects/hero-retarget-workbench-family/landing/` is retired. The writer walks skip it. The copy stays untouched.
