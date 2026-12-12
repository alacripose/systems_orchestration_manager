//! Check a life against its record, its branch and the office fixture.
use serde_json::{json, Value};
use std::path::Path;
use super::parts::*;
fn digest_of(p: &Path) -> String {
    match std::fs::read(p) { Ok(b) => format!("blake3:{}", blake3::hash(&b).to_hex()), Err(_) => "absent".into() }
}
pub fn check(name: &str) -> Value {
    if !valid_name(name) {
        return refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens");
    }
    let text = match std::fs::read_to_string(record(name)) {
        Ok(t) => t,
        Err(e) => return refused("life-absent", &format!("{}: {e}", record(name).display())),
    };
    let row: Value = match serde_json::from_str(&text) {
        Ok(r) => r,
        Err(_) => return refused("life-absent", "the life record is not a JSON row"),
    };
    if !tree(name).is_dir() {
        return refused("life-absent", "the life worktree is gone");
    }
    let current = git(&tree(name), &["branch", "--show-current"]).1.trim().to_string();
    let expected = branch(name);
    if current != expected {
        return refused("life-branch-mismatch", &format!("the worktree is on {current}, not on {expected}"));
    }
    let head = git(&tree(name), &["rev-parse", "HEAD"]).1.trim().to_string();
    let staged = git(&tree(name), &["diff", "--cached", "--name-only"]).1;
    json!({ "held": true, "refusal": Value::Null, "civilian": row["civilian"],
        "branch": expected, "worktree": tree(name).to_string_lossy().to_string(),
        "build": build(name).to_string_lossy().to_string(), "ticket": row["ticket"],
        "head": head, "staged": staged.lines().filter(|l| !l.trim().is_empty()).count(),
        "state": row["state"], "open_ms": row["open_ms"], "clone_ms": row["clone_ms"],
        "sparse_ms": row["sparse_ms"], "checkout_ms": row["checkout_ms"],
        "sparse_files": row["sparse_files"], "index_total": row["index_total"],
        "fixture_matches": digest_of(&tree(name).join("AGENTS.md")) == digest_of(&Path::new(ROOT).join("AGENTS.md")) })
}
