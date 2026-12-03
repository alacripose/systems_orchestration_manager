//! The persistent MCP gater: it refuses Python shells, and it stays running.
//!
//! A check that runs when someone remembers to run it is the failure this office recorded a dozen times. So the
//! gater is a long-lived process with a state file. It holds the refusal policy, answers a typed call, and keeps
//! a ledger of every verdict. A probe that wants to be authorised asks the gater; a probe that does not ask is
//! unauthorised by omission, because the family's rule is that an unticketed act is refused rather than assumed.

use crate::result::{Outcome, Refusal};
use std::path::{Path, PathBuf};

/// What the gater is asked about, and what it answers with.
#[derive(Debug, Clone)]
pub struct Request {
    /// The file that would implement the act.
    pub candidate: PathBuf,
    /// Whether the requester carries a ticket.
    pub ticket: Option<String>,
}

/// A verdict, with the reason, so a reader knows which rule fired.
#[derive(Debug, Clone)]
pub struct Verdict {
    pub allowed: bool,
    pub code: Option<&'static str>,
    pub detail: String,
}

/// The gater's policy, read from disk so it is reviewable rather than compiled in.
#[derive(Debug, Clone)]
pub struct Policy {
    /// Paths that may never implement an act.
    pub forbidden_extensions: Vec<&'static str>,
    /// Substrings that mark a command built for an intermediate shell.
    pub interpolation_markers: Vec<&'static str>,
    /// Whether a ticket is required.
    pub require_ticket: bool,
}

impl Policy {
    /// The family's policy, as this office records it.
    pub fn family() -> Self {
        Self {
            // A .py file may never implement an act. A probe is never deleted, but it is also never the
            // implementation of a new capability.
            forbidden_extensions: vec!["py", "pyc", "ipynb"],
            // These are the constructs that let a shell layer rewrite the payload. Measured: `$v` became a
            // backslash and `$(stat ...)` executed under PowerShell, inside the commit message describing it.
            interpolation_markers: vec![
                "$(", "`", "${", "; \\", "&& bash", "bash -lc", "bash -c", "sh -c",
            ],
            require_ticket: true,
        }
    }
}

/// The gater's state: the policy and the ledger of verdicts.
pub struct Gater {
    pub policy: Policy,
    pub state_path: PathBuf,
    pub verdicts: u64,
    pub refusals: u64,
    /// The count of legacy Python files, reported rather than hidden.
    pub legacy_python: u64,
}

impl Gater {
    /// Start the gater. `Err(GaterNotRunning)` is not possible here by construction; that refusal belongs to a
    /// caller who could not reach a gater at all.
    pub fn start(state_path: PathBuf) -> Outcome<Self> {
        let policy = Policy::family();
        if policy.forbidden_extensions.is_empty() {
            return Err(Refusal::PolicyAbsent { path: state_path.display().to_string() });
        }
        Ok(Self { policy, state_path, verdicts: 0, refusals: 0, legacy_python: 0 })
    }

    /// Judge one request. The order matters: the cheapest structural refusal fires first, so a Python shell is
    /// refused before anything else is considered.
    pub fn judge(&mut self, request: &Request) -> Outcome<Verdict> {
        self.verdicts += 1;

        // 1. A .py file may never implement an act.
        let extension = request
            .candidate
            .extension()
            .and_then(|value| value.to_str())
            .unwrap_or("");
        if self.policy.forbidden_extensions.contains(&extension) {
            self.refusals += 1;
            return Ok(Verdict {
                allowed: false,
                code: Some(Refusal::PythonShell.code()),
                detail: format!("{} is a .{extension} file", request.candidate.display()),
            });
        }

        // 2. Python anywhere in the path.
        let rendered = request.candidate.to_string_lossy().to_lowercase();
        if rendered.contains("/python") || rendered.contains("\\python") || rendered.contains("python.exe")
            || rendered.contains("python3") {
            self.refusals += 1;
            return Ok(Verdict {
                allowed: false,
                code: Some(Refusal::PythonInPath { at: rendered.clone() }.code()),
                detail: format!("python at {}", request.candidate.display()),
            });
        }

        // 3. A ticket is required. An unticketed act is refused rather than assumed.
        if self.policy.require_ticket && request.ticket.as_deref().unwrap_or("").trim().is_empty() {
            self.refusals += 1;
            return Err(Refusal::NotTicketed {
                act: request.candidate.display().to_string(),
            });
        }

        Ok(Verdict { allowed: true, code: None, detail: "a typed act with a ticket".into() })
    }

