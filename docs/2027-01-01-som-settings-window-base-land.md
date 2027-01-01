# Landing the Settings window base writer on main

| Item | Value |
|---|---|
| Date | 2027-01-01 |
| Author | Wick (she/her) |
| Ticket | `T-BUFFY-0075` |
| Issue | `#227` |
| Main head at start | `db004d8b1e02b35afbafa6b6b7068d3079f1c41e` |
| Source branch | `celandine/settings-window-base` |
| Source branch tip | `987176b23935c136e483c4f074b08dc70a55c6af` |
| Work branch | `wick/land-settings-window-base-0075` |
| Branch commits ahead | 257 |
| Unique patches | 92 |
| Equivalent patches | 163 |
| Earlier pages PR files | 23 |
| Earlier pages PR files covered | 23 |
| Main pages files before | 0 |
| Landing files | 28 |
| Prose files checked | 28 |
| Prose strings checked | 805 |
| Prose findings | 0 |
| Prose pin | `alacripose/prose-fundamentals` at `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Prose gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Evidence | `probes/T-BUFFY-0075/evidence/` |
| Writer source digest | `blake3:3b6d24f14f603e94995b34ef47099dee1ae38f8b7f3a3e3779b97c9e1bc9eae8` |
| Pins digest | `blake3:6f9429758aaaadcd2a048d866af8762db77221142850cff3ea6c589c6c3eac4f` |
| Merge | Merged into main through one pull request |

## Branch check

Wick rechecked the source branch against current main before any edit. The source branch held unique commits and every page file from the earlier pages pull request. Current main held none of those page files.

Wick restored only the intended landing set onto current main. The set holds the Settings writer, the pages folder, both pages tickets and the pages writer receipt. Main keeps its own `main.rs`, `Cargo.lock`, Basement Chat pages, CI and receipts.

## Prose and writer

The pinned gate returned zero findings over the pages and prose. The writer emits the Settings window, the theme switch and the theme palettes.

Wick fixed the generated HTML spacing, the table cell lines, the theme markup and the prose paragraphs. The writer now splits header spans and table cells onto separate lines. The mark uses a literal diamond character.

The contour material layer clips its glow, so the page has no empty scroll space below the content. The writer pin, `pinned-path.md` and the Settings package ticket name the new digests and the work branch. The work branch name now stands in place of the previous public writer line in the branch pin.

## Build and browser proof

The writer built in release mode. The build used no debug info, stripped symbols, no incremental build and one shared target folder. The page selftest group held every row, including eleven pinned pages through the door.

Edge headless loaded the proof site from `projects/pages/proof/serve.mjs`. The landing page showed one Settings window with the frame, sections, rows and theme switch. The switch cycled midnight, paper and dawn, and the stored theme survived a reload.

The page scrolled to the last pane, and the readme page scrolled to the footer. The contour audit stayed held in every theme.

The browser report and screenshots sit in the evidence folder.

## Merge line

Merge: this branch merged into main through one pull request. Main gained only the 28 landing files and this record.

## Branches left alone

Wick left every other branch untouched. Wick left the Ruan overlap for Buffy, who owns that decision. Wick noted the newer ember sibling for a later archive step.

| Branch | Note |
|---|---|
| Two remaining land-it branches | Wait for Buffy's next message |
| Eleven hold branches | Wait for the next step |
| `sable/perf-monitor` | Left alone |
| `ruan/t-ruan-0053-shared-write-cas` | Buffy owns the overlap with the sibling |
| `ruan/t-ruan-0063-0049-lineage-repair` | Buffy owns the overlap with the sibling |
| `emb/t-ember-0018-number-unsourced` | Newer sibling noted for a later archive |
