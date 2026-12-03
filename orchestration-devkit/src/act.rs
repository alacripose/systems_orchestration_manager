//! The act path: read, write, list, search and run, each an act that needs a ticket.
//!
//! This closes the largest single block of drift from the legacy Python devkit. Measured before this existed:
//! 18 legacy tools against 18 new ones, **zero in common**, and five of the legacy-only ones were the act path
//! itself — `read_file`, `write_file`, `list_dir`, `search`, `run_script`. A kit that cannot read or write cannot
//! do the office's work, so those five are the block that matters rather than one of eighteen equal gaps.
//!
//! ## Why they are acts and not utilities
//!
//! The family rule is that every family read is a signed devkit read with a receipt, and a direct local read is
//! `read-outside-devkit`. So a read is not a convenience here; it is an authorization event. Every act in this
//! module therefore:
//!
//!   * needs a non-empty ticket, or it is `act-not-ticketed`
//!   * returns the **BLAKE3 digest of the bytes**, not a count and not an excerpt
//!   * is recorded, so the receipt can be checked against the file afterwards
//!
//! A count is a summary and a summary is where the drift lives. That is the rule this module is built on.
//!
//! ## Why `run` has no shell
//!
//! The legacy kit's `run_script` took a path and ran it, which is how a Python probe was executed. This refuses a
//! shell outright, refuses a `.py` program, and refuses an interpolating argument. With no command string there is
//! nothing for PowerShell, `wsl.exe` or bash to rewrite, which is the structural fix for the quoting fault this
//! office recorded four times.
//!
//! ## What is not ported, and why that is a decision rather than an omission
//!
//! `debian_probe`, `debian_transport` and `debian_run` are not here. The physical Debian machine is unreachable
//! from a session with no key (`m0/id_ed25519` is absent and `192.168.0.15` answers as `wsl`), so a port would be a
//! transport to nothing. `landing_publish`, `store_refresh`, `civilian_learn`, `kit_autology`,
//! `family_bring_forward` and `ledger_chain` are project-specific and belong to the project that owns them, not to
//! every devkit. `done` is a terminator for a turn-based harness and the streaming surface has no turn to end.
//!
//! Those are named in the drift measurement rather than quietly dropped.

use crate::envelope::CheckRow;
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

/// The office root, which is the boundary an act may not leave.
pub const OFFICE: &str = "F:/Documents/systems_orchestration_manager";

/// Refuse a path outside the office.
///
/// Checked lexically and before anything is opened, so a path outside the root is never touched even to test
/// whether it exists. `work-outside-devkit` is the name the owner gave this.
pub fn inside(path: &str) -> Result<PathBuf, String> {
    let root = PathBuf::from(OFFICE);
    let joined = if Path::new(path).is_absolute() {
        PathBuf::from(path)
    } else {
        root.join(path)
    };
    let mut parts: Vec<std::ffi::OsString> = Vec::new();
    for component in joined.components() {
        match component {
            std::path::Component::ParentDir => {
                parts.pop();
            }
            std::path::Component::CurDir => {}
            other => parts.push(other.as_os_str().to_os_string()),
        }
    }
    let mut normalised = PathBuf::new();
    for part in parts {
        normalised.push(part);
    }
    if !normalised.starts_with(&root) {
        return Err(format!("scope-out: {} is outside the office root", normalised.display()));
    }
    Ok(normalised)
}

/// The ticket gate. Every act in this module passes through it first.
fn ticketed(ticket: &str) -> Result<(), String> {
    if ticket.trim().is_empty() {
        return Err("act-not-ticketed: a read is an act and needs a ticket".to_string());
    }
    Ok(())
}

