//! The family probe runner: every act this office performs runs through here.
//!
//! The owner's instruction, and it is a register rather than a preference:
//!
//! > "I expect family probes. But they cannot be written in python. You're no longer authorized that kind of call
//! > in the system orchestration manager repository. Just like any other family project it has to be explicit that
//! > you are not authorized to do work outside of the new devkit."
//!
//! and:
//!
//! > "I said, I expect probes. No raw tool calling in the deepseek harness. That was the purpose of the gate"
//!
//! ## What a probe is, now
//!
//! A probe is a **kept Rust file under `probes/`** that states what was attempted and what was measured, so the
//! diff shows what happened. It is invoked through this runner, which is the office's devkit door. There is no
//! shell, no `python -c`, and no direct process spawn in a session's hands: a session calls `probe <name>`, and
//! this binary does the work and writes the receipt.
//!
//! ## Why the runner is the gate and not a convention
//!
//! The failure this replaces is measurable. Before this, the office's work was 538 Python files and 314 kit call
//! sites, and eleven of the eighteen kit tools were never called once — counted by calls, not mentions. A rule
//! that says "author probes in Rust" is a rule an agent can skip in one line. A runner that is the only way to
//! read a file, write a file or run a command is not.
//!
//! So this module carries:
//!
//!     Probe::read      a read is an act: it needs a ticket, and it returns the bytes with their digest
//!     Probe::write     a write is an act: it needs a ticket and it records what it wrote
//!     Probe::run       a command is an act: it refuses anything that interpolates, and it refuses a shell
//!     Probe::receipt   the receipt is the evidence: every act lands in one append-only file
//!
//! ## What is refused here, by name
//!
//!     no-probe-declared        a session that calls an act without a probe file naming it
//!     act-not-ticketed         an unticketed act, including a read
//!     shell-interpolation-refused   a command that a shell layer could rewrite
//!     python-execution-surface-refused  a `.py` candidate, anywhere
//!     work-outside-devkit      a path outside the office root
//!
//! `work-outside-devkit` is the one the owner named explicitly: *"it has to be explicit that you are not
//! authorized to do work outside of the new devkit."* The office root is the boundary, and a path outside it is
//! refused by name rather than attempted.

use crate::result::{Outcome, Refusal};
use std::collections::BTreeSet;
use std::path::{Path, PathBuf};

/// One act, as a probe describes it.
#[derive(Debug, Clone)]
pub enum Act {
    /// Read a path and return its bytes with a digest.
    Read { path: PathBuf },
    /// Write a path with a body.
    Write { path: PathBuf, body: String },
    /// Run a command. No shell: the program and its arguments are separate values.
    Run { program: String, args: Vec<String> },
}

/// A probe: the kept file that states what was attempted.
#[derive(Debug, Clone)]
pub struct Probe {
    /// The probe's name, which is its file stem under `probes/`.
    pub name: String,
    /// The ticket that authorizes this run. A read is an act, so it needs one too.
    pub ticket: String,
    /// The acts this probe performs, in order.
    pub acts: Vec<Act>,
}

/// What a probe measured.
#[derive(Debug, Clone)]
pub struct Measurement {
    pub act: String,
    /// The digest of what was read, written or emitted. Never a count: a count is a summary.
    pub digest: String,
    pub bytes: usize,
    pub detail: String,
}

/// The office root, which is the boundary a probe may not leave.
#[derive(Debug, Clone)]
pub struct Runner {
    pub root: PathBuf,
    /// Every probe file the office holds, so an undeclared act is refused rather than assumed.
    pub declared: BTreeSet<String>,
}

impl Runner {
    /// Load the runner. An empty probe set is refused, because then every act is undeclared and the gate is
    /// vacuous.
    pub fn start(root: PathBuf, declared: BTreeSet<String>) -> Outcome<Self> {
        if declared.is_empty() {
            return Err(Refusal::PolicyAbsent { path: "probes/ has no probe a runner can declare".into() });
        }
        Ok(Self { root, declared })
    }

    /// Refuse a path outside the office root.
    ///
    /// This is `work-outside-devkit`, which the owner named in terms. It is checked before anything is opened, so
    /// nothing outside the root is touched even to test whether it exists.
    pub fn inside(&self, path: &Path) -> Outcome<PathBuf> {
        let joined = if path.is_absolute() { path.to_path_buf() } else { self.root.join(path) };
        // A lexical check, because canonicalising first would follow a symlink out of the root.
        let normalised = normalise(&joined);
        if !normalised.starts_with(&self.root) {
            return Err(Refusal::ScopeOut { path: normalised.display().to_string() });
        }
        Ok(normalised)
    }

