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

The writer emits the Settings attributes and theme roles from pins. Two themes produce two different pages. The theme switch changes the theme and stores the choice.

The contour audit still holds after the switch.

```
Writer source:  orchestration-devkit/src/page.rs
Source digest:  blake3:15810b06b7b0cce24fbfd10d5b577b1be29b1d9911b6d8d7ab089ef57db3393b
Proof pins:     projects/pages/proof/pages.pins.json
Pins digest:    blake3:6bc880ec800ffa2b406886f2fa74a646c9b5a5a89a8ec3bd41e0980a324e2fa9
Public writer:  alacripose/orchestration-devkit commit 14a5627b75e038b8c2886943fe5a067677aa20cc
```

## Proof pages

The proof pins live in `projects/pages/proof/pages.pins.json`. The emitted pages live in `projects/pages/proof/site/`. Every page passes `page --check`.

## Proving repo

The proving repo is the deadlock-model-forge checkout at `C:/Users/ala/Documents/deadlock-model-forge`. Its remote is `alacripose/hero-retarget-workbench`. Its pages workflow fetches the pinned public writer, emits and checks the pages, and publishes them.

## Open work

- The deadlock-model-forge workflow and its live address need final proof.
- The office selftest page group reports four refusals in a separate working copy. That copy lives under `projects/hero-retarget-workbench-family/landing/`.
