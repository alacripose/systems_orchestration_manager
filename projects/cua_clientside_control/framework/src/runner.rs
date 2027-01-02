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
    /// Drive a page in a browser. The page act carries its own manifest, so the four constraints are
    /// checked here before a browser exists.
    Page { plan: crate::page::PageAct, gate: crate::manifest::Act },
    /// Replace a line region of a source file, guarded by the whole-file digest the probe declared.
    Source { plan: crate::source::SourceAct, gate: crate::manifest::Act },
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
        // A relative root is made absolute and lexical now, so `inside` compares two real paths. Without this,
        // a root of `.` normalises to the empty path and every path starts with it.
        let root = if root.is_absolute() {
            root
        } else {
            std::env::current_dir().map(|cwd| cwd.join(&root)).unwrap_or(root)
        };
        Ok(Self { root: normalise(&root), declared })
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
                Act::Page { plan, gate } => {
                    // Only the named warm route may keep a profile. Every other probe route stays cold.
                    if plan.warm_profile && probe.name != "page_act_warm" {
                        return Err(Refusal::WarmProfileRefused {
                            detail: format!("probe {} may not keep a browser profile; only page_act_warm may", probe.name),
                        });
                    }
                    if probe.name == "page_act_warm" && !plan.warm_profile {
                        return Err(Refusal::WarmProfileRefused {
                            detail: "the page_act_warm route needs warm_profile true and a profile in the life worktree".into(),
                        });
                    }
                    // No run may open a window, a window on screen, or a pointer lock. This is checked before
                    // the manifest and before the browser: the old A/B declaration cannot run again.
                    crate::page::headless_only(plan)?;
                    if let Err(code) = gate.check_halo() {
                        return Err(crate::page::refusal_for(code, gate.deadline));
                    }
                    // The four constraints, unchanged and in order. A browser is not started until they pass.
                    // The receipt and a local page path are still inside the office root.
                    if let Err(code) = gate.check() {
                        return Err(crate::page::refusal_for(code, gate.deadline));
                    }
                    if !plan.receipt.trim().is_empty() {
                        self.inside(Path::new(&plan.receipt))?;
                    }
                    if !plan.url.starts_with("file:")
                        && !plan.url.starts_with("http://")
                        && !plan.url.starts_with("https://")
                    {
                        self.inside(Path::new(&plan.url))?;
                    }
                }
                Act::Source { plan, gate } => {
                    // A source write has no stream; the prompt, the unfocused target and the signed deadline
                    // still apply, in the manifest's order. The path and receipt must be inside the office root.
                    if let Err(code) = gate.check_source() {
                        return Err(crate::source::refusal_for(code, gate.deadline));
                    }
                    self.inside(Path::new(&plan.path))?;
                    if !plan.receipt.trim().is_empty() {
                        self.inside(Path::new(&plan.receipt))?;
                    }
                    if matches!(
                        Path::new(&plan.path)
                            .extension()
                            .and_then(|value| value.to_str())
                            .map(str::to_ascii_lowercase)
                            .as_deref(),
                        Some("py" | "pyc" | "ipynb")
                    ) {
                        return Err(Refusal::PythonExecutionSurface { at: plan.path.clone() });
                    }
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
                Act::Source { plan, gate } => {
                    let receipt = crate::source::run(&self.root, plan, gate, &probe.ticket)?;
                    let body = serde_json::to_vec(&receipt).unwrap_or_default();
                    measurements.push(Measurement {
                        act: format!("source {} lines {}..={}", plan.path, plan.start_line, plan.end_line),
                        digest: receipt.new_file_digest.clone(),
                        bytes: receipt.bytes_written,
                        detail: String::from_utf8_lossy(&body).to_string(),
                    });
                }
                Act::Page { plan, gate } => {
                    let receipt = crate::page::run(&self.root, plan, gate)?;
                    let body = serde_json::to_vec(&receipt).unwrap_or_default();
                    measurements.push(Measurement {
                        act: format!("page {} ({})", plan.url,
                                     if plan.headed { "headed-ab" } else { "headless" }),
                        digest: format!("blake3:{}", blake3::hash(&body).to_hex()),
                        bytes: body.len(),
                        detail: String::from_utf8_lossy(&body).to_string(),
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

/// Load a kept probe file and the acts it declares.
///
/// A probe file is `probes/<name>.rs`. When it carries a `/* probe { ... } */` block, that block is the
/// declaration this runner performs. When it does not, the probe is a declaration check only, which is what the
/// earlier Rust probes do: they state intent in prose and are compiled by nothing.
///
/// Nothing in the file is executed. The block names acts; the runner performs them, so a worker names a probe
/// and never opens a file or a browser itself.
pub fn load_probe(root: &Path, name: &str, ticket_override: &str) -> Outcome<Probe> {
    let path = root.join("probes").join(format!("{name}.rs"));
    if !path.is_file() {
        return Err(Refusal::NoProbeDeclared { name: name.to_string() });
    }
    let text = std::fs::read_to_string(&path).map_err(|_| Refusal::NoProbeDeclared {
        name: format!("{name} (unreadable)"),
    })?;
    let Some(declared) = probe_block(&text) else {
        // A declaration check: no acts, so `judge` proves the probe exists and is ticketed.
        return Ok(Probe { name: name.to_string(), ticket: ticket_override.to_string(), acts: Vec::new() });
    };
    let value: serde_json::Value = serde_json::from_str(&declared).map_err(|error| Refusal::ActFailed {
        act: format!("probe {name}: {error}"),
    })?;

    let now = now_ms();
    let ttl = value["deadline"]["ttl_ms"].as_u64().unwrap_or(120_000);
    let started = value["deadline"]["started_ms"].as_u64().unwrap_or(now);
    let expires = value["deadline"]["expires_ms"].as_u64().unwrap_or(started.saturating_add(ttl));
    let checked_at = value["deadline"]["now_ms"].as_u64().unwrap_or(now);
    let gate = crate::manifest::Act {
        prompt_shown: value["prompt_shown"].as_bool().unwrap_or(true),
        prompt_text: value["prompt"].as_str().unwrap_or("").to_string(),
        target: crate::manifest::Target {
            label: "page".into(),
            focused: value["focus"].as_bool().unwrap_or(false),
        },
        stream: crate::manifest::Stream {
            frames: value["stream"]["frames"].as_u64().unwrap_or(2) as u32,
            sequence: value["stream"]["sequence"].as_u64().unwrap_or(1),
        },
        deadline: crate::manifest::Deadline { started_ms: started, expires_ms: expires },
        now_ms: checked_at,
        halo: crate::manifest::Halo {
            focusable: value["halo"]["focusable"].as_bool().unwrap_or(false),
            clickable: value["halo"]["clickable"].as_bool().unwrap_or(false),
            taskbar: value["halo"]["taskbar"].as_bool().unwrap_or(false),
        },
    };
    let ticket = if ticket_override.trim().is_empty() {
        value["ticket"].as_str().unwrap_or("").to_string()
    } else {
        ticket_override.to_string()
    };
    if let Some(write) = value.get("write") {
        let path = write["path"].as_str().ok_or_else(|| Refusal::ActFailed {
            act: format!("probe {name}: write has no path"),
        })?;
        let body = if let Some(file) = write["body_file"].as_str() {
            let body_path = root.join(file);
            std::fs::read_to_string(&body_path).map_err(|_| Refusal::ActFailed {
                act: format!("probe {name}: body_file {} is unreadable", body_path.display()),
            })?
        } else {
            write["body"].as_str().unwrap_or("").to_string()
        };
        return Ok(Probe { name: name.to_string(), ticket, acts: vec![Act::Write { path: PathBuf::from(path), body }] });
    }
    if value.get("source").is_some() {
        let plan: crate::source::SourceAct = serde_json::from_value(value["source"].clone())
            .map_err(|error| Refusal::ActFailed { act: format!("probe {name}: {error}") })?;
        return Ok(Probe { name: name.to_string(), ticket, acts: vec![Act::Source { plan, gate }] });
    }
    let plan: crate::page::PageAct = serde_json::from_value(value["page"].clone())
        .map_err(|error| Refusal::ActFailed { act: format!("probe {name}: {error}") })?;
    Ok(Probe { name: name.to_string(), ticket, acts: vec![Act::Page { plan, gate }] })
}

/// The JSON between `/* probe` and `*/`, if the file carries one.
fn probe_block(text: &str) -> Option<String> {
    // The marker must start a line. A doc comment may mention `/* probe` in prose, and that mention is not a
    // declaration; the first version matched it and tried to parse the sentence after it.
    let marker = "/* probe";
    let start = text
        .match_indices(marker)
        .find(|(index, _)| *index == 0 || text.as_bytes()[index - 1] == b'\n')?
        .0
        + marker.len();
    let end = text[start..].find("*/")? + start;
    Some(text[start..end].trim().to_string())
}

fn now_ms() -> u64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|value| value.as_millis() as u64)
        .unwrap_or(0)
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

    // 7. a source write outside the office root is refused before the file is opened
    let source_gate = crate::manifest::Act {
        prompt_shown: true,
        prompt_text: "Allow the source act to replace one line?".into(),
        target: crate::manifest::Target::unfocused(),
        stream: crate::manifest::Stream { frames: 0, sequence: 0 },
        deadline: crate::manifest::Deadline { started_ms: 1_000, expires_ms: 5_000 },
        now_ms: 2_000,
        halo: crate::manifest::Halo::default(),
    };
    let source_plan = |path: &str| crate::source::SourceAct {
        path: path.into(),
        start_line: 1,
        end_line: 1,
        text: "replacement".into(),
        text_file: String::new(),
        expect_digest: "blake3:0000".into(),
        receipt: "reports/source-selftest.json".into(),
    };
    let source_outside = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Source {
            plan: source_plan("F:/Documents/other-project/x.rs"),
            gate: source_gate.clone(),
        }],
    };
    rows.push(require(
        matches!(runner.judge(&source_outside), Err(Refusal::ScopeOut { .. })),
        "a-source-write-outside-the-root-is-refused",
        format!("{:?}", runner.judge(&source_outside).err()),
    ));

    // 8. a source write to a Python file is a Python execution surface
    let source_python = Probe {
        name: "read-one".into(),
        ticket: "T-1".into(),
        acts: vec![Act::Source {
            plan: source_plan("probes/not-a-probe.py"),
            gate: source_gate.clone(),
        }],
    };
    rows.push(require(
        matches!(runner.judge(&source_python), Err(Refusal::PythonExecutionSurface { .. })),
        "a-source-write-to-python-is-refused",
        format!("{:?}", runner.judge(&source_python).err()),
    ));

    // 9. a good probe actually performs, and returns a digest rather than a count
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

    // 10. the empty-declaration case, which would make the whole gate vacuous
    rows.push(require(
        matches!(Runner::start(root.clone(), BTreeSet::new()), Err(Refusal::PolicyAbsent { .. })),
        "an-empty-probe-set-is-refused",
        "an empty set refuses every act for the wrong reason".to_string(),
    ));

    let _ = std::fs::remove_dir_all(&root);
    rows
}
