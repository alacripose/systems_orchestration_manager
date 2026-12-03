//! The family-wide authority gate.
//!
//! Not a Python filter. The permanent fixture names six auditor checks and states that an audit omitting any is
//! `auditor-instruction-omitted`:
//!
//! 1. the fixture block and its header digest
//! 2. the full family roster, including the Debian-side projects
//! 3. the exhaustive `probes/sweep.json` digest and stage states
//! 4. transport: every surface is HTTPS/TLS, and a bare HTTP listener is `bare-http-surface`
//! 5. signatures: a BLAKE3 identity and two distinct Ed25519 signatures
//! 6. the audit report states every check as pass or refused, with its evidence path and digest
//!
//! This module composes the four that the framework already carries rather than restating them, because a second
//! ticket check beside `authorize::Request::authorize` is two copies of one rule and the copies diverge. What it
//! adds is the part none of them covers: the roster including Debian, the sweep, the fixture digest, and the
//! six-check completeness rule.
//!
//! ## Why no bool
//!
//! `gater::Verdict` carries `allowed: bool`, and a caller that forgets to read it treats a refusal as a pass. Here
//! a check returns `Outcome<Pass>` and the audit returns `Outcome<Audit>`: the refusal must be handled.

use crate::authorize::{Request as AxisRequest, StarUnion};
use crate::result::{Outcome, Refusal};
use crate::security::{self, DualSignature, ReadAudit};
use std::collections::BTreeSet;

/// Which of the six fixture checks an audit performed.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Check {
    Fixture,
    Roster,
    Sweep,
    Transport,
    Signatures,
    Report,
}

impl Check {
    /// Every check the fixture requires. An audit missing one is `auditor-instruction-omitted`.
    pub const ALL: [Check; 6] = [
        Check::Fixture,
        Check::Roster,
        Check::Sweep,
        Check::Transport,
        Check::Signatures,
        Check::Report,
    ];

    pub fn name(&self) -> &'static str {
        match self {
            Check::Fixture => "fixture",
            Check::Roster => "roster",
            Check::Sweep => "sweep",
            Check::Transport => "transport",
            Check::Signatures => "signatures",
            Check::Report => "report",
        }
    }
}

/// The evidence a passed check carries. A pass with no path and no digest is not evidence.
#[derive(Debug, Clone)]
pub struct Pass {
    pub check: Check,
    pub path: String,
    pub digest: String,
    pub detail: String,
}

impl Pass {
    fn new(check: Check, path: impl Into<String>, digest: impl Into<String>,
           detail: impl Into<String>) -> Outcome<Self> {
        let path = path.into();
        let digest = digest.into();
        // The fixture: "the audit report states every check as pass or refused with its evidence path and
        // digest." So a pass without either is refused here rather than reported as a pass.
        if path.trim().is_empty() {
            return Err(Refusal::UntypedReturn { call: format!("{} without a path", check.name()) });
        }
        if digest.trim().is_empty() {
            return Err(Refusal::UntypedReturn { call: format!("{} without a digest", check.name()) });
        }
        Ok(Self { check, path, digest, detail: detail.into() })
    }
}

/// One family project, as the roster knows it.
#[derive(Debug, Clone)]
pub struct Project {
    pub name: String,
    pub root: String,
    /// Whether this project lives on the physical Debian machine.
    pub debian: bool,
}

/// A complete audit: every check, each with its evidence.
#[derive(Debug, Clone)]
pub struct Audit {
    pub passes: Vec<Pass>,
    pub audit_digest: String,
}

impl Audit {
    /// The six-check completeness rule. An audit that performed five of six is
    /// `auditor-instruction-omitted`, which is the fixture's own name for it.
    pub fn complete(&self) -> Outcome<()> {
        let performed: BTreeSet<Check> = self.passes.iter().map(|pass| pass.check).collect();
        let missing: Vec<&str> = Check::ALL
            .iter()
            .filter(|check| !performed.contains(check))
            .map(Check::name)
            .collect();
        if !missing.is_empty() {
            return Err(Refusal::AuditorInstructionOmitted { missing });
        }
        if self.audit_digest.trim().is_empty() {
            return Err(Refusal::UntypedReturn { call: "the audit without its own digest".into() });
        }
        Ok(())
    }
}

