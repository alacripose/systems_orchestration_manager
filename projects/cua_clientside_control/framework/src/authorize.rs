//! Python authorization: tickets, the civilian stack, the star union, and never an execution surface.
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
