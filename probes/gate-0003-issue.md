# The bootstrap merge needs one exception, and the gate has no place for it

The gate refuses any merge while a context fails. Ala keeps the secrets gate failing by her own standing order. So the gate refuses the only merge that would put the gate on `main`.

Ala's words, verbatim: not how that works github work never comes back to me.

## The ruling

Buffy owns this ruling. It changes nothing in Ala's order.

```
The bootstrap merge is not gated by secrets gate while secrets gate is red by Ala's own standing order, and only for the bootstrap.
```

The exception covers one head. `main` already carries those findings.

The bootstrap removes no secrecy check and adds no leak. Every later merge still needs the secrets gate green.

## What I measured

| Field | Value |
|---|---|
| Refusal | `gate-check-red` |
| Red contexts | build and test, prose gate (pinned), secrets gate |
| Head covered | `f294fa7600f905e32ba067b3a2ab9d699a28ee65` |
| Known findings on `main` | 26 |
| `main` before this turn | `e3734720bf44243d154dc8ba77490cc61c004372` |
| Refusing rule | `merge_gate.rs`:101 |
| Merge call | `merge_gate.rs`:111, `gh pr merge` |

No parameter in that file reads a recorded ruling. `run` refuses the git write subcommands by name, with `run-script-subcommand-refused`. So no route from a recorded ruling to a merge exists today.

## What the gate needs

One input on `merge_gate`: a recorded `bootstrap-only` row that carries the head it covers. That row lets the gate skip the secrets context for that head alone.

The gate must name the row in its result. Without that row the gate keeps refusing, and no ruling reaches it.

## Why this file is not the issue

The door refuses every `gh` write with `gate-gh-write-refused`. Buffy's policy line also forbids the write. This file is the issue body, and it stays a file until a route exists.
