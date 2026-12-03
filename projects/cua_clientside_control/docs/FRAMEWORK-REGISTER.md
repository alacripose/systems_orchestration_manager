# The family framework register

Recorded from the owner's note. This shapes new work from now on. **It is not authorization for a
sweeping change** — the owner said so in the same breath.

## The register, verbatim

> with the framework in notes.txt w will no longer author python probes or scripts entirely and edit_files must work through the devkit. The ui must still use the popit-shell contour but use gpui and the linked framework and cua will never be allowed to run through python from there on. The family upgrade will use toast.html from the popit-shell as it's idea but we will also no longer allow raw html ever again from windows or applications, using the families existing openlock shell panorama system alongside the popit-shell 9-slice ui framework.

> that's not an authorization to push a massive sweeping change to the family but it should begin to shape everything from how you work, updating family systems as you work, so when the debian system get's it's upgrade, it can start participating in work with you on another harness.

## The five rules

| rule | replaces |
|---|---|
| no new python probes or scripts | the current probe form: a kept `.py` under `probes/` calling `Dispatch`. That form is now legacy. |
| edit_files must work through the devkit | an editor write that lands beside the kit rather than through it |
| the ui keeps the popit-shell contour and uses gpui | the current web surface substrate |
| cua will never be allowed to run through python | `cua.py` and the Python driver path |
| no raw html ever again from windows or applications | hand-authored html surfaces, including landing pages |

## The boundary, because this is the hard part

Every probe in this office is a Python file, and recording *this* register required one. That is the
boundary crossing, not a contradiction to be argued away:

- probes already written: kept and not deleted; they are the evidence for everything recorded
- new capability in Python: not allowed
- a Python probe **may**: record that the framework is required
- a Python probe **may not**: be the framework

Without that line the register is a sentence everyone agrees with and nobody follows, which is what
happened to the harness-boundary rule before it was given a ratchet.

## What it authorizes

- new work shaped the way these rules describe
- family systems updated as I work, not in a batch afterwards
- the Debian side able to participate on another harness when it gets its own upgrade

## What it does not

- a sweeping migration of the 55 projects to the framework
- rewriting existing probes
- deleting the Python path before the framework carries the work

## The gap, admitted

253 Python probes exist in this office and there is no
C/C++ or gpui surface yet, so the stated future has no artefact in this checkout. That gap is recorded
rather than filled with a Python approximation of the framework.

## The gap, closed: this office is no longer authorized to work outside the devkit

The gap above was admitted on the day it was written. It has since been closed, and the owner made the rule
explicit rather than advisory:

> *"I expect family probes. But they cannot be written in python. You're no longer authorized that kind of call in
> the system orchestration manager repository. Just like any other family project it has to be explicit that you
> are not authorized to do work outside of the new devkit."*

and, on the mechanism:

> *"I said, I expect probes. No raw tool calling in the deepseek harness. That was the purpose of the gate"*

### What that means, in five statements a session can be held to

1. **A family probe is a kept Rust file under `probes/`.** It states what was attempted and what was measured, so
   the diff shows what happened. There are now Rust probes there. The Python files are kept as evidence and are
   not added to.
2. **No raw tool calling.** A read, a write and a command are acts, and an act runs through `runner::Runner`. A
   session that reads a file or spawns a process directly is `work-outside-devkit`.
3. **No Python.** Not a probe, not a script, not `python -c`, not a heredoc. `runner::Runner::judge` refuses a
   `.py` program and refuses a shell outright, so there is no string for a layer to rewrite.
4. **No work outside the office root.** `Runner::inside` normalises the path lexically and refuses anything that
   leaves the root, before it is opened. The refusal is `scope-out`.
5. **A read is an act.** It needs a ticket, and it returns the digest of the bytes read rather than a count of
   files. An unticketed read is `act-not-ticketed`.

### The mechanism, not the promise

The rule is enforced by five refusals in `framework/src/runner.rs`, each proven to fire by its selftest:

| refusal | when |
|---|---|
| `no-probe-declared` | an act with no kept probe file naming it |
| `act-not-ticketed` | an unticketed act, including a read |
| `python-execution-surface-refused` | a `.py` program, anywhere |
| `python-shell-refused` | a shell is named as the program |
| `scope-out` | a path outside the office root |

A rule that says "author probes in Rust" is a rule an agent can skip in one line. A runner that is the only way to
read, write or run is not. That distinction is the whole of this section.

### What was measured before this closed

- 538 Python files in this office, every one legacy
- 314 kit call sites, and **eleven of eighteen kit tools never called once** — counted by calls, not mentions,
  because the first version of that check counted mentions and reported zero
- a commit message that documented the WSL quoting fault was corrupted by that fault: `$v` became a backslash and
  `$(stat ...)` executed under PowerShell, inside the sentence describing it

## Why it points at Debian

> *"so when the debian system get's it's upgrade, it can start participating in work with you on
> another harness."*

Two harnesses, desktop and Debian, working the same projects. That is why the constraint matters beyond
tidiness: a Python-only path cannot be picked up by a second harness with a different runtime.
