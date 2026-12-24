# Rule repair recipe: sentence-budget

Branch `emb/t-ember-0011-rule-repair` carries the repair of rule `sentence-budget`. Work stays on `emb/t-ember-0011-rule-repair`.

## The rule

The gate caps each sentence at `18` words. The repair splits long sentences at safe seams. It leaves all other rule counts equal.

## Split rules

- Split at a semicolon only between two clauses. Keep a semicolon that joins list items.
- Split at `, and`, `, but`, `, so` or `, while` only when each side has at least `8` words. Replace the comma and word with a full stop and a capital letter.
- Do not split at `, which`, `, because` or `, if`. These words open subordinate clauses.
- Split one seam at most in one sentence per pass.
- Keep the whole condition in one sentence. A sentence with `only if`, `unless` or `before` keeps its condition and deadline together.
- Reorder a long phrase that sits between subject and verb, or between verb and object, before the split. Reordering keeps every word and every relation.
- Use the tested splitter with an abbreviation guard. It handles `Dr.`, `e.g.`, `U.S.`, initials, a quoted full stop and a decimal such as `v1.2.3`. It keeps an unterminated tail.
- Joining the parts gives the original text. The word list without whitespace stays identical.

## Marker check

Count every marker before the split and count again after the split. Markers are numbers, names, file paths, `blake3:` strings and `T-EMBER-` ids. A falling count prints `LOST` with the marker and exits with a failure code.

The check prints a new marker and shows it for review. The proof run reports `0` lost and `0` new.

## Commit hook rule

The hook reads the checked-in baseline at `probes/T-EMBER-0011/baseline.json` for ticket `T-EMBER-0011`. It applies the family writer and scans each staged prose file with the pinned gate. It compares counts per file and rule.

It refuses a new baseline entry or a higher count with the file and rule named. A lower or equal count passes, so nonzero findings do not refuse a repair.

A missing or unreadable baseline refuses. The hook keeps the pin check and every gate rule. No rule drops, and no new exemption path enters the code.

### Test: lower one count

The wider repair commit passed the hook with `47` files staged and exit `0`:

```
commit-carried: head 53a76658a540f3fad426bb6e0ca0e78ae89b78c7 staged 47
```

### Test: raise one count

The raise test refused with `git-commit-failed`:

```
prose-baseline-refused: file=docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md rule=sentence-budget old=12 new=13
state: refused, prose_files: 1, prose_strings: 43, findings: 27
```

## Before and after counts

The runner walks the same files in the three runs. All three runs use gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`.

| Item | Before `3ca898b6f07d` | After `785159d94fd4` | After final `68391c8feb46` |
| --- | --- | --- | --- |
| `sentence-budget` | `2332` | `2223` | `2223` |
| `paragraph-budget` | `571` | `571` | `571` |
| all findings | `8241` | `8129` | `8129` |
| files walked | `400` | `400` | `400` |
| prose strings | `21728` | `21749` | `21762` |
| baseline files `sentence-budget` | `2332` | `2224` | `2224` |
| ratchet pass `sentence-budget` | `2315` | `2224` | `2224` |

The sentence count is `2223` at `785159d94fd4` and `2223` at final head `68391c8feb46`. The recipe page edits raise the prose string count. The baseline file set shows the same sentence drop.

The drop covers `10` changed files on the hook exemption path and `47` files through the baseline hook. The ratchet reports `ratchet_refused:false`, `higher_count:0`, `new_count:0`.

## Rerun command

Run the runner from the office root. The runner reads branch `emb/t-ember-0011-rule-repair` and writes a run file under `probes/T-EMBER-0011/runs/`.

```
F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe script --file lives/ember/lifestream-restore/probes/T-EMBER-0011/rule_runner.py --ticket T-EMBER-0012
```

Run the ratchet over the repair worktree after the gate scan:

```
python3 lives/ember/t-ember-0011/probes/T-EMBER-0011/ratchet.py
```

The stored baseline is `lives/ember/t-ember-0011/probes/T-EMBER-0011/baseline.json`. The before run is `lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json`.

The first after run is `lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-785159d94fd4.json`. The final after run is `lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-68391c8feb46.json`.

## Debian rerun

The Debian machine ran the recipe after `/mnt/f` served the live office tree.

| Item | Result |
| --- | --- |
| command | `/usr/bin/python3 /mnt/f/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/probes/T-EMBER-0011/rule_runner.py` |
| exit | `0` |
| head | `e0ee4b8a7be1` |
| state | `refused` with baseline findings |
| findings | `8129` |
| files walked | `400` |
| prose strings | `21772` |
| capped | `true` |
| `sentence-budget` | `2223` |
| `paragraph-budget` | `571` |
| gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| run digest | `blake3:8763786d93693a977bce67cc4994bf96da539f7f8f625fff037e97b9e38bd127` |
| ratchet exit | `0` |
| ratchet result | `ratchet_refused:false`, `higher_count:0`, `new_count:0` |

## Paragraph guard

`split_guard` in the split library checks a split before it lands.

A split may lower `sentence-budget` only when it leaves `paragraph-budget` level or lower.

`run_split2.py` and `tools/prose_check.py` call that same function.

The allow test lowers sentences with paragraphs level. The refuse test lowers sentences and raises paragraphs.