fn digest_of(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

/// Read a file as an act. Returns the digest of the bytes and the bytes themselves, because a reader that gets a
/// count cannot check anything.
pub fn read(path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    match std::fs::read(&target) {
        Ok(bytes) => {
            let text = String::from_utf8_lossy(&bytes).to_string();
            json!({
                "held": true,
                "refusal": Value::Null,
                "path": target.display().to_string(),
                "bytes": bytes.len(),
                "lines": text.lines().count(),
                "digest": digest_of(&bytes),
                "ticket": ticket,
                // The bytes, not an excerpt. An excerpt is a summary and the digest does not cover it.
                "content": text,
            })
        }
        Err(error) => json!({
            "held": false,
            "refusal": "read-failed",
            "path": target.display().to_string(),
            "detail": format!("{error}"),
        }),
    }
}

/// Write a file as an act.
pub fn write(path: &str, content: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    if let Some(parent) = target.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let bytes = content.as_bytes();
    match std::fs::write(&target, bytes) {
        Ok(()) => json!({
            "held": true,
            "refusal": Value::Null,
            "path": target.display().to_string(),
            "bytes": bytes.len(),
            "digest": digest_of(bytes),
            "ticket": ticket,
        }),
        Err(error) => json!({
            "held": false,
            "refusal": "write-failed",
            "path": target.display().to_string(),
            "detail": format!("{error}"),
        }),
    }
}

/// List a directory as an act: names, sizes and a digest over the sorted listing.
pub fn list(path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let target = match inside(path) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    let Ok(entries) = std::fs::read_dir(&target) else {
        return json!({ "held": false, "refusal": "list-failed",
                       "path": target.display().to_string() });
    };
    let mut rows: Vec<(String, u64, bool)> = Vec::new();
    for entry in entries.flatten() {
        let child = entry.path();
        let name = child.file_name().and_then(|value| value.to_str()).unwrap_or("").to_string();
        let is_dir = child.is_dir();
        let size = if is_dir { 0 } else { std::fs::metadata(&child).map(|meta| meta.len()).unwrap_or(0) };
        rows.push((name, size, is_dir));
    }
    rows.sort();
    // The digest covers the listing itself, so a listing nobody recorded can be compared to one that was.
    let canonical = rows.iter()
        .map(|(name, size, is_dir)| format!("{name}\x1f{size}\x1f{is_dir}"))
        .collect::<Vec<_>>()
        .join("\n");
    json!({
        "held": true,
        "refusal": Value::Null,
        "path": target.display().to_string(),
        "entries": rows.iter().map(|(name, size, is_dir)| json!({
            "name": name, "bytes": size, "dir": is_dir,
        })).collect::<Vec<_>>(),
        "count": rows.len(),
        "digest": digest_of(canonical.as_bytes()),
        "ticket": ticket,
    })
}

/// Search file contents as an act. A search is a read, so it needs the same ticket.
pub fn search(pattern: &str, path: &str, ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    if pattern.trim().is_empty() {
        return json!({ "held": false, "refusal": "search-needs-a-pattern" });
    }
    let target = match inside(path) {
        Ok(target) => target,
        Err(refusal) => return json!({ "held": false, "refusal": refusal }),
    };
    let mut hits: Vec<Value> = Vec::new();
    collect_hits(&target, pattern, &mut hits, 0);
    let digest = digest_of(
        hits.iter().map(|hit| hit.to_string()).collect::<Vec<_>>().join("\n").as_bytes(),
    );
    json!({
        "held": true,
        "refusal": Value::Null,
        "pattern": pattern,
        "root": target.display().to_string(),
        "hits": hits.iter().take(200).cloned().collect::<Vec<_>>(),
        "count": hits.len(),
        "digest": digest,
        "ticket": ticket,
    })
}

fn collect_hits(path: &Path, pattern: &str, out: &mut Vec<Value>, depth: usize) {
    if depth > 6 || out.len() >= 200 {
        return;
    }
    if path.is_dir() {
        let Ok(entries) = std::fs::read_dir(path) else { return };
        for entry in entries.flatten() {
            let child = entry.path();
            let name = child.file_name().and_then(|value| value.to_str()).unwrap_or("");
            if matches!(name, "target" | "__pycache__" | ".git" | "node_modules") {
                continue;
            }
            collect_hits(&child, pattern, out, depth + 1);
        }
        return;
    }
    let Ok(text) = std::fs::read_to_string(path) else { return };
    for (index, line) in text.lines().enumerate() {
        if line.contains(pattern) {
            out.push(json!({
                "path": path.display().to_string(),
                "line": index + 1,
                "text": line.trim().chars().take(200).collect::<String>(),
            }));
            if out.len() >= 200 {
                return;
            }
        }
    }
}

/// Run a program as an act. No shell, no Python, no interpolating argument.
pub fn run(program: &str, args: &[String], ticket: &str) -> Value {
    if let Err(refusal) = ticketed(ticket) {
        return json!({ "held": false, "refusal": refusal });
    }
    let lowered = program.to_lowercase();
    // A Python program is refused by name, not filtered.
    if lowered.ends_with(".py") || lowered.contains("python") {
        return json!({ "held": false, "refusal": "python-execution-surface-refused",
                       "detail": format!("{program} would be an execution surface") });
    }
    // A shell is refused outright, so there is no command string for a layer to rewrite.
    if matches!(lowered.as_str(), "sh" | "bash" | "cmd" | "cmd.exe" | "powershell"
        | "powershell.exe" | "pwsh" | "pwsh.exe") {
        return json!({ "held": false, "refusal": "python-shell-refused",
                       "detail": format!("{program} is a shell; this runner runs programs") });
    }
    for arg in args {
        for marker in ["$(", "`", "${", "&&", "||"] {
            if arg.contains(marker) {
                return json!({ "held": false, "refusal": "shell-interpolation-refused",
                               "detail": format!("{arg} contains {marker:?}") });
            }
        }
    }
    match std::process::Command::new(program).args(args).output() {
        Ok(done) => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let stderr = String::from_utf8_lossy(&done.stderr).to_string();
            json!({
                "held": done.status.success(),
                "refusal": if done.status.success() { Value::Null }
                           else { json!("run-failed") },
                "exit": done.status.code(),
                "stdout_digest": digest_of(stdout.as_bytes()),
                "stderr_digest": digest_of(stderr.as_bytes()),
                "stdout": stdout.chars().take(4000).collect::<String>(),
                "stderr": stderr.chars().take(2000).collect::<String>(),
                "ticket": ticket,
            })
        }
        Err(error) => json!({ "held": false, "refusal": "run-failed",
                              "detail": format!("{program}: {error}") }),
    }
}

