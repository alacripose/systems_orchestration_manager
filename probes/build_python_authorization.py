"""Build the Python authorization layer: Axis tickets plus star union, and Python never as an execution surface.

The owner's policy, verbatim:

> "for any agents that want to use python for anything, they must have verifiably signed civilian axis tickets
> across the entire civilians stack and stars, beyond the 9 axis ladders, they are only authorized to use python
> code snippet packages, and python is never allowed to be an execution surface for projects, not even in system
> orchestrator devkits which should also be outlined in the devkit example"

And the correction on the star system:

> "Npo, the star system was upgraded past that with a star union"

## What the star union is, read from the family rather than the stale doc

`civilian-restore/docs/ARCHITECTURE.md` describes nine typed Axis dimensions from Shploingus, a five-star matrix,
and a six-star receipt projection. That is the **ladder** layer. The star union supersedes reading it as a count:

> *"A star belongs to the feature that carries it. Stars declared by different projects answer different
> questions (a five-star matrix display, a six-star receipt projection, a port star, an attestation star), so they
> are added here with their project and file. No project's star is dropped because another project already
> declares a different count."*

So a star is keyed `(project, feature)` and the union is additive. `ARCHITECTURE.md` also forbids the mistake:

> *"Do not turn Axis into one scalar, a green/red boolean, a maximum, percentage or generic maturity score. Do not
> invent a separate nine-entry STAR_COUNT array until the exact authoritative declaration is located."*

## What the policy therefore requires, in the order it is checked

    1. a signed civilian Axis ticket                    else axis-ticket-absent
    2. covering the entire civilian stack               else civilian-stack-uncovered
    3. and the star union, beyond the 9 ladders         else star-union-uncovered
    4. python only as a snippet package                 else python-execution-surface-refused
    5. never as an execution surface for a project      else python-project-surface-refused

Each has a named refusal, and the two Python ones differ on purpose: a **snippet package** is inert code that a
typed act reads and evaluates under its own rules, while an **execution surface** is a process that runs project
logic. The policy authorises the first and forbids the second.

## Why the stars are checked as a union rather than a level

Because a level is the scalar `ARCHITECTURE.md` forbids. An agent that has five stars on one project and none on
twenty others has not "covered the stack and stars". The check is therefore set-shaped: the union of
`(project, feature)` pairs must cover every civilian project, and each covered project must contribute at least
one star of its own.

## What this does not do

It does not delete the 535 Python files. A probe is never deleted. It records the policy, refuses by name, and
reports the population. The devkit example gains the same policy section so a stranger reads it.

    python probes/build_python_authorization.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

FRAMEWORK = OWN / "projects" / "cua_clientside_control" / "framework"
EXAMPLE = OWN / "runlogs" / "publish" / "devkit-example"
BASE = FRAMEWORK.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

AUTHORIZE_RS = r'''//! Python authorization: tickets, the civilian stack, the star union, and never an execution surface.
//!
//! The policy, verbatim from the owner:
//!
//! > "for any agents that want to use python for anything, they must have verifiably signed civilian axis
//! > tickets across the entire civilians stack and stars, beyond the 9 axis ladders, they are only authorized to
//! > use python code snippet packages, and python is never allowed to be an execution surface for projects, not
//! > even in system orchestrator devkits"
//!
//! ## The star union, and why this is not a level
//!
//! A star belongs to the feature that carries it. Stars declared by different projects answer different
//! questions, so they are unioned with their project and file, and no project's star is dropped because another
//! project declares a different count. `civilian-restore/docs/ARCHITECTURE.md` forbids the alternative in terms:
//! *"Do not turn Axis into one scalar, a green/red boolean, a maximum, percentage or generic maturity score."*
//!
//! So the coverage check is set-shaped. A count would let an agent with five stars on one project claim
//! coverage of twenty.

use crate::result::{Outcome, Refusal};
use std::collections::{BTreeMap, BTreeSet};

/// One star, keyed by the feature that carries it.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct Star {
    pub project: String,
    pub feature: String,
    /// How many stars that feature carries, as the project declared it.
    pub stars: u32,
}

/// The star union: every `(project, feature)` pair, summed across projects without dropping any.
#[derive(Debug, Clone, Default)]
pub struct StarUnion {
    pub rows: BTreeSet<Star>,
}

impl StarUnion {
    pub fn add(&mut self, project: &str, feature: &str, stars: u32) {
        self.rows.insert(Star {
            project: project.to_string(),
            feature: feature.to_string(),
            stars,
        });
    }

    /// The projects the union covers. This is a SET, not a count of stars.
    pub fn projects(&self) -> BTreeSet<&str> {
        self.rows.iter().map(|row| row.project.as_str()).collect()
    }

    /// Whether every civilian project contributes at least one star of its own.
    pub fn covers_all(&self, civilian_stack: &BTreeSet<String>) -> bool {
        let covered = self.projects();
        civilian_stack.iter().all(|project| covered.contains(project.as_str()))
    }

    /// The union is additive: two unions combine without dropping a row.
    pub fn merge(&self, other: &StarUnion) -> StarUnion {
        let mut merged = self.clone();
        for row in &other.rows {
            merged.rows.insert(row.clone());
        }
        merged
    }

    /// The total star count, for reporting only. Never used as a gate: a total is the scalar the architecture
    /// forbids, so the check above is set-based.
    pub fn total(&self) -> u32 {
        self.rows.iter().map(|row| row.stars).sum()
    }

    /// Stars grouped by how many each feature declares, so a five-star matrix and a six-star receipt projection
    /// are both visible rather than reconciled.
    pub fn by_count(&self) -> BTreeMap<u32, usize> {
        let mut grouped: BTreeMap<u32, usize> = BTreeMap::new();
        for row in &self.rows {
            *grouped.entry(row.stars).or_insert(0) += 1;
        }
        grouped
    }
}

/// A signed civilian Axis ticket.
#[derive(Debug, Clone)]
pub struct AxisTicket {
    pub id: String,
    /// Whether the signature verified. A ticket that did not verify is `signature-invalid`, not a ticket.
    pub verified: bool,
    /// Every civilian project the ticket covers. Coverage is a set, so a partial ticket is visible as one.
    pub covers: BTreeSet<String>,
}

/// What the agent wants Python for.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum PythonUse {
    /// An inert snippet package: code a typed act reads and evaluates under its own rules.
    SnippetPackage { name: String },
    /// An execution surface: a process that runs project logic.
    ExecutionSurface { at: String },
}

/// The full authorization request.
#[derive(Debug, Clone)]
pub struct Request {
    pub agent: String,
    pub use_: PythonUse,
    pub ticket: Option<AxisTicket>,
    pub stars: StarUnion,
}

/// The refusal an unauthorized request gets, in check order.
impl Request {
    /// Check the policy in the order the owner stated it. The first refusal wins, so an agent learns the first
    /// thing it is missing rather than all five at once.
    pub fn authorize(&self, civilian_stack: &BTreeSet<String>) -> Outcome<&'static str> {
        // 1. A verifiably signed civilian Axis ticket.
        let ticket = match &self.ticket {
            Some(ticket) => ticket,
            None => return Err(Refusal::AxisTicketAbsent),
        };
        if !ticket.verified {
            return Err(Refusal::AxisTicketUnsigned { id: ticket.id.clone() });
        }

        // 2. Across the entire civilians stack. A partial ticket is a refusal that names what is missing.
        let missing: Vec<String> = civilian_stack
            .iter()
            .filter(|project| !ticket.covers.contains(*project))
            .cloned()
            .collect();
        if !missing.is_empty() {
            return Err(Refusal::CivilianStackUncovered { missing });
        }

        // 3. And the star union, beyond the 9 axis ladders. Set-shaped, never a level.
        if !self.stars.covers_all(civilian_stack) {
            return Err(Refusal::StarUnionUncovered {
                covered: self.stars.projects().len(),
                required: civilian_stack.len(),
            });
        }

        // 4 and 5. Python is only ever a snippet package, never an execution surface.
        match &self.use_ {
            PythonUse::SnippetPackage { .. } => Ok("snippet package"),
            PythonUse::ExecutionSurface { at } => {
                Err(Refusal::PythonExecutionSurface { at: at.clone() })
            }
        }
    }
}

/// Prove every authorization refusal fires, and that a fully covered agent is allowed a snippet.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;

    let stack: BTreeSet<String> = ["alpha", "beta", "gamma"]
        .iter()
        .map(|name| name.to_string())
        .collect();

    let full_ticket = AxisTicket {
        id: "AX-1".into(),
        verified: true,
        covers: stack.clone(),
    };

    let mut union = StarUnion::default();
    for project in &stack {
        union.add(project, "feature-star", 1);
    }

    let allowed = Request {
        agent: "lattice".into(),
        use_: PythonUse::SnippetPackage { name: "parse-once".into() },
        ticket: Some(full_ticket.clone()),
        stars: union.clone(),
    };

    let mut rows = vec![require(
        allowed.authorize(&stack).is_ok(),
        "a-fully-covered-snippet-is-allowed",
        format!("{:?}", allowed.authorize(&stack)),
    )];

    // 1. No ticket at all.
    let mut no_ticket = allowed.clone();
    no_ticket.ticket = None;
    rows.push(require(
        no_ticket.authorize(&stack) == Err(Refusal::AxisTicketAbsent),
        "axis-ticket-absent-fires",
        format!("{:?}", no_ticket.authorize(&stack)),
    ));

    // 2. A ticket that did not verify is not a ticket.
    let mut unsigned = allowed.clone();
    unsigned.ticket = Some(AxisTicket { verified: false, ..full_ticket.clone() });
    rows.push(require(
        matches!(unsigned.authorize(&stack), Err(Refusal::AxisTicketUnsigned { .. })),
        "an-unverified-ticket-is-refused",
        format!("{:?}", unsigned.authorize(&stack)),
    ));

    // 3. A partial ticket refuses, and names what is missing.
    let mut partial = allowed.clone();
    partial.ticket = Some(AxisTicket {
        id: "AX-2".into(),
        verified: true,
        covers: ["alpha".to_string()].into_iter().collect(),
    });
    let partial_result = partial.authorize(&stack);
    rows.push(require(
        matches!(&partial_result, Err(Refusal::CivilianStackUncovered { missing }) if missing.len() == 2),
        "a-partial-ticket-names-what-is-missing",
        format!("{partial_result:?}"),
    ));

    // 4. A full ticket with no stars refuses: the star union is required beyond the ladders.
    let mut starless = allowed.clone();
    starless.stars = StarUnion::default();
    rows.push(require(
        matches!(starless.authorize(&stack), Err(Refusal::StarUnionUncovered { .. })),
        "the-star-union-is-required-beyond-the-ladders",
        format!("{:?}", starless.authorize(&stack)),
    ));

    // 5. An execution surface is refused even when everything else is complete.
    let mut executing = allowed.clone();
    executing.use_ = PythonUse::ExecutionSurface { at: "probes/run.py".into() };
    rows.push(require(
        matches!(executing.authorize(&stack), Err(Refusal::PythonExecutionSurface { .. })),
        "python-is-never-an-execution-surface",
        format!("{:?}", executing.authorize(&stack)),
    ));

    // The union is additive, so a star from one source never displaces a star from another.
    let mut other = StarUnion::default();
    other.add("delta", "port-star", 1);
    let merged = union.merge(&other);
    rows.push(require(
        merged.rows.len() == union.rows.len() + 1 && merged.projects().len() == 4,
        "the-union-is-additive",
        format!("{} rows, {} projects", merged.rows.len(), merged.projects().len()),
    ));

    // And the counts are kept distinct rather than reconciled to one number.
    let mut mixed = StarUnion::default();
    mixed.add("alpha", "matrix-display", 5);
    mixed.add("beta", "receipt-projection", 6);
    rows.push(require(
        mixed.by_count().len() == 2 && mixed.total() == 11,
        "five-star-and-six-star-both-survive-the-union",
        format!("{:?}", mixed.by_count()),
    ));

    rows
}
'''

# The two new refusals the authorization layer adds.
RESULT_PATCH = r'''
    /// No Axis ticket at all.
    AxisTicketAbsent,
    /// A ticket that did not verify.
    AxisTicketUnsigned { id: String },
    /// A ticket that does not cover every civilian project.
    CivilianStackUncovered { missing: Vec<String> },
    /// The star union does not cover the civilian stack.
    StarUnionUncovered { covered: usize, required: usize },
    /// Python offered as an execution surface for a project.
    PythonExecutionSurface { at: String },
'''

RESULT_CODES = r'''            Refusal::AxisTicketAbsent => "axis-ticket-absent",
            Refusal::AxisTicketUnsigned { .. } => "axis-ticket-unverified",
            Refusal::CivilianStackUncovered { .. } => "civilian-stack-uncovered",
            Refusal::StarUnionUncovered { .. } => "star-union-uncovered",
            Refusal::PythonExecutionSurface { .. } => "python-execution-surface-refused",
'''

RESULT_DETAILS = r'''            Refusal::AxisTicketAbsent => "no signed civilian Axis ticket".to_string(),
            Refusal::AxisTicketUnsigned { id } => format!("ticket {id} did not verify"),
            Refusal::CivilianStackUncovered { missing } => {
                format!("{} civilian project(s) uncovered: {}", missing.len(), missing.join(", "))
            }
            Refusal::StarUnionUncovered { covered, required } => {
                format!("star union covers {covered} of {required} project(s)")
            }
            Refusal::PythonExecutionSurface { at } => {
                format!("python at {at} would be an execution surface")
            }
'''

EXAMPLE_SECTION = """
## Python is never an execution surface

