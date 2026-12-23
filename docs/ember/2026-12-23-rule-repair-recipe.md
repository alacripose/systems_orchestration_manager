# Rule repair recipe: sentence-budget

Branch `emb/t-ember-0011-rule-repair` carries one repair of rule `sentence-budget` only. The repair uses safe seams that keep meaning and markers. Work stays on `emb/t-ember-0011-rule-repair`.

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

## Before and after counts

The runner walks the same files and reads the same prose strings in both runs. Both runs use gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`.

| Item | Before | After |
| --- | --- | --- |
| `sentence-budget` | `2332` | `2315` |
| `paragraph-budget` | `571` | `571` |
| all findings | `8241` | `8224` |
| files walked | `400` | `400` |
| prose strings | `21728` | `21728` |

The drop covers `10` changed files on the hook exemption path. The hook refused the wider set of `57` files with `git-commit-failed` because the branch carries other prose findings.

The stored baseline holds counts per file and rule. It refuses a new entry or a higher count. Regeneration keeps the smaller count for each entry.

## Rerun command

Run the runner from the office root with ticket `T-EMBER-0011`. The runner reads branch `emb/t-ember-0011-rule-repair` and writes a run file under `probes/T-EMBER-0011/runs/`.

```
F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe script --file lives/ember/lifestream-restore/probes/T-EMBER-0011/rule_runner.py --ticket T-EMBER-0011
```

Run the ratchet over the repair worktree after the gate scan:

```
python3 lives/ember/t-ember-0011/probes/T-EMBER-0011/ratchet.py
```

The stored baseline is `lives/ember/t-ember-0011/probes/T-EMBER-0011/baseline.json`. The before run is `lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-3ca898b6f07d.json`. The after run is `lives/ember/lifestream-restore/probes/T-EMBER-0011/runs/emb__t-ember-0011-rule-repair-71c5ffc79ce7.json`.