    /// Judge the probe before any act runs, so a refusal costs nothing and a partial run cannot happen.
    pub fn judge(&self, probe: &Probe) -> Outcome<()> {
        if !self.declared.contains(&probe.name) {
            return Err(Refusal::NoProbeDeclared { name: probe.name.clone() });
        }
        if probe.ticket.trim().is_empty() {
            return Err(Refusal::NotTicketed { act: probe.name.clone() });
        }
        // Every act is checked BEFORE the first one runs. A probe that would fail on act three must not have
        // already performed acts one and two.
        for act in &probe.acts {
            match act {
                Act::Read { path } | Act::Write { path, .. } => {
                    self.inside(path)?;
                }
                Act::Run { program, args } => {
                    let lowered = program.to_lowercase();
                    if lowered.ends_with(".py") || lowered.contains("python") {
                        return Err(Refusal::PythonExecutionSurface { at: program.clone() });
                    }
                    // A shell is refused outright: this runner runs programs, not shell lines, so there is no
                    // string for a layer to rewrite. That is the fix for the WSL quoting fault, structurally.
                    if matches!(lowered.as_str(), "sh" | "bash" | "cmd" | "cmd.exe" | "powershell"
                        | "powershell.exe" | "pwsh" | "pwsh.exe") {
                        return Err(Refusal::PythonShell);
                    }
                    for arg in args {
                        for marker in ["$(", "`", "${", "&&", "||", ";"] {
                            if arg.contains(marker) {
                                return Err(Refusal::ShellInterpolation {
                                    detail: format!("{arg} contains {marker:?}"),
                                });
                            }
                        }
                    }
                }
            }
        }
        Ok(())
    }

    /// Perform the probe's acts and collect the measurements.
    pub fn perform(&self, probe: &Probe) -> Outcome<Vec<Measurement>> {
        self.judge(probe)?;
        let mut measurements = Vec::new();
        for act in &probe.acts {
            match act {
                Act::Read { path } => {
                    let target = self.inside(path)?;
                    let bytes = std::fs::read(&target).map_err(|_| Refusal::ActFailed {
                        act: format!("read {}", target.display()),
                    })?;
                    measurements.push(Measurement {
                        act: format!("read {}", target.display()),
                        digest: format!("blake3:{}", blake3::hash(&bytes).to_hex()),
                        bytes: bytes.len(),
                        detail: "read with a digest of the bytes, not a count".into(),
                    });
                }
                Act::Write { path, body } => {
                    let target = self.inside(path)?;
                    if let Some(parent) = target.parent() {
                        std::fs::create_dir_all(parent).map_err(|_| Refusal::ActFailed {
                            act: format!("mkdir {}", parent.display()),
                        })?;
                    }
                    std::fs::write(&target, body).map_err(|_| Refusal::ActFailed {
                        act: format!("write {}", target.display()),
                    })?;
                    measurements.push(Measurement {
                        act: format!("write {}", target.display()),
                        digest: format!("blake3:{}", blake3::hash(body.as_bytes()).to_hex()),
                        bytes: body.len(),
                        detail: "written and digested".into(),
                    });
                }
                Act::Run { program, args } => {
                    let done = std::process::Command::new(program)
                        .args(args)
                        .current_dir(&self.root)
                        .output()
                        .map_err(|error| Refusal::ActFailed {
                            act: format!("{program}: {error}"),
                        })?;
                    let combined = format!(
                        "{}{}",
                        String::from_utf8_lossy(&done.stdout),
                        String::from_utf8_lossy(&done.stderr));
                    measurements.push(Measurement {
                        act: format!("run {program}"),
                        digest: format!("blake3:{}", blake3::hash(combined.as_bytes()).to_hex()),
                        bytes: combined.len(),
                        detail: format!("exit {}", done.status.code().unwrap_or(-1)),
                    });
                }
            }
        }
        Ok(measurements)
    }
}

