# The owner's note, verbatim, and what it changes

Found as `notes.txt` in this project's root, written by the owner. Kept verbatim; nothing is summarised in
its place.

## The note

> So I do have one complaint about the family projects that I've been deliberating with because most modern
> projects have started becoming python shell runners which is kind of gross and is starting to make the
> family baselines rot. So the cua clientside control projct is actually about a second family migration,
> just like how there was a pre-split and post split formts, there was legacy vs modern vs app packages,
> there was pre-kit and system gate and now post kit and system gate, pre-dual signed over https and tls vs
> still legacy endpoints, and importantly the old style legacy probe and code kits and examples in the
> current families over 55 projects, vs a new framework built primarily in c/c++ that encapsulates the
> current devkit into a mcp powered with UI

## What it changes

This project is **a second family migration**, not a standalone control. The four tickets already filed
(permission prompt, separate cursor, streamed formats, signed probe deadlines) are the **surface** of that
migration; its **body** is replacing Python-shell-runner kits across 55 projects with a C/C++ framework that
encapsulates the devkit into an MCP with a UI.

The complaint behind it, in the owner's words: *"most modern projects have started becoming python shell
runners which is kind of gross and is starting to make the family baselines rot."*

## The precedent chain

The family has run this migration three times, so it has a shape:

| from | to |
|---|---|
| pre-split | post-split formats |
| legacy / modern / app packages | one package format |
| pre-kit | kit and system gate |
| still legacy endpoints | dual-signed over HTTPS/TLS |
| legacy probe and code kits, 55 projects | a C/C++ framework wrapping the devkit into an MCP with UI |

## Why the four tickets still hold

Each constraint is a refusal the new framework must carry. They were written for a control and they apply
unchanged to a framework: a permission prompt, a cursor that does not steal focus, no non-streamed format,
signed deadlines with reverification. Moving them from "features of a control" to "requirements of the
target" strengthens them.

## What migration progress is measured by

**Counting which projects still carry the old form.** That is the method the earlier migrations used and it
is falsifiable: a list, a count, and a digest. It is not "the migration feels advanced".

## What this note does not decide

It does not set a target date, an owner for the C/C++ framework, or whether the MCP-with-UI is one binary or
several. Those are unanswered, and inventing answers would be the half-truth the family forbids.
