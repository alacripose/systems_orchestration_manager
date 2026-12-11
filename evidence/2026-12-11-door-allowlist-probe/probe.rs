//! Door program-policy probe: every registered project, the programs its own files call, and whether the door runs them.
//!
//! Rows come from the project files (`Command::new`), never from a list kept here, so a new toolchain shows up as a row
//! the family owns. The predicate is the door condition, and each row names the line that decides it.

use std::path::Path;

pub const DECIDING_LINE: &str = "orchestration-devkit/src/act.rs:1107";
const INSPECTORS: [&str; 6] = ["git", "git.exe", "sha256sum", "sha256sum.exe", "where", "where.exe"];

pub struct Row {
    pub project: String,
    pub program: String,
    pub path: String,
    pub digest: String,
    pub allowed: bool,
    pub refusal: String,
}

/// The door condition, copied from act.rs:1107 so a drift on either side is visible.
pub fn allowed(program: &str) -> bool {
    let base = Path::new(program)
        .file_name()
        .and_then(|name| name.to_str())
        .unwrap_or(program)
        .to_lowercase();
    let inspector = INSPECTORS.contains(&base.as_str());
    let compiler = matches!(base.as_str(), "cl" | "cl.exe");
    let artifact = base.ends_with(".exe") && program.replace(chr(92), "/").contains("/build/");
    inspector || compiler || artifact
}

fn chr(code: u8) -> char {
    code as char
}

/// The programs a project names in its own source. A run declares them; this reads them.
pub fn declared(root: &Path, extension: &str, out: &mut Vec<String>) {
    let Ok(entries) = std::fs::read_dir(root) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            declared(&path, extension, out);
        } else if path.extension().and_then(|value| value.to_str()) == Some(extension) {
            let text = std::fs::read_to_string(&path).unwrap_or_default();
            for line in text.lines() {
                if let Some(at) = line.find("Command::new(\"") {
                    let rest = &line[at + 14..];
                    if let Some(end) = rest.find(39 as char) {
                        out.push(rest[..end].to_string());
                    } else if let Some(end) = rest.find(34 as char) {
                        out.push(rest[..end].to_string());
                    }
                }
            }
        }
    }
}
