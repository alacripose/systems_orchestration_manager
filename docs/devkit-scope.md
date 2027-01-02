# The systems orchestration manager's devkit scope

**Owner instruction, verbatim:**

```text
you need your own checkout of it so you don't accidentally descope from it.
```

This directory answers that instruction. The office (`systems_orchestration_manager`) now stands
as its own git checkout on branch `family/lattice-office`. It carries a **pinned copy** of the
family devkit under `devkit/` with the digest recorded at checkout.

## Why a pinned copy and not a symlink

The family already holds two copies of the dev kit, and they have drifted:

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

That is `family-devkits-do-not-drift` in the permanent fixture. The fixture measured that fact
rather than asserting it. Two of the six shared files differ.

The kit a project gets therefore depends on which copy it imported. The popit-shell copy is
the superset. It carries the five modules I use: `ledger`, `prose`, `surface`, `debian` and
`setup_baseline`.

The pinned copy comes from `popit-shell/tools/cua_devkit`, the superset. Its digest sits in
`devkit/PINNED.json`. A kit that moves under this office triggers `devkit-drift`, and the probe
that reads it refuses by name.

## What this changes about my work

Before this checkout, every probe went into a tree with no version control, no branch and no
receipt. That tree defined descoping. Now the office carries:

* a branch, a history and a merge path to GitHub.
* a pinned kit with digest checks, so a drifted kit refuses rather than surprises.
* a probe record that names which kit it ran against.

## What it does not grant

This is not a new devkit, a fork or a competing authority. It is one pinned checkout of the one
kit. Naming the drift lets the family fix it at the source instead of working around it here.
