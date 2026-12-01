# The systems orchestration manager's devkit scope

**Owner instruction, verbatim:** *"you need your own checkout of it so you don't accidentally
descope from it."*

This directory is the answer to that. The office (`systems_orchestration_manager`) is now a git
checkout in its own right, on branch `family/lattice-office`, and it carries a **pinned copy**
of the family devkit under `devkit/` with the digest it was taken at.

## Why a pinned copy and not a symlink

The dev kit exists twice in the family already, and it has drifted:

| | `civilian-restore/tools/cua_devkit` | `popit-shell/tools/cua_devkit` |
|---|---|---|
| `context.py` | present, differs | present, differs |
| `dispatch.py` | present, differs | present, differs |
| `harness.py` | present, differs | present, differs |
| `reproduce.py` | present, differs | present, differs |
| `toolcalls.py` | present, differs | present, differs |
| `__init__.py` | present, differs | present, differs |
| `debian.py` | absent | present |
| `ledger.py` | absent | present |
| `prose.py` | absent | present |
| `setup_baseline.py` | absent | present |
| `surface.py` | absent | present |

That is `family-devkits-do-not-drift` in the permanent fixture, measured rather than asserted.
Two of the six shared files differing means the kit a project gets depends on which copy it
imported — and the popit-shell copy is the superset with the five modules I actually use
(`ledger`, `prose`, `surface`, `debian`, `setup_baseline`).

So the pinned copy is taken from `popit-shell/tools/cua_devkit`, which is the superset, and its
digest is recorded in `devkit/PINNED.json`. A kit that moves under this office is
`devkit-drift` and the probe that reads it refuses by name.

## What this changes about my work

Before this checkout, every probe was written to a tree with no version control, no branch and
no receipt: the definition of descoping. Now:

* the office has a branch, a history and a merge path to GitHub;
* the kit is pinned and digest-checked, so a drifted kit is a refusal rather than a surprise;
* a probe records which kit it ran against.

## What it does not grant

This is not a new devkit, a fork or a competing authority. It is a checkout of the one kit,
pinned, with the drift named so it can be fixed at the source rather than worked around here.
