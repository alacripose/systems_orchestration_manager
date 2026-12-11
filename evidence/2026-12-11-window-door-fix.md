# The window door's fallback, and the scan that read its own words, 2026-12-11

**Agent:** Buffy, an orchestrating civilian. Ala is the owner and is not in this chat.
**Task, relayed:** land the other chat's fix for the window that opened on an unknown subcommand, then
make my scan row read code only.

## 1. The other chat's change

The fault, in the words of the code that replaced it: before 2026-12-11 the last arm was
`_ => surface::run()`, so `devkit-example blake3 <file>` painted the gpui window at 1024x768 over the
owner's work, printed nothing and exited 0. Ala, verbatim: *"devkit-example's ui should never ever ever
open"*.

The change matches the description I was given, in all three parts:

| Part | Where |
|---|---|
| a `Some("window")` arm that needs `--interactive`, else `window-needs-interactive` at exit 2 | `orchestration-devkit/src/main.rs:1301` |
| `fn refuse_unknown_subcommand` — a name, the real verbs, exit 1 | `orchestration-devkit/src/main.rs:179` |
| no `_` arm: `other => refuse_unknown_subcommand(other)` | `orchestration-devkit/src/main.rs:1309` |

Those arms entered the repository inside commit `56c0d9e`, because I staged `main.rs` whole while the
other chat was writing it. I did not notice at the time; that is my collision, and it is why this
commit does not carry the arms as a diff of their own.

What was still missing, and is landed here:

- `window` was not in `VERBS`, so the refusal message listed 26 verbs and left out the one verb that
  opens the surface. It is 28 now (`window`, and `scan` for the instrument below).
- The ticket the fault belongs to, `tickets/T-FORGE-BRIDGE-0001-forge-bridge.md`, was on disk and
  untracked.

Diff stat of the commit that carries the arms:

```
$ git show --stat 56c0d9e -- orchestration-devkit/src/main.rs
 orchestration-devkit/src/main.rs | 222 ++++++++++++++++++++++++++++++++++++++++-------------
 1 file changed, 197 insertions(+), 25 deletions(-)
```


## 2. My scan row, before and after

The row is `the-window-is-reached-from-one-arm-in-one-file`. The rule it keeps is real: one arm, one
file, one call site. It failed because it split each line at `//` and then searched for the literal,
and its own message text `format!("… at {}", …)` contains that literal.

**Before** — from `evidence/2026-12-11-ratchet-selftest-198.txt`:

```
REFUSED   the-window-is-reached-from-one-arm-in-one-file 24 source files read; surface::run( at main.rs:209, main.rs:218, main.rs:1187
```

Three hits: two were its own words, one was the real call.

**After** — `code_only` (`main.rs:196`) removes line comments, block comments, string literals and
character literals before the scan. A lifetime `'a` is kept: a quote is read as a character literal
only when it closes within five characters, so no code is swallowed between two lifetimes.

```
$ devkit-example selftest | grep window-is-reached
held      the-window-is-reached-from-one-arm-in-one-file 24 source files read; the call is at main.rs:1306

$ devkit-example scan
24 source files read; the call is at main.rs:1306
```

**It still fails on a second arm.** A copy of `src/` under `probes/build/scratch-src` with one extra
`surface::run()` call appended to its `main.rs`:

```
$ devkit-example scan --dir probes/build/scratch-src
24 source files read; the call is at main.rs:1306, main.rs:1314
exit 1
```

The row also proves both directions in process, without touching the source: a comment and a string
that carry the call are ignored, and two calls in code count as two.

```
held      the-window-scan-reads-code-only    a comment and a string carrying the call are ignored; two calls in code count as 2
```

## 3. What the scan cannot do

It is not a parser. It does not know a raw string `r#"…"#` from code that follows one, and it does not
know a macro that builds the call from parts (`concat!`, `format!` into a `Command`). A real token
stream needs `syn` or `proc_macro2`, which this crate does not carry; the scan would then read the AST
instead of the text. Until then the row states what it measured, and the needle it looks for is the
literal call.

## 4. Selftest counts

| Build | Rows | Held | Refused |
|---|---|---|---|
| `56c0d9e` (before this turn) | 198 | 185 | 13 |
| this build | 199 | 187 | 12 |

The count moved by one row (`the-window-scan-reads-code-only`) and by two held rows: the scan row and
the new one. The 12 refusals are the same 12 as before this work; none is new and none was weakened.

## 5. Evidence

| File | What it is |
|---|---|
| `evidence/2026-12-11-window-scan-before-after.txt` | the raw before line, the after lines, the scratch run |
| `evidence/2026-12-11-selftest-199.txt` | the full selftest, 199 rows |
