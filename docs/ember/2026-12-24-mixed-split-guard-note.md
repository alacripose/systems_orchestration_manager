# Mixed split guard note

The T-EMBER-0015 run repaired 143 target files under the active `split_guard`. The 143 files held 129 `no-pb-drop` entries, and 129 entries came from that group. The T-0015 list also held 14 `other-rule` entries.

The mixed pass splits long sentences and breaks paragraphs at topic shifts. Each break lands at a sentence seam.

## Rule

The pass repairs sentence-budget and paragraph-budget together. A sentence drop may never raise the paragraph count. The guard refuses any change that breaks this rule.

## Conditions

A break cannot sit next to a sentence with `only if`, `unless` or `before`. The pass keeps each condition with the sentence it governs. A chunk never cuts a sentence to fit a budget.

## Results

The repair runner accepted 139 files and skipped 4 files with no sentence drop. Those 139 files moved `sentence-budget` from 734 to 503, with 734 before and 503 after. `paragraph-budget` moved from 113 to 18, with 113 before and 18 after.

The same runner read 2223 `sentence-budget` findings before the branch and 1993 after the branch. The drop was 230 findings, from 2223 to 1993, and the pair marks 230 fewer findings.

The same runner read 453 `paragraph-budget` findings before the branch and 358 after the branch. That pair moved from 453 to 358 and records 95 fewer findings.

Total findings moved from 8011 to 7686 under the same runner. That pair shows 8011 before and 7686 after.

Every other rule count stayed equal on the same runner. The before and after runs show the same count for each other rule.

Every accepted change passed `split_guard` with the guard active. The guard gave its answer with each file check.