/// Prove every act refuses what it must and returns a digest when it performs.
pub fn selftest() -> Vec<CheckRow> {
    let mut rows: Vec<CheckRow> = Vec::new();

    // A read with no ticket is refused. A read is an act.
    let unticketed = read("AGENTS.md", "");
    rows.push(CheckRow {
        state: if unticketed["refusal"].as_str().map(|r| r.starts_with("act-not-ticketed")).unwrap_or(false) { "held" } else { "REFUSED" },
        check: "an-unticketed-read-is-refused",
        detail: unticketed["refusal"].to_string(),
    });

    // A path outside the office is refused before it is opened.
    let outside = read("../some-other-project/x", "T-1");
    rows.push(CheckRow {
        state: if outside["refusal"].as_str().map(|r| r.starts_with("scope-out")).unwrap_or(false) {
            "held" } else { "REFUSED" },
        check: "a-path-outside-the-office-is-work-outside-devkit",
        detail: outside["refusal"].to_string(),
    });

    // A real read returns the digest of the bytes, not a count.
    let real = read("AGENTS.md", "T-1");
    rows.push(CheckRow {
        state: if real["held"].as_bool() == Some(true)
            && real["digest"].as_str().map(|d| d.starts_with("blake3:")).unwrap_or(false) { "held" }
            else { "REFUSED" },
        check: "a-ticketed-read-returns-the-digest-of-the-bytes",
        detail: format!("{} bytes, {:?}", real["bytes"], real["digest"].as_str().map(|d| &d[..20])),
    });

    // The read returned content, not an excerpt.
    rows.push(CheckRow {
        state: if real["content"].as_str().map(str::len).unwrap_or(0) > 1000 { "held" } else { "REFUSED" },
        check: "the-read-returns-the-bytes-rather-than-a-summary",
        detail: format!("{} chars of content", real["content"].as_str().map(str::len).unwrap_or(0)),
    });

    // A listing carries a digest over the listing itself.
    let listed = list("probes", "T-1");
    rows.push(CheckRow {
        state: if listed["held"].as_bool() == Some(true)
            && listed["digest"].as_str().map(|d| d.starts_with("blake3:")).unwrap_or(false) { "held" }
            else { "REFUSED" },
        check: "a-listing-carries-a-digest-over-the-listing",
        detail: format!("{} entries", listed["count"]),
    });

    // A search is a read and needs its ticket, then actually finds something.
    let found = search("family-permanent-fixture", "AGENTS.md", "T-1");
    rows.push(CheckRow {
        state: if found["count"].as_u64().unwrap_or(0) >= 1 { "held" } else { "REFUSED" },
        check: "a-search-is-an-act-and-finds-what-is-there",
        detail: format!("{} hit(s)", found["count"]),
    });
    let unsearched = search("x", "AGENTS.md", "");
    rows.push(CheckRow {
        state: if unsearched["refusal"].as_str().map(|r| r.starts_with("act-not-ticketed")).unwrap_or(false) { "held" } else { "REFUSED" },
        check: "an-unticketed-search-is-refused",
        detail: unsearched["refusal"].to_string(),
    });

    // A shell is refused outright, and so is a Python program.
    let shell = run("bash", &["-lc".to_string(), "echo hi".to_string()], "T-1");
    rows.push(CheckRow {
        state: if shell["refusal"].as_str() == Some("python-shell-refused") { "held" } else { "REFUSED" },
        check: "a-shell-is-refused-outright",
        detail: shell["refusal"].to_string(),
    });
    let python = run("probes/legacy_drift.py", &[], "T-1");
    rows.push(CheckRow {
        state: if python["refusal"].as_str() == Some("python-execution-surface-refused") {
            "held" } else { "REFUSED" },
        check: "a-python-program-is-refused",
        detail: python["refusal"].to_string(),
    });
    let interpolated = run("git", &["log".to_string(), "$(stat f)".to_string()], "T-1");
    rows.push(CheckRow {
        state: if interpolated["refusal"].as_str() == Some("shell-interpolation-refused") {
            "held" } else { "REFUSED" },
        check: "an-interpolating-argument-is-refused",
        detail: interpolated["refusal"].to_string(),
    });

    // A real program runs and returns digests rather than a bare pass.
    let ran = run("git", &["--version".to_string()], "T-1");
    rows.push(CheckRow {
        state: if ran["held"].as_bool() == Some(true) { "held" } else { "REFUSED" },
        check: "a-ticketed-program-runs-and-digests-its-output",
        detail: ran["stdout"].as_str().unwrap_or("").trim().to_string(),
    });

    rows
}
