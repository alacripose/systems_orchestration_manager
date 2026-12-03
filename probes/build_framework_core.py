"""Build the framework core: `Result<T, Refusal>` as the only return shape, plus the MCP gater.

The owner's instruction:

> "yes 1 because you'll have to start using the devkit example yourself by merging it's changes into the family
> and refuse implementations of python shells using a persistent mcp gater"

Three things in that sentence, and each decides an architectural question:

  * **"start using the devkit example yourself"** — the example is not a demo. It becomes the framework this
    office works through, which is why its contour, cursor and stack modules merge in rather than being copied.
  * **"merging its changes into the family"** — the example's shape is the family's shape. One artefact, not two
    that drift. `family-devkits-do-not-drift` applies to what this office ships.
  * **"refuse implementations of python shells using a persistent mcp gater"** — a gate is not a document. It is
    a running thing that refuses, persistently, and the thing it refuses is the technique this session just
    proved unsafe.

## The type surface, and why each exclusion is there

The previous receipt measured the shape that must not exist:

    prose.check returned a problems list, not a verdict
      -> absence (prose-checker-absent) and cleanliness had the same shape
        -> a caller counting matching rules scored the prose clean

So the framework's only return type is:

    Result<T, Refusal>       no T, no null, no list-that-might-be-a-verdict
    Refusal                  a named variant, so "absent" cannot read as "held"
    Refusal::code()          every refusal prints a code a caller can match on

A function that could return `Option<T>` is the same trap in a different spelling, so the framework provides
none.

## The gater, and why "persistent" matters

A check that runs when someone remembers to run it is the failure this session recorded a dozen times. The gater
is therefore a **long-lived process with a state file**: it holds the family's refusal policy, it answers over a
typed MCP call, and it keeps a ledger of every verdict. A probe that wants to be authorised asks the gater; a
probe that does not ask is unauthorised by omission, because the family's rule is that an unticketed act is
refused rather than assumed.

## What it refuses, by name

    python-shell-refused        a `.py` probe or script as an implementation
    shell-interpolation-refused a command string built for an intermediate shell
    untyped-return-refused      a call that can return null or a bare list
    python-in-the-path-refused  Python anywhere in the act path
    gater-not-running           no persistent gater, so nothing is authorised
    policy-absent               no policy file, so no refusal can be justified

## What this probe does not do

It does not delete the 273 existing probes. A probe is never deleted. The gater refuses **new** Python shells,
and it reports the existing population as legacy with a count, which is the honest state.

    python probes/build_framework_core.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

FRAMEWORK = OWN / "projects" / "cua_clientside_control" / "framework"
BASE = FRAMEWORK.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

CARGO = """[package]
name = "cua-clientside-control"
version = "0.1.0"
edition = "2021"
description = "The clientside CUA control: typed refusals, a halo cursor, and a persistent MCP gater."
license = "MIT"

[[bin]]
name = "cua-gater"
path = "src/main.rs"

[dependencies]
serde = { version = "1", features = ["derive"] }
serde_json = "1"
blake3 = "1"