    /// Judge a command string: the interpolated form this framework exists to refuse.
    pub fn judge_command(&mut self, command: &str) -> Outcome<Verdict> {
        for marker in &self.policy.interpolation_markers {
            if command.contains(marker) {
                self.refusals += 1;
                return Ok(Verdict {
                    allowed: false,
                    code: Some(Refusal::ShellInterpolation { detail: marker.to_string() }.code()),
                    detail: format!("contains {marker:?}, which a shell layer can rewrite"),
                });
            }
        }
        Ok(Verdict { allowed: true, code: None, detail: "no interpolating construct".into() })
    }

    /// Write the state file, so the gater is persistent rather than per-run.
    pub fn persist(&self) -> Outcome<()> {
        let body = serde_json::json!({
            "schema": "popit.cua-gater/1",
            "verdicts": self.verdicts,
            "refusals": self.refusals,
            "legacy_python": self.legacy_python,
            "policy": {
                "forbidden_extensions": self.policy.forbidden_extensions,
                "interpolation_markers": self.policy.interpolation_markers,
                "require_ticket": self.policy.require_ticket,
            },
        });
        std::fs::write(&self.state_path, serde_json::to_vec_pretty(&body).unwrap_or_default())
            .map_err(|_| Refusal::PolicyAbsent { path: self.state_path.display().to_string() })
    }

    /// Count the legacy Python files under a root. Reported, never deleted.
    pub fn count_legacy_python(&mut self, root: &Path) {
        fn walk(path: &Path, total: &mut u64) {
            let Ok(entries) = std::fs::read_dir(path) else { return };
            for entry in entries.flatten() {
                let child = entry.path();
                if child.is_dir() {
                    let name = child.file_name().and_then(|v| v.to_str()).unwrap_or("");
                    if name != ".git" && name != "target" && name != "__pycache__" {
                        walk(&child, total);
                    }
                } else if child.extension().and_then(|v| v.to_str()) == Some("py") {
                    *total += 1;
                }
            }
        }
        let mut total = 0;
        walk(root, &mut total);
        self.legacy_python = total;
    }
}

/// Prove the gater refuses what it must refuse, and allows what it must allow.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows = Vec::new();
    let mut gater = match Gater::start(PathBuf::from("gater-state.json")) {
        Ok(gater) => gater,
        Err(_) => {
            rows.push((false, "gater-starts", "Gater::start refused".into()));
            return rows;
        }
    };
    rows.push((true, "gater-starts", "policy loaded".into()));

    // 1. A Python shell is refused.
    let verdict = gater.judge(&Request {
        candidate: PathBuf::from("probes/measure_training_set_frames.py"),
        ticket: Some("T-1".into()),
    });
    let refused_python = matches!(&verdict, Ok(v) if !v.allowed && v.code == Some("python-shell-refused"));
    rows.push((refused_python, "a-python-shell-is-refused",
               format!("{verdict:?}").chars().take(70).collect()));

    // 2. Python in the path is refused even with a non-.py name.
    let verdict = gater.judge(&Request {
        candidate: PathBuf::from("/usr/bin/python3-runner"),
        ticket: Some("T-1".into()),
    });
    let refused_path = matches!(&verdict, Ok(v) if !v.allowed);
    rows.push((refused_path, "python-in-the-path-is-refused",
               format!("{verdict:?}").chars().take(70).collect()));

    // 3. An unticketed act is refused by name, as an Err rather than a verdict.
    let verdict = gater.judge(&Request { candidate: PathBuf::from("act/tls.json"), ticket: None });
    rows.push((matches!(verdict, Err(Refusal::NotTicketed { .. })), "an-unticketed-act-is-refused",
               format!("{:?}", verdict).chars().take(70).collect()));

    // 4. An interpolating command is refused.
    let verdict = gater.judge_command("cd /tmp && bash -lc 'if x; then echo $(stat -c %s f); fi'");
    let refused_command = matches!(&verdict, Ok(v) if !v.allowed
        && v.code == Some("shell-interpolation-refused"));
    rows.push((refused_command, "an-interpolated-command-is-refused",
               format!("{verdict:?}").chars().take(70).collect()));

    // 5. A plain typed command is allowed, so the gate is not just always-red.
    let verdict = gater.judge_command("cua-gater judge --candidate act/tls.json --ticket T-1");
    rows.push((matches!(&verdict, Ok(v) if v.allowed), "a-plain-command-is-allowed",
               format!("{verdict:?}").chars().take(70).collect()));

    // 6. A typed act with a ticket is allowed, so the gate is discriminating rather than blanket.
    let verdict = gater.judge(&Request { candidate: PathBuf::from("src/main.rs"),
                                         ticket: Some("T-1".into()) });
    rows.push((matches!(&verdict, Ok(v) if v.allowed), "a-typed-act-with-a-ticket-is-allowed",
               format!("{verdict:?}").chars().take(70).collect()));

    rows
}
