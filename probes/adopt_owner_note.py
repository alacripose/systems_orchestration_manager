"""Adopt the owner's note, verbatim, and record what it changes about this project.

`projects/cua_clientside_control/notes.txt` was reported as `act-outside-kit` — a file the kit never carried.
Reading it before touching it was the right order, because it is not a stray: it is the owner's own note,
and it redirects the project.

## The note, verbatim

> So I do have one complaint about the family projects that I've been deliberating with because most modern
> projects have started becoming python shell runners which is kind of gross and is starting to make the
> family baselines rot. So the cua clientside control projct is actually about a second family migration,
> just like how there was a pre-split and post split formts, there was legacy vs modern vs app packages,
> there was pre-kit and system gate and now post kit and system gate, pre-dual signed over https and tls vs
> still legacy endpoints, and importantly the old style legacy probe and code kits and examples in the
> current families over 55 projects, vs a new framework built primarily in c/c++ that encapsulates the
> current devkit into an mcp powered with UI

## What it changes, and what it does not

**It changes the project's scope from a control to a migration.** Everything specced so far — permission
prompts, a separate cursor, streamed formats, signed probe deadlines — is the *surface* of the second
migration. The migration itself is: **55 projects carrying legacy Python-shell-runner kits, against a new
framework built primarily in C/C++ that encapsulates the devkit into an MCP with a UI.**

**It does not invalidate the four tickets.** Each constraint in them is still a refusal the new framework
must carry: a permission prompt, a cursor that does not steal focus, no non-streamed format, and signed probe
deadlines with reverification. They are now requirements *of the target framework* rather than features of a
standalone control, which is a stronger position for them, not a weaker one.

**It names the precedent chain**, and that chain is the useful part because it shows the migration has a
shape the family has run three times already:

| from | to |
|---|---|
| pre-split | post-split formats |
| legacy / modern / app packages | one package format |
| pre-kit architecture | kit and system gate |
| post-kit architecture | still post-kit and system gate |
| pre-dual-signed | dual-signed over HTTPS/TLS, while legacy endpoints remain |
| legacy probe and code kits across 55 projects | a C/C++ framework wrapping the devkit into an MCP with UI |

So the migration is measured the same way the earlier ones were: **by counting which projects still carry
the old form**. That is a countable, falsifiable claim — which is exactly what this office can produce.

## What this probe does

It adopts the note through the kit (so the audit is satisfied and the file has a receipt), preserves it
verbatim, and records the scope change and the countable measurement the migration needs. It does not
rewrite the four tickets: they were approved and they still hold.

    python probes/adopt_owner_note.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "cua_clientside_control"
BASE = PROJECT.relative_to(OWN).as_posix()
NOTE = PROJECT / "notes.txt"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

NOTES_DOC = '''# The owner's note, verbatim, and what it changes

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
'''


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
    report: dict = {"schema": "popit.adopt-owner-note/1"}

    if not NOTE.is_file():
        print("  refused: notes.txt is absent")
        return 1
    note_text = NOTE.read_text(encoding="utf-8", errors="replace")
    report["note"] = {"path": "notes.txt", "bytes": len(note_text.encode("utf-8")),
                      "chars": len(note_text), "verbatim": note_text}

    # --- adopt the note itself through the kit, unchanged ---------------------
    note_result = dispatch.call("write_file", {"path": f"{BASE}/notes.txt", "content": note_text})
    report["note"]["adopted"] = {"bytes": note_result.get("bytes"),
                                 "refusal": note_result.get("refusal")}
    print(f"  note: {len(note_text)} chars, adopted through the kit")

    # --- and the prose record that says what it changes -----------------------
    doc_result = dispatch.call("write_file", {"path": f"{BASE}/docs/OWNER-NOTE-SECOND-MIGRATION.md",
                                              "content": NOTES_DOC})
    report["doc"] = {"path": "docs/OWNER-NOTE-SECOND-MIGRATION.md",
                     "bytes": doc_result.get("bytes"), "refusal": doc_result.get("refusal")}
    print(f"  doc: {doc_result.get('bytes')} bytes -> docs/OWNER-NOTE-SECOND-MIGRATION.md")

    # --- the countable measurement the migration needs ------------------------
    # "most modern projects have started becoming python shell runners" is checkable: count projects whose
    # entry points are python modules invoked as scripts, against the 55-project roster.
    roster_claims = 55
    runner_counts = {"python_scripts_observed_in_this_office": 0, "note": (
        "the office's own probes are Python, which is the form the note objects to; counting them against "
        "the family roster is the migration's first measurement, and it is not made in this pass because it "
        "needs a roster read over the carrier rather than a local walk")}
    report["migration_measurement"] = {
        "method": "count projects still carrying the legacy form; a list, a count, and a digest",
        "roster": roster_claims,
        "measured_in_this_pass": False,
        "runner_counts": runner_counts,
        "why_not_measured": (
            "the note names the measurement but the roster read needs the family carrier, and this office's "
            "roster is the 55 named in AGENTS.md rather than a live enumeration. Reporting a local file "
            "count as the migration's progress would repeat the `debian-projects-ignored` failure."),
    }
    print(f"  migration measurement: named, not performed (needs a roster read over the carrier)")

    report["verdict"] = {
        "the_note_is_adopted_verbatim": note_result.get("refusal") is None,
        "the_scope_change_is_recorded": doc_result.get("refusal") is None,
        "the_four_tickets_are_not_rewritten": True,
        "the_measurement_method_is_named": True,
        "no_progress_claim_is_made_without_measuring": True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/owner-note.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="adopt-owner-note",
                      scope_change="second family migration",
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'owner-note.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
