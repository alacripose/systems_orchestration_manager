//! The family fixture check, in Rust, so this office can check itself.
//!
//! The audit that carried this rule is `civilian-restore/probes/family_project_audit.py`, and this office
//! refuses a Python execution surface (`python-execution-surface-refused`). This probe measures the same
//! thing the audit's first check measures: each register's fixture block against the office register's
//! block. It reads, it never writes a register, and it exits non-zero when any register differs.
//!
//! Usage:
//!   fixture-check                 every desktop project, human lines, exit 1 on any mismatch
//!   fixture-check --json <path>   the same, with a receipt written to <path>
//!   fixture-check --root <dir>    another office root, for a checkout under test
use std::path::{Path, PathBuf};

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const SCOPE: &str = "orchestration-devkit/scope/projects.json";
const BEGIN: &str = "**family-permanent-fixture:begin**";
const END: &str = "**family-permanent-fixture:end**";

fn digest(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

/// The fixture block a register carries, as bytes, markers included.
fn block_of(text: &str) -> Option<String> {
    let mut out: Vec<&str> = Vec::new();
    let mut inside = false;
    for line in text.lines() {
        let trimmed = line.trim_end_matches('\r');
        if !inside {
            if trimmed.trim() == BEGIN {
                inside = true;
                out.push(trimmed);
            }
            continue;
        }
        out.push(trimmed);
        if trimmed.trim() == END {
            return Some(out.join("\n"));
        }
    }
    None
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut root = PathBuf::from(OFFICE);
    let mut json_path: Option<String> = None;
    let mut index = 0;
    while index < args.len() {
        match args[index].as_str() {
            "--root" => {
                root = PathBuf::from(args.get(index + 1).cloned().unwrap_or_default());
                index += 2;
            }
            "--json" => {
                json_path = args.get(index + 1).cloned();
                index += 2;
            }
            other => {
                eprintln!("REFUSED fixture-check-argument: {other} is not --root or --json");
                std::process::exit(2);
            }
        }
    }
    let register = root.join("AGENTS.md");
    let Ok(text) = std::fs::read_to_string(&register) else {
        eprintln!("REFUSED office-register-unreadable: {}", register.display());
        std::process::exit(2);
    };
    let Some(wanted) = block_of(&text) else {
        eprintln!("REFUSED office-register-has-no-block: {}", register.display());
        std::process::exit(2);
    };
    let wanted_digest = digest(wanted.as_bytes());
    let scope_text = match std::fs::read_to_string(root.join(SCOPE)) {
        Ok(text) => text,
        Err(error) => {
            eprintln!("REFUSED scope-unreadable: {}: {error}", root.join(SCOPE).display());
            std::process::exit(2);
        }
    };
    let scope: serde_json::Value = match serde_json::from_str(&scope_text) {
        Ok(value) => value,
        Err(error) => {
            eprintln!("REFUSED scope-malformed: {error}");
            std::process::exit(2);
        }
    };
    let mut rows: Vec<serde_json::Value> = Vec::new();
    let mut current = 0usize;
    let mut stale = 0usize;
    let mut missing = 0usize;
    if let Some(projects) = scope.get("projects").and_then(|value| value.as_object()) {
        for (name, entry) in projects {
            let project_root = entry.get("root").and_then(|value| value.as_str()).unwrap_or("");
            let file = Path::new(project_root).join("AGENTS.md");
            let (state, detail) = match std::fs::read_to_string(&file) {
                Err(_) => {
                    missing += 1;
                    ("missing", "no AGENTS.md at this root".to_string())
                }
                Ok(body) => match block_of(&body) {
                    None => {
                        stale += 1;
                        ("stale", "the register carries no fixture block".to_string())
                    }
                    Some(block) => {
                        let found = digest(block.as_bytes());
                        if found == wanted_digest {
                            current += 1;
                            ("current", found)
                        } else {
                            stale += 1;
                            ("stale", format!("block {found}"))
                        }
                    }
                },
            };
            rows.push(serde_json::json!({
                "project": name, "root": project_root, "register": file.display().to_string(),
                "state": state, "detail": detail,
            }));
        }
    }
    let debian: Vec<serde_json::Value> = scope
        .get("debian_projects")
        .and_then(|value| value.as_object())
        .map(|rows| {
            rows.iter()
                .map(|(name, entry)| {
                    serde_json::json!({
                        "project": name,
                        "path": entry.get("root").and_then(|value| value.as_str()).unwrap_or(""),
                        "state": "not-reached-from-this-host",
                        "detail": "the register lives on the Debian machine; this probe reads this disk only",
                    })
                })
                .collect()
        })
        .unwrap_or_default();
    println!("office block {wanted_digest}");
    println!("projects {} current {} stale {stale} missing {missing}", rows.len(), current);
    for row in rows.iter().filter(|row| row["state"] != "current") {
        println!(
            "{:<8} {}  {}",
            row["state"].as_str().unwrap_or(""),
            row["root"].as_str().unwrap_or(""),
            row["detail"].as_str().unwrap_or("")
        );
    }
    for row in &debian {
        println!("debian   {}  {}", row["path"].as_str().unwrap_or(""), row["detail"].as_str().unwrap_or(""));
    }
    if let Some(path) = json_path {
        let receipt = serde_json::json!({
            "schema": "systems_orchestration_manager.fixture-check/1",
            "office": root.display().to_string(),
            "office_block": wanted_digest,
            "counts": { "projects": rows.len(), "current": current, "stale": stale, "missing": missing,
                        "debian_not_reached": debian.len() },
            "rows": rows,
            "debian": debian,
        });
        let written = Path::new(&path);
        if let Some(parent) = written.parent() {
            let _ = std::fs::create_dir_all(parent);
        }
        match wrote(written, &serde_json::to_string_pretty(&receipt).unwrap_or_default()) {
            Ok(bytes) => println!("receipt {path} {bytes} bytes"),
            Err(error) => {
                eprintln!("REFUSED receipt-unwritable: {path}: {error}");
                std::process::exit(2);
            }
        }
    }
    if stale > 0 || missing > 0 {
        std::process::exit(1);
    }
}

fn wrote(path: &Path, text: &str) -> std::io::Result<usize> {
    std::fs::write(path, text.as_bytes())?;
    Ok(text.len())
}
