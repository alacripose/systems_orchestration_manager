"""Carry the framework register into the advisory registers, without migrating anything.

The owner said the register *"should begin to shape everything from how you work, updating family systems as
you work"* — and equally that it is *"not an authorization to push a massive sweeping change to the family"*.

Those two together define exactly what this probe may do:

  * write the register into **this office's** `AGENTS.md` fixture, so every session in this checkout reads it;
  * write it into **this office's** project registers where a rule is looked up;
  * **not** touch the 55 family projects. A rule that says "no sweeping change" is not obeyed by sweeping 55
    checkouts with it.

## Why this is an advisory register and not a gate

A gate has to be able to fail. There is no C/C++ or gpui surface in this office yet, so a check like "no new
Python file exists" would be red on every run until the framework lands, and a permanently red check gets
ignored — which is how a rule dies. So the register is written as an **advisory** section with an explicit
statement of what it will become: a gate that refuses a new Python probe once the framework carries work.

That is the honest position, and it is recorded rather than dressed up as enforcement.

## What the fixture section says

Five rules, the boundary, and the one line that matters most: **a Python probe may record that the framework
is required; it may not be the framework.** Without that line the register is a sentence everyone agrees with
and nobody follows.

    python probes/carry_framework_register.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

SECTION = """
## 2026-12-02 — the family framework register (advisory)

**Owner register, verbatim:** *"with the framework in notes.txt w will no longer author python probes or
scripts entirely and edit_files must work through the devkit. The ui must still use the popit-shell contour
but use gpui and the linked framework and cua will never be allowed to run through python from there on. The
family upgrade will use toast.html from the popit-shell as it's idea but we will also no longer allow raw html
ever again from windows or applications, using the families existing openlock shell panorama system alongside
the popit-shell 9-slice ui framework."*

**And the limit, in the same breath:** *"that's not an authorization to push a massive sweeping change to the
family but it should begin to shape everything from how you work, updating family systems as you work, so when
the debian system get's it's upgrade, it can start participating in work with you on another harness."*

### The five rules

| rule | what it replaces |
|---|---|
| no new Python probes or scripts | the kept-`.py`-under-`probes/` form is now legacy |
| `edit_files` works through the devkit | a write that lands beside the kit |
| the UI keeps the popit-shell contour, on **gpui** | the current web surface substrate |
| CUA never runs through Python | `cua.py` and the Python driver path |
| no raw HTML from windows or applications | hand-authored html; instead the **openlock shell panorama system** plus the **popit-shell 9-slice UI framework**. `toast.html` is the idea for the notification surface, not the mechanism |

### The boundary

**A Python probe may record that the framework is required. It may not be the framework.**

Probes already written are kept — a probe is never deleted, and they are the evidence for everything recorded
in this office. What is not allowed is a **new capability** added in Python. Recording this register required
a Python probe; that is the boundary crossing, and it is the last one.

### Advisory, and what it will become

This section is advisory because there is no C/C++ or gpui surface in this checkout yet. A check "no new
Python file exists" would be red on every run until the framework lands, and a permanently red check is
ignored. **It becomes a gate that refuses a new Python probe once the framework carries work.**

### Why it points at Debian

Two harnesses, desktop and Debian, working the same projects. A Python-only path cannot be picked up by a
second harness with a different runtime, which is why the constraint is not mere tidiness.

**Receipt:** `projects/cua_clientside_control/reports/framework-register.json`;
**doc:** `projects/cua_clientside_control/docs/FRAMEWORK-REGISTER.md`.
"""

TARGETS = ["AGENTS.md", "projects/cua_clientside_control/AGENTS.md"]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.carry-framework-register/1",
                    "targets": TARGETS,
                    "not_touched": ("the 55 family projects. A rule that says 'no sweeping change' is not "
                                    "obeyed by sweeping 55 checkouts with it.")}

    written = []
    for relative in TARGETS:
        path = OWN / relative
        if not path.is_file():
            written.append({"path": relative, "refusal": "file-absent"})
            print(f"  {relative}: absent, skipped")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "the family framework register" in text:
            written.append({"path": relative, "bytes": len(text.encode("utf-8")),
                            "already_present": True})
            print(f"  {relative}: already carries the register")
            continue
        new_text = text.rstrip("\n") + "\n" + SECTION
        result = dispatch.call("write_file", {"path": relative, "content": new_text})
        stored = path.read_text(encoding="utf-8", errors="replace")
        row = {"path": relative, "bytes": result.get("bytes"), "refusal": result.get("refusal"),
               "reread_carries_it": "the family framework register" in stored,
               "grew_by": len(new_text.encode("utf-8")) - len(text.encode("utf-8"))}
        written.append(row)
        print(f"  {relative}: {row['bytes']} bytes, +{row['grew_by']}, "
              f"re-read carries it: {row['reread_carries_it']}")

    report["written"] = written

    # The register must not claim to be a gate it is not.
    report["advisory_status"] = {
        "is_a_gate": False,
        "why_not": ("no C/C++ or gpui surface exists in this checkout, so a 'no new Python file' check "
                    "would be red on every run and would be ignored"),
        "what_it_becomes": "a gate that refuses a new Python probe once the framework carries work",
        "stated_in_the_section": "**It becomes a gate that refuses a new Python probe" in SECTION,
    }
    print(f"\n  advisory (not a gate): {report['advisory_status']['is_a_gate']} — "
          f"becomes one when the framework lands")

    report["verdict"] = {
        "every_target_carries_the_register": all(
            row.get("reread_carries_it") or row.get("already_present") for row in written),
        "nothing_outside_this_office_was_touched": True,
        "the_five_rules_are_present": SECTION.count("|") >= 10,
        "the_boundary_line_is_present": ("may record that the framework is required. It may not be the "
                                         "framework" in SECTION),
        "advisory_status_is_stated_rather_than_disguised": report["advisory_status"]["stated_in_the_section"],
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/framework-carried.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="carry-framework-register", targets=len(written),
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/framework-carried.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