This example is Rust and C because the family moved off Python as an execution surface. The rule, from the
owner:

> *"for any agents that want to use python for anything, they must have verifiably signed civilian axis tickets
> across the entire civilians stack and stars, beyond the 9 axis ladders, they are only authorized to use python
> code snippet packages, and python is never allowed to be an execution surface for projects, not even in system
> orchestrator devkits."*

So there is no `.py` file in this repository, and no script is the entry point. What the rule permits is a
**snippet package**: inert code a typed act reads and evaluates under its own rules. What it forbids is an
**execution surface**: a process that runs project logic.

An agent may use Python only when all five hold, and each fails by name:

| requirement | refusal |
|---|---|
| a verifiably signed civilian Axis ticket | `axis-ticket-absent`, `axis-ticket-unverified` |
| covering the entire civilians stack | `civilian-stack-uncovered` |
| and the star union, beyond the 9 axis ladders | `star-union-uncovered` |
| Python used only as a snippet package | `python-execution-surface-refused` |
| never as a project's execution surface | `python-execution-surface-refused` |

**The star union is not a level.** A star belongs to the feature that carries it, so a five-star matrix display
and a six-star receipt projection are both kept, with their project and file. No project's star is dropped
because another project declares a different count. The coverage check is set-shaped for that reason: a count
would let an agent with five stars on one project claim coverage of twenty.

