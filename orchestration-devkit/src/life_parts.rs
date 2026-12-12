//! The parts a life act shares: the root, names, paths, the git call, the signed claim and the envelope.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use std::process::Command;

pub const ROOT: &str = "F:/Documents/systems_orchestration_manager";

pub fn lives_root() -> PathBuf { Path::new(ROOT).join("lives") }
pub fn tree(name: &str) -> PathBuf { lives_root().join(name).join("tree") }
pub fn build(name: &str) -> PathBuf { lives_root().join(name).join("build") }
pub fn record(name: &str) -> PathBuf { lives_root().join(name).join("life.json") }
pub fn branch(name: &str) -> String { format!("life/{name}") }

pub fn refused(code: &str, detail: &str) -> Value {
    json!({ "held": false, "code": code, "refusal": code, "detail": detail })
}

pub fn text_of(path: &Path) -> String { path.to_string_lossy().replace("\\", "/") }

pub fn valid_name(name: &str) -> bool {
    const PLAIN: &str = "abcdefghijklmnopqrstuvwxyz0123456789-";
    !name.is_empty()
        && name.len() <= 32
        && name.chars().all(|c| PLAIN.contains(c))
        && !name.starts_with("-")
        && !name.ends_with("-")
}

pub fn git(dir: &Path, args: &[&str]) -> (Option<i32>, String, String) {
    match Command::new("git").arg("-C").arg(dir).args(args).output() {
        Ok(out) => (
            out.status.code(),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        ),
        Err(error) => (None, String::new(), format!("git: {error}")),
    }
}

pub fn claim_for_life(name: &str, ticket: &str) -> String { format!("life|{name}|{ticket}") }

pub fn claim_for_life_commit(name: &str, digest: &str, ticket: &str) -> String {
    format!("commit|{}|{digest}|{ticket}", text_of(&tree(name)))
}

/// git keeps its object files read only, and Windows then refuses remove_dir_all. Strip the flag first.
pub fn force_remove(dir: &Path) {
    let mut stack: Vec<PathBuf> = vec![dir.to_path_buf()];
    while let Some(path) = stack.pop() {
        if let Ok(entries) = std::fs::read_dir(&path) {
            for entry in entries.flatten() {
                let child = entry.path();
                let meta = match entry.metadata() { Ok(meta) => meta, Err(_) => continue };
                let mut perm = meta.permissions();
                if perm.readonly() {
                    #[allow(clippy::permissions_set_readonly_false)]
                    perm.set_readonly(false);
                    let _ = std::fs::set_permissions(&child, perm);
                }
                if meta.is_dir() { stack.push(child); }
            }
        }
    }
    let _ = std::fs::remove_dir_all(dir);
}

pub fn envelope_over(claim: &str, proof: &str) -> Result<String, Value> {
    if proof.trim().is_empty() {
        return Err(json!({ "held": false, "code": "life-receipt-absent",
            "refusal": "life-receipt-absent", "claim": claim,
            "detail": "a life needs --key-a and --key-b: two distinct keys over this claim" }));
    }
    let text = if proof.trim_start().starts_with("{") { proof.to_string() } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return Err(refused("envelope-absent", &format!("{proof}: {error}"))),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return Err(refused("envelope-malformed", "the proof is not an envelope")),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => return Err(refused(code, "the envelope did not verify against its two keys")),
    };
    if envelope.claim != claim {
        return Err(refused("life-receipt-not-this-life", "the signed claim is not this life and this ticket"));
    }
    Ok(verified)
}

/// Clear a half-open life: a tree or a branch that no record owns. Every removal is named.
pub fn clear_half_open(name: &str) -> Vec<String> {
    let mut removed: Vec<String> = Vec::new();
    let dir = tree(name);
    if dir.exists() {
        let text = dir.to_string_lossy().to_string();
        let _ = git(Path::new(ROOT), &["worktree", "remove", "--force", text.as_str()]);
        if dir.exists() { force_remove(&dir); }
        removed.push(format!("tree {text}"));
    }
    let branch_name = branch(name);
    let (exit, _, _) = git(Path::new(ROOT), &["rev-parse", "--verify", branch_name.as_str()]);
    if exit == Some(0) {
        let _ = git(Path::new(ROOT), &["branch", "-D", branch_name.as_str()]);
        removed.push(format!("branch {branch_name}"));
    }
    let _ = git(Path::new(ROOT), &["worktree", "prune"]);
    removed
}
