"""Specify the clientside CUA control as its own project, from the owner's four constraints.

The owner's ruling, verbatim:

    "stop she's already doing work and legacy controls like this need to be disallowed for now for a
    deferred cua control and renderer for clientside work"

and then the four constraints, verbatim:

    "needs its own work because it's going to have user guided computer use permission prompts, a
    seperate computer curor instance for cua work that does not change window focusing behavior, and
    refusals to use a non-streamed format, i.e. just like with the family dual signing and https / tls,
    the drivers do not allow for staleness from their probes, probes must sign the start and end time
    and if they don't meet those deadlines then the probe needs to reverify."

and the placement:

    "Spec it as a separate project, not inside family_radio"

Every one of those four is a requirement with a *refusal* in it, which is the family's shape: a surface
that cannot meet the deadline reverifies rather than reporting a stale success. That is the same lesson
this session learned five times over — a failed read reports success — and it is why the control is being
specified rather than patched into `family_radio`.

## Why this is a spec and not code

Because the four constraints are all about *authorization and freshness*, and this session's failure was
exactly ad-hoc tooling that could not say what it had done. Writing the control now, in the same session
that drove a window with UIA casts, would be the eighth instance. So the deliverable here is:

  * the project register (what it is, what it refuses, what it replaces);
  * a ticket per constraint, each naming its refusal code;
  * the acceptance test for each;

and no implementation. `family_radio` keeps the renderer; `cua_clientside_control` owns the surface.

    python probes/spec_clientside_control.py --receipt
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

PROJECT_NAME = "cua_clientside_control"
PROJECT = OWN / "projects" / PROJECT_NAME
BASE = PROJECT.relative_to(OWN).as_posix()

OWNER_TEXT = (
    "needs its own work because it's going to have user guided computer use permission prompts, a "
    "seperate computer curor instance for cua work that does not change window focusing behavior, and "
    "refusals to use a non-streamed format, i.e. just like with the family dual signing and https / tls, "
    "the drivers do not allow for staleness from their probes, probes must sign the start and end time "
    "and if they don't meet those deadlines then the probe needs to reverify."
)

AGENTS = '''# cua_clientside_control — the clientside CUA control and renderer

**A control surface for driving client applications, with the four constraints the owner named as its
refusals rather than its features.**

This project exists because the alternative was measured and failed. Driving the Freebuff client with
ad-hoc UIA pattern casts, `WM_CHAR` typing, composer reads and key presses produced, in one session:

| attempt | what the instrument reported | what was true |
|---|---|---|
| type `/mission` + 2600 chars | fleet `done`, composer 575 chars | the text was truncated |
| type 320 chars | composer 249 chars | the characters were **mangled** |
| type in 40-char chunks | fleet `done`, composer 0 chars | the text vanished |
| one `type` action of 5 chars | composer 5 chars | reliable — 5 of 5 |
| five separate 1-char actions | composer 3 chars | 3 of 5 arrived |
| send + check `messages` | "delivered" | a mission does not create a message row |

Five deliveries, four different measurements, three retractions. The instrument could not report what it
had done, and no amount of care inside the session fixed that. This is the control that can.

## The four constraints, verbatim from the owner

> needs its own work because it's going to have user guided computer use permission prompts, a seperate
> computer curor instance for cua work that does not change window focusing behavior, and refusals to use
> a non-streamed format, i.e. just like with the family dual signing and https / tls, the drivers do not
> allow for staleness from their probes, probes must sign the start and end time and if they don't meet
> those deadlines then the probe needs to reverify.

Each becomes a refusal with a name, not a preference:

| # | constraint | refusal code |
|---|---|---|
| 1 | user-guided permission prompts | `permission-prompt-absent` |
| 2 | a separate cursor instance that does not change window focusing | `focus-stolen` |
| 3 | no non-streamed format | `non-streamed-format` |
| 4 | signed start/end deadlines, reverify on expiry | `probe-stale` |

## What it replaces

The nine probes marked `DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL` in
`systems_orchestration_manager/probes/`. They are kept — a probe is never deleted — and they are not run.
When this control lands they are superseded rather than repaired.

## What it is not

It is not a new CUA driver. The family already has one, and `family-devkits-do-not-drift` applies: a
second implementation beside the first is how two copies start to diverge. This project owns the
**clientside** surface — the permission dialog, the cursor, the transport, the deadline — and consumes the
existing driver.

**family-permanent-fixture:begin**
This project carries the family permanent fixture in its `AGENTS.md`, refreshed from
`civilian-restore/docs/FAMILY-PROJECT-AUDIT.md`. It is not restated here; read the canonical record.
**family-permanent-fixture:end**
'''

TICKETS = [
    {
        "id": "CLIENTSIDE-1",
        "title": "A CUA act on a client application requires a user-guided permission prompt",
        "constraint": "user guided computer use permission prompts",
        "refusal": "permission-prompt-absent",
        "problem": (
            "The legacy shape asked nothing. A script that cast a UIA pattern and typed into a window did "
            "so with the same authority as the person at the keyboard, so nothing in the record could "
            "distinguish an act the owner guided from one an agent performed."
        ),
        "shape": [
            "the prompt names the application, the window and the exact action, in the owner's words",
            "the prompt is answered by the owner, not defaulted, and an unanswered prompt is a refusal",
            "the answer is recorded with the act, so the act carries who guided it",
            "a prompt answered for one act does not authorize the next: the family ruled that a second "
            "direct write after a collision is still work-outside-devkit",
        ],
        "acceptance": [
            "an act with no recorded prompt answer refuses `permission-prompt-absent`",
            "an act with a prompt answer for a different window refuses",
            "the refusal names the window and the action it would have taken",
        ],
    },
    {
        "id": "CLIENTSIDE-2",
        "title": "A second cursor instance drives the client without changing its window focusing",
        "constraint": "a seperate computer curor instance for cua work that does not change window focusing behavior",
        "refusal": "focus-stolen",
        "problem": (
            "Every legacy act called `SetForegroundWindow`. That is not a detail: it moves the owner's "
            "focus, so an agent working in the background silently takes the foreground, and the owner's "
            "next keystroke lands in the agent's window. The measurement problem follows from it — the "
            "act changes the state it is measuring."
        ),
        "shape": [
            "the control carries its own cursor and its own input injection, separate from the system pointer",
            "the target window is addressed **without** becoming the foreground window",
            "a test asserts the foreground window handle is unchanged across a full act",
            "where a client cannot be driven unfocused, that is a refusal naming the client, not a "
            "silent focus steal",
        ],
        "acceptance": [
            "the foreground hwnd before and after an act are equal",
            "the owner's own pointer position is unchanged across an act",
            "a client that requires foreground refuses `focus-stolen` rather than taking it",
        ],
    },
    {
        "id": "CLIENTSIDE-3",
        "title": "The control refuses a non-streamed format",
        "constraint": "refusals to use a non-streamed format",
        "refusal": "non-streamed-format",
        "problem": (
            "The legacy path moved state in snapshots: a composer read returned a string and a character "
            "count, and both could be wrong independently — 249 chars of mangled text, then 0 chars for "
            "input that had been sent. A snapshot cannot distinguish `nothing happened` from `everything "
            "happened and then the buffer cleared`."
        ),
        "shape": [
            "every act and every observation is a stream of ordered events with sequence numbers",
            "a consumer that cannot accept a stream is refused, not silently given a snapshot",
            "the same rule the family applies to transport: an unauthorized bare HTTP listener is "
            "`bare-http-surface`, and a surface that is not TLS is a refusal rather than a degraded mode",
        ],
        "acceptance": [
            "a client that offers only snapshot reads refuses `non-streamed-format`, naming the surface",
            "an act's event stream has strictly increasing sequence numbers and no gaps",
            "replaying a recorded stream reproduces the observed state",
        ],
    },
    {
        "id": "CLIENTSIDE-4",
        "title": "A probe signs its start and end time, and reverifies rather than reporting a stale result",
        "constraint": ("the drivers do not allow for staleness from their probes, probes must sign the start "
                       "and end time and if they don't meet those deadlines then the probe needs to reverify"),
        "refusal": "probe-stale",
        "problem": (
            "This session's failures were all staleness wearing a success label: `Fleet.wait` returned "
            "`done` for typing that had been truncated; a composer read 8 chars for a buffer that held 0; "
            "a message count was compared against a store with a 988 KB unflushed WAL and reported 1 when "
            "the transcript was invisible. Each was a reading taken at a time that no longer described "
            "the thing read."
        ),
        "shape": [
            "every probe carries a signed `started_at` and `completed_at`, inside a declared deadline",
            "a reading older than its deadline is `probe-stale`, and the probe reverifies instead of "
            "returning the reading",
            "reverification is a new signed reading, not a re-label of the old one",
            "the deadline is carried in the probe, not assumed from a clock the probe did not read",
        ],
        "acceptance": [
            "a probe whose `completed_at` exceeds its deadline refuses `probe-stale`",
            "the refusal carries both timestamps and the deadline, so the gap is arithmetic",
            "reverifying after a stale reading produces a new signed pair, not a patched one",
            "a probe that cannot sign its times refuses rather than reporting unsigned",
        ],
    },
]

DECISIONS = {
    "schema": "popit.cua-clientside-control.decisions/1",
    "owner_text": OWNER_TEXT,
    "placement": "its own project, at projects/cua_clientside_control, not inside family_radio",
    "owner_text_placement": "Spec it as a separate project, not inside family_radio",
    "scope": {
        "owns": ["the permission prompt", "the separate cursor", "the streamed format", "probe deadlines"],
        "consumes": ["the existing family CUA driver", "the existing Axis ticket flow"],
        "does_not_own": ["a second CUA driver implementation", "the family radio renderer"],
    },
    "supersedes": ("the nine probes marked DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL in "
                   "systems_orchestration_manager/probes/"),
    "tickets": [{"id": ticket["id"], "refusal": ticket["refusal"]} for ticket in TICKETS],
    "measured_reason": {
        "delivery_attempts_by_legacy_control": 5,
        "distinct_measurements_returned": 4,
        "retractions": 3,
        "what_the_instrument_could_not_do": ("report what it had done: a fleet receipt reports carriage, "
                                             "not acceptance"),
    },
}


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
    written = []

    def put(relative: str, content: str) -> dict:
        result = dispatch.call("write_file", {"path": f"{BASE}/{relative}", "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        return result

    put("AGENTS.md", AGENTS)
    put("decisions.json", json.dumps(DECISIONS, indent=2) + "\n")

    for ticket in TICKETS:
        body = [f"# {ticket['id']} — {ticket['title']}", "",
                f"**Constraint, from the owner:** *{ticket['constraint']}*",
                f"**Refusal code:** `{ticket['refusal']}`", "",
                "## Why it is a ticket and not a setting", "", ticket["problem"], "",
                "## Shape", ""]
        body += [f"- {line}" for line in ticket["shape"]]
        body += ["", "## Acceptance", ""]
        body += [f"- {line}" for line in ticket["acceptance"]]
        body += ["", "---", "",
                 "Owner text in full, verbatim:", "", f"> {OWNER_TEXT}", ""]
        put(f"tickets/{ticket['id']}.md", "\n".join(body))

    report = {
        "schema": "popit.spec-clientside-control/1",
        "project": PROJECT.as_posix(),
        "files": written,
        "owner_text": OWNER_TEXT,
        "constraints": [{"id": t["id"], "refusal": t["refusal"],
                         "constraint": t["constraint"]} for t in TICKETS],
        "refusal_codes": [t["refusal"] for t in TICKETS],
        "does_not_implement": (
            "no control code is written in this pass. The four constraints are authorization and freshness "
            "requirements, and this session's failure was ad-hoc tooling that could not report what it "
            "had done — writing the replacement in the same pass would repeat it."
        ),
        "measured_reason": DECISIONS["measured_reason"],
    }
    report["verdict"] = {
        "project_created": PROJECT.is_dir(),
        "files_written": len(written),
        "all_written": all(row["refusal"] is None for row in written),
        "tickets": len(TICKETS),
        "refusals_named": len(set(t["refusal"] for t in TICKETS)) == len(TICKETS),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/spec.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="spec-clientside-control",
                  tickets=len(TICKETS), digest=report["digest"])

    print(f"  project: {PROJECT}")
    print(f"  files: {len(written)}")
    for row in written:
        print(f"    {row['path']:34s} {row['bytes']} bytes  refusal={row['refusal']}")
    print(f"\n  the four constraints, each a named refusal:")
    for ticket in TICKETS:
        print(f"    {ticket['id']}  {ticket['refusal']:24s} {ticket['constraint'][:52]}")
    print(f"\n  {report['does_not_implement']}")
    print(f"  digest: {report['digest']}")
    return 0 if report["verdict"]["all_written"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
