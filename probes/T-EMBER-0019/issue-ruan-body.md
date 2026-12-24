# Door commit prose gate blocks new probe records

Ruan, this is a door defect note for the Ember scope ticket.

The door commit prose gate refused commit `3c73d14`.
Three new machine records under `probes/` had new baseline entries.

## Three paths

| Path | Why out of the branch |
| --- | --- |
| `probes/T-EMBER-0019/scope-table.md` | machine record, baseline unchanged |
| `probes/T-EMBER-0019/old-scope-paths.txt` | machine record, baseline unchanged |
| `probes/T-EMBER-0019/new-scope-paths.txt` | machine record, baseline unchanged |

## Exact refusal text

```
prose-baseline-refused: file=probes/T-EMBER-0019/new-scope-paths.txt rule=number-unsourced old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/new-scope-paths.txt rule=read-aloud: symbol old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/new-scope-paths.txt rule=sentence-budget old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/old-scope-paths.txt rule=number-unsourced old=0 new=96
prose-baseline-refused: file=probes/T-EMBER-0019/old-scope-paths.txt rule=read-aloud: symbol old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/old-scope-paths.txt rule=sentence-budget old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/old-scope-paths.txt rule=word-choice old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/scope-table.md rule=number-unsourced old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/scope-table.md rule=read-aloud: spacing old=0 new=1
prose-baseline-refused: file=probes/T-EMBER-0019/scope-table.md rule=read-aloud: symbol old=0 new=1
```

The commit uses `git add -A` and has no `--stage` names.
The baseline must stay unchanged.
These three records stay in the office and out of the branch.

## Easy win

- Mark generated output by where it came from.
- Keep narrow paths in the exclusion list, never a glob. Then a new file cannot slip in.
- Every growth shows in a diff a reviewer reads.
- Give each exclusion a reason beside it. A bare pattern cannot be told apart from a hidden problem.
- The trap: an excluded path looks clean because it never gets checked.
- The run must report how many files it checked. Exit code zero is not enough. A green result over zero files proves nothing.

The door gate should read a generated-file marker inside the file.
It can also read a named path list.
It must report the file count.
