# Two devkit-level rules, as guards that fire before work moves

Owner, 2026-12-04:

> *"a new devkit level rule: family projects must always comes with a one click cmd or executable for their snd the rule
> of three must be a feature guard that works in place before things start moving on the mcp kit"*

Both are implemented in `mcp::judge`, the gate every act passes through, so they refuse **before** an act runs rather than
being reported after it.

## Rule 1 — a family project carries a one-click executable

**The refusal:**

    judge --candidate projects/nvbridge/src/lib.rs --ticket T-1
    { "held": false,
      "refusal": "launcher-absent",
      "detail": ".../projects/nvbridge has no one-click launcher (.cmd/.bat/.exe/.sh) at its root" }

**What counts as the executable.**

A file at the project root with extension `cmd`, `bat`, `exe` or `sh`.

Not an executable buried in the tree — one click is the point.

So the file has to be where a person can click it.

**The subject is a family project, not every path.**

The first version applied the rule to any directory holding an `AGENTS.md`, which includes the office root.

And it refused `src/contour.rs` with `launcher-absent` — breaking an unrelated selftest row about judging a typed act.

That guard was working correctly on the wrong subject.

It is scoped now to a root directly under `projects/`, which is where a family project lives in this office.

**The executable is the flash player, and that corrected a mistake.**

The first thing written to satisfy this rule was `devkit.cmd`, a wrapper that ran `devkit-example selftest`.

The owner rejected it in one sentence: *"you started inventing bullshit when the executable should have been the flash player we've been working on"*.

That was right — a shell script wrapping an operator tool is not a project's entry point, it is a shortcut to a test.

So the player is now its own binary, `orchestration-devkit/src/bin/swf_player.rs`:

    [[bin]]
    name = "swf-player"
    path = "src/bin/swf_player.rs"

It shares `src/player.rs` through `#[path = "../player.rs"]` so there is one window implementation and not two. Built,
`swf-player.exe` is 12 MB, runs standalone, and with no argument says what it needs rather than opening a blank window:

    REFUSED swf-file-absent: the player needs a path to a .swf
      swf-player <file.swf>
      space  play or pause     right  step one frame
      r      restart           n / p  next or previous file in the folder

A copy sits at `projects/swf-cell-runtime/swf-player.exe`, so the project carries its own player and the rule passes:

    launcher projects/swf-cell-runtime/src/shape.rs
    { "held": true, "launcher": "swf-player.exe",
      "detail": ".../projects/swf-cell-runtime carries a one-click launcher" }

`devkit.cmd` was deleted. It never should have existed.

## Rule 2 — the rule of three is a guard, not a note

**The registry** is `orchestration-devkit/evidence/patterns.txt`, one `<pattern> <count>` per line, beside the kit's own
evidence because the rule is devkit-level rather than any one project's.

**Recording an instance:**

    note "a colour count used to answer three different questions"
    { "count": 1, "refuses_next": false }
    note "a colour count used to answer three different questions"
    { "count": 2, "refuses_next": true }

**The refusal, on the act that would be the third copy:**

    judge --candidate "src/a colour count used to answer three different questions.rs" --ticket T-1
    { "held": false,
      "refusal": "third-instance-undeduplicated",
      "detail": "... is instance 2 of pattern \"a colour count used to answer three different questions\";
                  the rule of three requires the duplication be removed before more work depends on it" }

And an unrelated candidate still passes, which is the other half of a guard being correct:

    judge --candidate projects/swf-cell-runtime/src/shape.rs --ticket T-1
    { "held": true, "refusal": null }

**Why an instance is recorded and not inferred.**

Nothing here scans source and counts similar functions.

A scanner would refuse work for incidental resemblance.

And a guard that fires wrongly is a guard people route around — which is exactly how the rule of three got skipped while it was only prose.

The count is a record of what a session observed, and the limit is stated rather than hidden.

**Pattern names are normalised** — lowercased, whitespace collapsed — so two sessions naming one pattern slightly
differently do not each get a private count of one and never reach the third.

## Reachability, which the gate needed anyway

Neither rule was usable when first written, because `judge`, `launcher` and `note` existed only on the signed MCP surface and had no command-line arms.

A gate a person cannot ask is a gate they work around.

All three now dispatch from `devkit-example`, calling the same `mcp::call` the surface calls.

So there is one implementation of each refusal.

## Verified

    devkit-example selftest          122/122 held
    swf-cell-runtime library tests    30/30

The two new selftest rows are `the-launcher-rule-answers-by-name` and `the-third-instance-guard-counts-without-refusing-unrelated-work`. The second asserts both directions — a pattern notes. And an unrelated candidate still passes — because a guard that refuses everything would satisfy a one-directional test.