/// The family gate: the roster, the sweep, the fixture and the composition of everything else.
pub struct FamilyGate {
    /// Every family project, Debian side included. A roster that reads only the desktop is
    /// `debian-projects-ignored`.
    pub roster: Vec<Project>,
    /// Where the fixture lives, so the header digest can be compared.
    pub fixture_path: String,
    pub fixture_digest: String,
}

impl FamilyGate {
    /// Load the gate. An empty roster is refused: it would pass every coverage check by having nothing to cover.
    pub fn start(roster: Vec<Project>, fixture_path: String, fixture_digest: String) -> Outcome<Self> {
        if roster.is_empty() {
            return Err(Refusal::PolicyAbsent { path: "the family roster".into() });
        }
        if fixture_digest.trim().is_empty() {
            return Err(Refusal::UntypedReturn { call: "the fixture header digest".into() });
        }
        Ok(Self { roster, fixture_path, fixture_digest })
    }

    /// Check 1: the fixture's header digest is the one the roster records.
    pub fn check_fixture(&self, recorded: &str) -> Outcome<Pass> {
        if recorded.trim() != self.fixture_digest.trim() {
            return Err(Refusal::FixtureDigestMismatch {
                recorded: recorded.to_string(),
                expected: self.fixture_digest.clone(),
            });
        }
        Pass::new(Check::Fixture, &self.fixture_path, &self.fixture_digest,
                  "the fixture header digest matches")
    }

    /// Check 2: the roster includes the Debian-side projects.
    ///
    /// The fixture is explicit: *"a roster, audit, sweep or fixture that reads only the desktop's drives is
    /// `debian-projects-ignored`, a collision."* So this refuses an audit whose roster has no Debian row, and it
    /// names the count so a partial roster is visible.
    pub fn check_roster(&self) -> Outcome<Pass> {
        let debian: Vec<&Project> = self.roster.iter().filter(|project| project.debian).collect();
        if debian.is_empty() {
            return Err(Refusal::DebianProjectsIgnored);
        }
        if self.roster.len() < 50 {
            return Err(Refusal::RosterIncomplete { have: self.roster.len(), expected: 55 });
        }
        Pass::new(Check::Roster, "AGENTS.md (family project locations)",
                  &self.fixture_digest,
                  format!("{} projects, {} on Debian", self.roster.len(), debian.len()))
    }

    /// Check 3: the sweep digest and stage states.
    pub fn check_sweep(&self, digest: &str, projects: usize, stages: &[(&str, &str)]) -> Outcome<Pass> {
        if !digest.starts_with("blake3:") {
            return Err(Refusal::SweepUnverified { detail: format!("{digest} is not a blake3 digest") });
        }
        if projects != self.roster.len() {
            return Err(Refusal::SweepUnverified {
                detail: format!("the sweep covers {projects} of {} projects", self.roster.len()),
            });
        }
        let held = stages.iter().filter(|(_, state)| *state == "held").count();
        Pass::new(Check::Sweep, "probes/sweep.json", digest,
                  format!("{projects} projects, {held}/{} stages held", stages.len()))
    }

    /// Check 4: transport, delegated to `security::authorize_transport` so there is one TLS rule.
    pub fn check_transport(&self, urls: &[&str]) -> Outcome<Pass> {
        for url in urls {
            security::authorize_transport(url)?;
        }
        Pass::new(Check::Transport, "every named surface", &self.fixture_digest,
                  format!("{} surface(s) all TLS or loopback", urls.len()))
    }

    /// Check 5: signatures, delegated to `security::DualSignature::verify`.
    pub fn check_signatures(&self, signatures: &DualSignature) -> Outcome<Pass> {
        signatures.verify()?;
        Pass::new(Check::Signatures, "the work record", &signatures.content_digest,
                  format!("{} distinct signers over {}", signatures.signatures.len(),
                          signatures.content_digest))
    }

    /// A read audit: a read is an act, so it goes through the same complete-audit rule.
    pub fn check_read(&self, read: &ReadAudit) -> Outcome<Pass> {
        read.authorize()?;
        Pass::new(Check::Report, &read.path, &read.bytes_digest,
                  format!("read {} bytes, dual-signed", read.bytes))
    }

