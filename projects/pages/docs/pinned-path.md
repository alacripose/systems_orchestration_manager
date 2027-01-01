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

The writer emits the Settings window for each themed page. The window carries the Settings frame, title bar, sections and rows. The theme switch cycles midnight, paper and dawn and stores the choice.

The contour audit still holds after the switch.

```
Writer source:  orchestration-devkit/src/page.rs
Source digest:  blake3:3b6d24f14f603e94995b34ef47099dee1ae38f8b7f3a3e3779b97c9e1bc9eae8
Proof pins:     projects/pages/proof/pages.pins.json
Pins digest:    blake3:6f9429758aaaadcd2a048d866af8762db77221142850cff3ea6c589c6c3eac4f
Writer branch:  wick/land-settings-window-base-0075
Live proof:     https://alacripose.github.io/orchestration-devkit/
```

## Proof pages

The proof pins live in `projects/pages/proof/pages.pins.json`. The emitted pages live in `projects/pages/proof/site/`. Every page passes `page --check`.

## Base look

`docs/settings-window-base.md` records the Settings window parts. Those parts come from the popit-shell sources read through the door.

## Retired copy

The writer walks skip the retired copy path `projects/hero-retarget-workbench-family/landing/`. The copy stays untouched.