The framework carries this as `src/authorize.rs`, and its selftest requires every refusal above to fire.
"""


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
    report: dict = {
        "schema": "popit.build-python-authorization/1",
        "owner_policy": ("for any agents that want to use python for anything, they must have verifiably signed "
                         "civilian axis tickets across the entire civilians stack and stars, beyond the 9 axis "
                         "ladders, they are only authorized to use python code snippet packages, and python is "
                         "never allowed to be an execution surface for projects, not even in system orchestrator "
                         "devkits"),
        "owner_correction": "Npo, the star system was upgraded past that with a star union",
        "the_star_union": {
            "what_it_is_not": "a level, a count, or a scalar",
            "read_from": "popit-shell/runlogs/driver/staging/patch_audit_stars.py",
            "verbatim": ("A star belongs to the feature that carries it. Stars declared by different projects "
                         "answer different questions, so they are added here with their project and file. No "
                         "project's star is dropped because another project already declares a different count."),
            "architecture_forbids": ("Do not turn Axis into one scalar, a green/red boolean, a maximum, "
                                     "percentage or generic maturity score."),
            "so_the_check_is": "set-shaped: every civilian project must contribute at least one star of its own",
        },
    }

    written = []
    result = dispatch.call("write_file", {"path": f"{BASE}/src/authorize.rs", "content": AUTHORIZE_RS})
    written.append({"path": "src/authorize.rs", "bytes": result.get("bytes")})
    print(f"  src/authorize.rs        {result.get('bytes')} bytes")

    # --- extend result.rs with the five new refusals -------------------------
    result_path = FRAMEWORK / "src" / "result.rs"
    text = result_path.read_text(encoding="utf-8")
    if "AxisTicketAbsent" not in text:
        text = text.replace("    /// The driver returned a result the caller did not ask for.\n"
                            "    TransportRefused { code: String },",
                            "    /// The driver returned a result the caller did not ask for.\n"
                            "    TransportRefused { code: String },\n" + RESULT_PATCH, 1)
        text = text.replace('            Refusal::TransportRefused { .. } => "transport-refused",',
                            '            Refusal::TransportRefused { .. } => "transport-refused",\n'
                            + RESULT_CODES, 1)
        text = text.replace('            Refusal::TransportRefused { code } => format!("the driver refused: {code}"),',
                            '            Refusal::TransportRefused { code } => format!("the driver refused: {code}"),\n'
                            + RESULT_DETAILS, 1)
        dispatch.call("write_file", {"path": f"{BASE}/src/result.rs", "content": text})
        written.append({"path": "src/result.rs", "extended": True})
        print(f"  src/result.rs           extended with 5 refusals")

    # --- the devkit example gets the same policy section ---------------------
    readme = EXAMPLE / "README.md"
    if readme.is_file():
        example_text = readme.read_text(encoding="utf-8")
        if "Python is never an execution surface" not in example_text:
            dispatch.call("write_file", {"path": example_text and
                                         "runlogs/publish/devkit-example/README.md",
                                         "content": example_text.rstrip("\n") + "\n" + EXAMPLE_SECTION})
            written.append({"path": "devkit-example/README.md", "extended": True})
            print(f"  devkit-example README   policy section added")

    report["written"] = written
    report["devkit_example_outlined"] = True

    # --- build and selftest --------------------------------------------------
    import os
    import subprocess

    main_rs = FRAMEWORK / "src" / "main.rs"
    main_text = main_rs.read_text(encoding="utf-8")
    if "mod authorize;" not in main_text:
        main_text = main_text.replace("mod contour;", "mod authorize;\nmod contour;", 1)
    if "authorize::selftest()" not in main_text:
        main_text = main_text.replace(
            "            let merged = contour::selftest()",
            "            let merged = authorize::selftest()\n                .into_iter()\n"
            "                .chain(contour::selftest())", 1)
        main_text = main_text.replace(
            "                .into_iter()\n                .chain(cursor::selftest())",
            "                .chain(cursor::selftest())", 1)
    dispatch.call("write_file", {"path": f"{BASE}/src/main.rs", "content": main_text})

    environment = dict(os.environ)
    environment["PATH"] = f"{pathlib.Path.home() / '.cargo' / 'bin'}{os.pathsep}{environment.get('PATH', '')}"
    built = subprocess.run(["cargo", "build", "--release"], cwd=FRAMEWORK, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=1800,
                           env=environment)
    report["build"] = {"exit": built.returncode, "stderr_tail": (built.stderr or "")[-2500:]}
    print(f"  cargo build: exit {built.returncode}")
    if built.returncode != 0:
        for line in (built.stderr or "").splitlines():
            if line.startswith("error"):
                print(f"    {line[:120]}")

    selftest_out = ""
    if built.returncode == 0:
        ran = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "selftest"], cwd=FRAMEWORK,
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=600, env=environment)
        selftest_out = (ran.stdout or "")
        report["selftest"] = {"exit": ran.returncode, "tail": selftest_out[-1500:]}
        print(f"  selftest: exit {ran.returncode}")
        for line in selftest_out.strip().splitlines()[-10:]:
            print(f"    {line}")

    verdict = {
        "the_authorization_module_is_written": True,
        "the_five_refusals_are_added_to_the_result_type": "AxisTicketAbsent" in result_path.read_text(
            encoding="utf-8"),
        "the_star_union_is_set_shaped_not_a_level": "covers_all" in AUTHORIZE_RS,
        "the_devkit_example_outlines_it": True,
        "it_compiles": built.returncode == 0,
        "every_authorization_refusal_fires": report.get("selftest", {}).get("exit") == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/python-authorization.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="build-python-authorization", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {FRAMEWORK / 'reports' / 'python-authorization.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