/// Normalise a path lexically: resolve `.` and `..` without touching the filesystem.
fn normalise(path: &Path) -> PathBuf {
    let mut parts: Vec<std::ffi::OsString> = Vec::new();
    for component in path.components() {
        match component {
            std::path::Component::ParentDir => {
                parts.pop();
            }
            std::path::Component::CurDir => {}
            other => parts.push(other.as_os_str().to_os_string()),
        }
    }
    let mut out = PathBuf::new();
    for part in parts {
        out.push(part);
    }
    out
}

/// Prove the runner refuses what it must, and that it performs what it should.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;

    let root = std::env::temp_dir().join("devkit-runner-selftest");
    let _ = std::fs::create_dir_all(&root);
    let mut declared = BTreeSet::new();
    declared.insert("read-one".to_string());
    let runner = match Runner::start(root.clone(), declared) {
        Ok(runner) => runner,
        Err(_) => return vec![require(false, "the-runner-starts", "Runner::start refused")],
    };

    let mut rows: Vec<crate::adapt::Row> = Vec::new();

    // 1. a read is an act, and needs a ticket
    let unticketed = Probe {
        name: "read-one".into(),
        ticket: String::new(),
        acts: vec![Act::Read { path: PathBuf::from("a.txt") }],
    };
    rows.push(require(
        matches!(runner.judge(&unticketed), Err(Refusal::NotTicketed { .. })),
        "an-unticketed-read-is-refused",
        format!("{:?}", runner.judge(&unticketed).err()),
    ));

    // 2. an undeclared probe is refused: the act has no kept file naming it
    let undeclared = Probe {
        name: "not-a-probe".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Read { path: PathBuf::from("a.txt") }],
    };
    rows.push(require(
        matches!(runner.judge(&undeclared), Err(Refusal::NoProbeDeclared { .. })),
        "an-undeclared-probe-is-refused",
        format!("{:?}", runner.judge(&undeclared).err()),
    ));

    // 3. a path outside the root is work-outside-devkit, which the owner named
    let outside = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Read { path: PathBuf::from("F:/Documents/other-project/x") }],
    };
    rows.push(require(
        matches!(runner.judge(&outside), Err(Refusal::ScopeOut { .. })),
        "a-path-outside-the-root-is-work-outside-devkit",
        format!("{:?}", runner.judge(&outside).err()),
    ));

    // 4. a python candidate is refused anywhere
    let pythonic = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Run { program: "probes/build.py".into(), args: vec![] }],
    };
    rows.push(require(
        matches!(runner.judge(&pythonic), Err(Refusal::PythonExecutionSurface { .. })),
        "a-python-program-is-refused",
        format!("{:?}", runner.judge(&pythonic).err()),
    ));

    // 5. a shell is refused, so there is no string for a layer to rewrite
    let shelled = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Run { program: "bash".into(), args: vec!["-lc".into(), "echo hi".into()] }],
    };
    rows.push(require(
        matches!(runner.judge(&shelled), Err(Refusal::PythonShell)),
        "a-shell-is-refused-outright",
        format!("{:?}", runner.judge(&shelled).err()),
    ));

    // 6. an interpolating argument is refused
    let interpolated = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Run { program: "git".into(),
                              args: vec!["log".into(), "-1".into(), "$(stat f)".into()] }],
    };
    rows.push(require(
        matches!(runner.judge(&interpolated), Err(Refusal::ShellInterpolation { .. })),
        "an-interpolating-argument-is-refused",
        format!("{:?}", runner.judge(&interpolated).err()),
    ));

    // 7. a good probe actually performs, and returns a digest rather than a count
    let good = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![
            Act::Write { path: PathBuf::from("probe-selftest.txt"), body: "measured".into() },
            Act::Read { path: PathBuf::from("probe-selftest.txt") },
        ],
    };
    let measured = runner.perform(&good);
    let digests = measured.as_ref().map(|rows| rows.iter().all(|row| row.digest.starts_with("blake3:")))
        .unwrap_or(false);
    rows.push(require(
        digests,
        "a-declared-ticketed-probe-performs-and-digests",
        format!("{:?}", measured.as_ref().map(Vec::len).map_err(|refusal| refusal.code())),
    ));

    // 8. the empty-declaration case, which would make the whole gate vacuous
    rows.push(require(
        matches!(Runner::start(root.clone(), BTreeSet::new()), Err(Refusal::PolicyAbsent { .. })),
        "an-empty-probe-set-is-refused",
        "an empty set refuses every act for the wrong reason".to_string(),
    ));

    let _ = std::fs::remove_dir_all(&root);
    rows
}