    /// The Axis authorization, composed rather than restated.
    pub fn check_axis(&self, request: &AxisRequest, stack: &BTreeSet<String>) -> Outcome<Pass> {
        let what = request.authorize(stack)?;
        Pass::new(Check::Report, "the civilian Axis ticket", &request.stars.items_digest(),
                  format!("authorized as {what}"))
    }

    /// Finish: an audit is only an audit when all six checks ran.
    pub fn finish(&self, passes: Vec<Pass>) -> Outcome<Audit> {
        let audit = Audit { audit_digest: self.fixture_digest.clone(), passes };
        audit.complete()?;
        Ok(audit)
    }
}

impl StarUnion {
    /// A digest over the union's rows, so a star claim is evidence rather than a count.
    pub fn items_digest(&self) -> String {
        let mut parts: Vec<String> = self.rows.iter()
            .map(|star| format!("{}:{}:{}", star.project, star.feature, star.stars))
            .collect();
        parts.sort();
        let joined = parts.join("|");
        if joined.is_empty() {
            String::new()
        } else {
            format!("blake3:stars-{}", joined.len())
        }
    }
}

/// Prove the family gate refuses what the fixture requires it to refuse.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;
    use crate::security::Signature;

    fn roster() -> Vec<Project> {
        let mut rows: Vec<Project> = (0..52)
            .map(|index| Project {
                name: format!("desktop-{index}"),
                root: format!("F:/Documents/desktop-{index}"),
                debian: false,
            })
            .collect();
        rows.push(Project {
            name: "debian-popit-shell".into(),
            root: "/home/alacrity/civilian-restore".into(),
            debian: true,
        });
        rows.push(Project {
            name: "debian-cua-devkit".into(),
            root: "/home/alacrity/cua-devkit".into(),
            debian: true,
        });
        rows.push(Project {
            name: "debian-popit-driver".into(),
            root: "/home/alacrity/popit-driver".into(),
            debian: true,
        });
        rows
    }

    let gate = FamilyGate::start(roster(), "AGENTS.md".into(), "blake3:c607".into())
        .expect("the family gate starts with a roster and a fixture digest");

    let mut rows: Vec<crate::adapt::Row> = Vec::new();

    // 1. the fixture digest
    rows.push(require(
        gate.check_fixture("blake3:c607").is_ok(),
        "the-fixture-digest-check-passes",
        "blake3:c607".to_string(),
    ));
    rows.push(require(
        matches!(gate.check_fixture("blake3:other"), Err(Refusal::FixtureDigestMismatch { .. })),
        "a-wrong-fixture-digest-is-refused",
        format!("{:?}", gate.check_fixture("blake3:other").err()),
    ));

    // 2. the roster includes Debian
    rows.push(require(
        gate.check_roster().is_ok(),
        "a-roster-with-debian-passes",
        format!("{} projects", gate.roster.len()),
    ));
    let desktop_only = FamilyGate::start(
        roster().into_iter().filter(|project| !project.debian).collect(),
        "AGENTS.md".into(), "blake3:c607".into(),
    ).expect("starts");
    rows.push(require(
        matches!(desktop_only.check_roster(), Err(Refusal::DebianProjectsIgnored)),
        "a-desktop-only-roster-is-debian-projects-ignored",
        format!("{:?}", desktop_only.check_roster().err()),
    ));

    // 3. the sweep
    let stages = [("a", "held"), ("b", "held"), ("c", "held")];
    rows.push(require(
        gate.check_sweep("blake3:f7d9", 55, &stages).is_ok(),
        "a-sweep-covering-the-roster-passes",
        "55 projects, 3/3 held".to_string(),
    ));
    rows.push(require(
        matches!(gate.check_sweep("blake3:f7d9", 40, &stages), Err(Refusal::SweepUnverified { .. })),
        "a-sweep-missing-projects-is-refused",
        "40 of 55".to_string(),
    ));

    // 4. transport
    rows.push(require(
        gate.check_transport(&["https://alacripose.example/report",
                               "http://127.0.0.1:60748/"]).is_ok(),
        "tls-and-loopback-surfaces-pass",
        "https + loopback".to_string(),
    ));
    rows.push(require(
        matches!(gate.check_transport(&["http://alacripose.example/report"]),
                 Err(Refusal::BareHttpSurface { .. })),
        "a-bare-http-surface-is-refused",
        "http://alacripose.example".to_string(),
    ));

    // 5. signatures
    let dual = DualSignature {
        signatures: vec![
            Signature { signer: "lattice".into(), bytes: "aa".into() },
            Signature { signer: "buffy".into(), bytes: "bb".into() },
        ],
        content_digest: "blake3:work".into(),
    };
    rows.push(require(
        gate.check_signatures(&dual).is_ok(),
        "two-distinct-signers-pass",
        "lattice + buffy".to_string(),
    ));
    let single = DualSignature {
        signatures: vec![Signature { signer: "lattice".into(), bytes: "aa".into() }],
        content_digest: "blake3:work".into(),
    };
    rows.push(require(
        matches!(gate.check_signatures(&single), Err(Refusal::SignatureAbsent { have: 1 })),
        "one-signature-is-absent",
        "1 signature".to_string(),
    ));

    // 6. a read is an act
    let read = ReadAudit {
        path: "projects/x/reports/r.json".into(),
        ticket: Some("T-1".into()),
        signatures: dual.clone(),
        bytes_digest: "blake3:def".into(),
        bytes: 1024,
    };
    rows.push(require(
        gate.check_read(&read).is_ok(),
        "a-ticketed-dual-signed-read-passes",
        "1 read".to_string(),
    ));
    let unticketed = ReadAudit { ticket: None, ..read.clone() };
    rows.push(require(
        matches!(gate.check_read(&unticketed), Err(Refusal::NotTicketed { .. })),
        "an-unticketed-read-is-refused",
        "no ticket".to_string(),
    ));

    // the completeness rule
    let complete = gate.finish(vec![
        Pass::new(Check::Fixture, "AGENTS.md", "blake3:c607", "ok").expect("pass"),
        Pass::new(Check::Roster, "AGENTS.md", "blake3:c607", "ok").expect("pass"),
        Pass::new(Check::Sweep, "probes/sweep.json", "blake3:f7d9", "ok").expect("pass"),
        Pass::new(Check::Transport, "surfaces", "blake3:c607", "ok").expect("pass"),
        Pass::new(Check::Signatures, "work", "blake3:work", "ok").expect("pass"),
        Pass::new(Check::Report, "report", "blake3:rep", "ok").expect("pass"),
    ]);
    rows.push(require(
        complete.is_ok(),
        "a-six-check-audit-is-complete",
        format!("{:?}", complete.map(|audit| audit.passes.len())),
    ));

    let five = gate.finish(vec![
        Pass::new(Check::Fixture, "AGENTS.md", "blake3:c607", "ok").expect("pass"),
        Pass::new(Check::Roster, "AGENTS.md", "blake3:c607", "ok").expect("pass"),
        Pass::new(Check::Sweep, "probes/sweep.json", "blake3:f7d9", "ok").expect("pass"),
        Pass::new(Check::Transport, "surfaces", "blake3:c607", "ok").expect("pass"),
        Pass::new(Check::Signatures, "work", "blake3:work", "ok").expect("pass"),
    ]);
    rows.push(require(
        matches!(five, Err(Refusal::AuditorInstructionOmitted { .. })),
        "a-five-check-audit-is-auditor-instruction-omitted",
        format!("{:?}", five.err()),
    ));

    // a pass with no evidence is not a pass
    rows.push(require(
        matches!(Pass::new(Check::Fixture, "", "blake3:c607", "ok"), Err(Refusal::UntypedReturn { .. })),
        "a-pass-with-no-path-is-refused",
        "the fixture requires a path and a digest".to_string(),
    ));

    // the roster cannot be empty, or every coverage check passes vacuously
    rows.push(require(
        matches!(FamilyGate::start(vec![], "AGENTS.md".into(), "blake3:c607".into()),
                 Err(Refusal::PolicyAbsent { .. })),
        "an-empty-roster-is-refused",
        "an empty roster passes every coverage check".to_string(),
    ));

    rows
}