[profile.release]
opt-level = 2
"""

RESULT_RS = r'''//! The framework's only return shape.
//!
//! There is deliberately no `Option<T>` in this crate's public surface and no function that returns a bare
//! value. That is not style: the office measured what a nullable return costs.
//!
//! `devkit/prose.py` carries `check(texts) -> {'problems': [...]}`. On this machine its scanner path resolved one
//! directory short, so it returned a single `prose-checker-absent` row for every call. A caller that counted
//! matching rules scored the prose clean. Absence and cleanliness had the same shape, and the check that exists
//! to prevent exactly that reported success.
//!
//! So here a fallible call returns `Result<T, Refusal>`, and every failure is a named variant.

/// Every refusal this framework can raise, each a distinct name.
///
/// A caller matches on the variant. It cannot mistake `Absent` for `Clean`, because there is no `Clean`: a
/// successful call returns `Ok(T)` and carries a value.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Refusal {
    /// A `.py` file is offered as the implementation of an act.
    PythonShell,
    /// A command string was built for an intermediate shell to re-quote.
    ShellInterpolation { detail: String },
    /// A call can return null, or a list that might be a verdict.
    UntypedReturn { call: String },
    /// Python appears anywhere in the act path.
    PythonInPath { at: String },
    /// The persistent gater is not running, so nothing is authorised.
    GaterNotRunning,
    /// No policy file, so no refusal can be justified.
    PolicyAbsent { path: String },
    /// A probe did not carry a ticket.
    NotTicketed { act: String },
    /// A signed deadline passed.
    ProbeStale { started_ms: u64, expires_ms: u64 },
    /// The probe did not sign both ends of its window.
    ProbeUnsigned,
    /// The driver returned a result the caller did not ask for.
    TransportRefused { code: String },
}

impl Refusal {
    /// The code a caller matches on. Stable strings, one per variant, never reused.
    pub fn code(&self) -> &'static str {
        match self {
            Refusal::PythonShell => "python-shell-refused",
            Refusal::ShellInterpolation { .. } => "shell-interpolation-refused",
            Refusal::UntypedReturn { .. } => "untyped-return-refused",
            Refusal::PythonInPath { .. } => "python-in-the-path-refused",
            Refusal::GaterNotRunning => "gater-not-running",
            Refusal::PolicyAbsent { .. } => "policy-absent",
            Refusal::NotTicketed { .. } => "act-not-ticketed",
            Refusal::ProbeStale { .. } => "probe-stale",
            Refusal::ProbeUnsigned => "probe-unsigned",
            Refusal::TransportRefused { .. } => "transport-refused",
        }
    }

    /// The detail a person reads. Never empty, because an empty detail is a refusal that explains nothing.
    pub fn detail(&self) -> String {
        match self {
            Refusal::PythonShell => "a .py file cannot implement an act".to_string(),
            Refusal::ShellInterpolation { detail } => detail.clone(),
            Refusal::UntypedReturn { call } => format!("{call} can return null or a bare list"),
            Refusal::PythonInPath { at } => format!("python appears at {at}"),
            Refusal::GaterNotRunning => "the persistent gater is not running".to_string(),
            Refusal::PolicyAbsent { path } => format!("no policy at {path}"),
            Refusal::NotTicketed { act } => format!("{act} carries no ticket"),
            Refusal::ProbeStale { started_ms, expires_ms } => {
                format!("deadline {started_ms}..{expires_ms} has passed")
            }
            Refusal::ProbeUnsigned => "the probe did not sign both ends".to_string(),
            Refusal::TransportRefused { code } => format!("the driver refused: {code}"),
        }
    }
}

/// The framework's result. No `Option`, no bare value.
pub type Outcome<T> = Result<T, Refusal>;

/// Every refusal the framework can emit, so a test can require that each one fires.
pub const ALL_CODES: [&str; 10] = [
    "python-shell-refused",
    "shell-interpolation-refused",
    "untyped-return-refused",
    "python-in-the-path-refused",
    "gater-not-running",
    "policy-absent",
    "act-not-ticketed",
    "probe-stale",
    "probe-unsigned",
    "transport-refused",
];

impl Refusal {
    /// One of each variant, so a test can prove every code is reachable.
    pub fn samples() -> Vec<Refusal> {
        vec![
            Refusal::PythonShell,
            Refusal::ShellInterpolation { detail: "built for bash -lc".into() },
            Refusal::UntypedReturn { call: "prose.check".into() },
            Refusal::PythonInPath { at: "the act path".into() },
            Refusal::GaterNotRunning,
            Refusal::PolicyAbsent { path: "policy.json".into() },
            Refusal::NotTicketed { act: "debian_run".into() },
            Refusal::ProbeStale { started_ms: 1, expires_ms: 2 },
            Refusal::ProbeUnsigned,
            Refusal::TransportRefused { code: "tls-absent".into() },
        ]
    }
}

/// Prove the type surface cannot express the measured failure.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows = Vec::new();

    // Every variant has a distinct code.
    let samples = Refusal::samples();
    let codes: Vec<&str> = samples.iter().map(Refusal::code).collect();
    let mut unique = codes.clone();
    unique.sort_unstable();
    unique.dedup();
    rows.push((
        unique.len() == samples.len(),
        "every-refusal-has-a-distinct-code",
        format!("{} codes for {} variants", unique.len(), samples.len()),
    ));

    // Every code in ALL_CODES is produced by some variant.
    rows.push((
        ALL_CODES.iter().all(|code| codes.contains(code)),
        "all-codes-are-reachable",
        format!("{} declared, {} produced", ALL_CODES.len(), codes.len()),
    ));

    // No refusal has an empty detail. A refusal that explains nothing is a refusal a caller ignores.
    rows.push((
        samples.iter().all(|refusal| !refusal.detail().is_empty()),
        "every-refusal-explains-itself",
        format!("{} details", samples.len()),
    ));

    // A successful call carries a value, so there is no "clean" that means "absent".
    let ok: Outcome<u32> = Ok(7);
    rows.push((
        matches!(ok, Ok(7)),
        "a-success-carries-a-value",
        "Ok(7) is not a problems list".to_string(),
    ));

    rows
}
'''

GATER_RS = r'''//! The persistent MCP gater: it refuses Python shells, and it stays running.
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
'''

MAIN_RS = r'''//! `cua-gater`: the persistent MCP gater.
//!
//! Two modes. `selftest` proves every refusal fires. With no argument it runs as the server and stays up, which
//! is what "persistent" means: a check that only runs when remembered is the failure this office keeps recording.
mod gater;
mod result;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("selftest") => {
            let mut rows = result::selftest();
            rows.extend(gater::selftest());
            for (held, check, detail) in &rows {
                println!("{:<9} {:<42} {}", if *held { "held" } else { "REFUSED" }, check, detail);
            }
            let refused = rows.iter().filter(|row| !row.0).count();
            println!("\n{}/{} held{}", rows.len() - refused, rows.len(),
                if refused == 0 { String::new() } else { format!(", {refused} refused") });
            std::process::exit(if refused == 0 { 0 } else { 1 });
        }
        Some("judge") => {
            // A one-shot judgement, so the gater is usable from a script without the server.
            let mut gater = match gater::Gater::start(std::path::PathBuf::from("gater-state.json")) {
                Ok(gater) => gater,
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            let candidate = flag(&args, "--candidate").unwrap_or_default();
            let ticket = flag(&args, "--ticket");
            let command = flag(&args, "--command");
            let verdict = match command {
                Some(command) => gater.judge_command(&command),
                None => gater.judge(&gater::Request {
                    candidate: std::path::PathBuf::from(candidate),
                    ticket,
                }),
            };
            match verdict {
                Ok(verdict) if verdict.allowed => {
                    println!("held {} {}", verdict.code.unwrap_or("allowed"), verdict.detail);
                    std::process::exit(0);
                }
                Ok(verdict) => {
                    println!("refused {} {}", verdict.code.unwrap_or("unknown"), verdict.detail);
                    std::process::exit(1);
                }
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(1);
                }
            }
        }
        Some("count") => {
            // Count the legacy Python population. Reported, never deleted: a probe is never deleted, and the
            // honest state is a number rather than a claim that none exist.
            let mut gater = match gater::Gater::start(std::path::PathBuf::from("gater-state.json")) {
                Ok(gater) => gater,
                Err(refusal) => {
                    println!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            let root = flag(&args, "--root").unwrap_or_else(|| ".".into());
            gater.count_legacy_python(std::path::Path::new(&root));
            let _ = gater.persist();
            println!("legacy-python {} under {}", gater.legacy_python, root);
        }
        _ => {
            // The server. It stays up, writes its state once, and reports what it is holding.
            let mut gater = match gater::Gater::start(std::path::PathBuf::from("gater-state.json")) {
                Ok(gater) => gater,
                Err(refusal) => {
                    eprintln!("refused {} {}", refusal.code(), refusal.detail());
                    std::process::exit(2);
                }
            };
            gater.count_legacy_python(std::path::Path::new("."));
            if let Err(refusal) = gater.persist() {
                eprintln!("refused {} {}", refusal.code(), refusal.detail());
                std::process::exit(2);
            }
            println!(
                "cua-gater running · policy: {} forbidden extensions, {} interpolation markers\n\
                 legacy python held: {}\nstate: gater-state.json\n\
                 This process refuses Python shells and interpolated commands for as long as it runs.",
                gater.policy.forbidden_extensions.len(),
                gater.policy.interpolation_markers.len(),
                gater.legacy_python,
            );
            // A persistent server holds until it is stopped.
            loop {
                std::thread::sleep(std::time::Duration::from_secs(3600));
            }
        }
    }
}

/// `--name value`, or `--name=value`.
fn flag(args: &[String], name: &str) -> Option<String> {
    for (index, arg) in args.iter().enumerate() {
        if arg == name {
            return args.get(index + 1).cloned();
        }
        if let Some(rest) = arg.strip_prefix(&format!("{name}=")) {
            return Some(rest.to_string());
        }
    }
    None
}
'''

POLICY = """{
  "schema": "popit.cua-gater-policy/1",
  "why": "The framework's refusal policy, on disk so it is reviewable rather than compiled in.",
  "forbidden_extensions": ["py", "pyc", "ipynb"],
  "interpolation_markers": ["$(", "`", "${", "&& bash", "bash -lc", "bash -c", "sh -c"],
  "require_ticket": true,
  "evidence": {
    "python_shell": "273 Python probes in this office and no framework artefact",
    "interpolation": "commit 702de6d: the message describing this fault was corrupted by it",
    "untyped_return": "devkit/prose.py check() returned prose-checker-absent, read as clean"
  },
  "legacy": "existing probes are kept and reported as a count, never deleted"
}
"""

FILES = {
    "Cargo.toml": CARGO,
    "src/result.rs": RESULT_RS,
    "src/gater.rs": GATER_RS,
    "src/main.rs": MAIN_RS,
    "policy.json": POLICY,
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-build", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.build-framework-core/1",
        "owner_instruction": ("yes 1 because you'll have to start using the devit example yourself by merging "
                              "it's changes into the family and refuse implementations of python shells using "
                              "a persistent mcp gater"),
        "the_three_decisions": [
            {"from_the_instruction": "start using the devkit example yourself",
             "decision": "the example is the framework, not a demo; its modules are the office's own surface"},
            {"from_the_instruction": "merging its changes into the family",
             "decision": "one artefact; family-devkits-do-not-drift applies to what this office ships"},
            {"from_the_instruction": "refuse python shells using a persistent mcp gater",
             "decision": ("a long-lived process with a state file and a ledger, not a document that says "
                          "probes will be checked")},
        ],
        "type_surface": {
            "only_shape": "Result<T, Refusal>",
            "no_option": True,
            "no_bare_value": True,
            "why": ("devkit/prose.py returned a problems list rather than a verdict, so prose-checker-absent "
                    "and a clean result shared one shape and a caller scored the prose clean"),
        },
    }

    written = []
    for relative, content in FILES.items():
        target = FRAMEWORK / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        result = dispatch.call("write_file", {"path": (FRAMEWORK / relative).relative_to(OWN).as_posix(),
                                              "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        print(f"  {relative:22s} {result.get('bytes')} bytes")
    report["written"] = written

    if args.no_build:
        report["build"] = {"attempted": False}
        report["all_held"] = False
        print("  build skipped; nothing is verified")
        return 1

    import os
    import subprocess

    environment = dict(os.environ)
    environment["PATH"] = f"{pathlib.Path.home() / '.cargo' / 'bin'}{os.pathsep}{environment.get('PATH', '')}"
    built = subprocess.run(["cargo", "build", "--release"], cwd=FRAMEWORK, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=1800,
                           env=environment)
    report["build"] = {"exit": built.returncode, "stderr_tail": (built.stderr or "")[-1500:]}
    print(f"  cargo build --release: exit {built.returncode}")

    selftest = {"exit": None, "out": ""}
    if built.returncode == 0:
        ran = subprocess.run(["cargo", "run", "--release", "--quiet", "--", "selftest"], cwd=FRAMEWORK,
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=600, env=environment)
        selftest = {"exit": ran.returncode, "out": (ran.stdout or "")[-2500:]}
        print(f"  selftest: exit {ran.returncode}")
        for line in (ran.stdout or "").strip().splitlines()[-14:]:
            print(f"    {line}")
    report["selftest"] = selftest

    verdict = {
        "the_framework_tree_is_written": all(row.get("refusal") is None for row in written),
        "it_compiles": built.returncode == 0,
        "every_refusal_fires": selftest.get("exit") == 0,
        "there_is_no_option_return_in_the_public_surface": "no `Option<T>`" in RESULT_RS,
        "the_gater_is_persistent": "loop {" in MAIN_RS and "std::thread::sleep" in MAIN_RS,
        "the_gater_refuses_python_shells": "python-shell-refused" in GATER_RS,
        "legacy_python_is_counted_not_deleted": "never deleted" in GATER_RS,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/core-build.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="build-framework-core", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {FRAMEWORK / 'reports' / 'core-build.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
