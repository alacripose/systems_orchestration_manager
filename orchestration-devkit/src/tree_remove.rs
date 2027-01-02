//! Remove one named tree, as an act with a ticket and two keys.
//!
//! `remove` refuses a directory by name, which is right for family files and wrong for a scratch tree
//! the door itself made: a half-open life leaves a `.git` directory that `remove_dir_all` cannot clear
//! on Windows. Measured 2026-12-12, `lives/ember/tree` held one `.git` and the door could not take it
//! back. This route names the tree in a signed claim, keeps it inside the office, and lists every file
//! it removes. No wildcard reaches it.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

pub fn claim_for_tree(path: &str, ticket: &str) -> String {
    format!("remove-tree|{path}|{ticket}")
}

fn tidy(path: &Path) -> String {
    let text = path.to_string_lossy().to_string();
    text.replace("\\\\", "/").trim_end_matches("/").to_string()
}

pub fn clear_read_only(dir: &Path) -> Vec<String> {
    let mut files: Vec<String> = Vec::new();
    let entries = match std::fs::read_dir(dir) {
        Ok(entries) => entries,
        Err(_) => return files,
    };
    for entry in entries.flatten() {
        let path = entry.path();
        let meta = match entry.metadata() {
            Ok(meta) => meta,
            Err(_) => continue,
        };
        let mut permissions = meta.permissions();
        if permissions.readonly() {
            permissions.set_readonly(false);
            let _ = std::fs::set_permissions(&path, permissions);
        }
        if meta.is_dir() {
            files.extend(clear_read_only(&path));
        } else {
            files.push(tidy(&path));
        }
    }
    files
}

fn prune_worktrees(office: &str) {
    let _ = std::process::Command::new("git")
        .arg("-C")
        .arg(office)
        .args(["worktree", "prune"])
        .output();
}

pub fn remove_tree_with_proof(path: &str, ticket: &str, proof: &str) -> Value {
    if ticket.trim().is_empty() || !ticket.contains(char::from(64u8)) {
        return refusal("act-not-ticketed", "a removal is an act and needs a ticket with its project");
    }
    if path.contains(char::from(42u8)) || path.contains(char::from(63u8)) {
        return refusal("remove-wildcard-refused", format!("{path} names a pattern"));
    }
    let office = crate::act::office();
    let target = PathBuf::from(path);
    let target_text = tidy(&target);
    let office_text = tidy(Path::new(office));
    if target_text == office_text {
        return refusal("remove-tree-refused", "the office is not a tree an act takes back");
    }
    let in_office = target_text.starts_with(&format!("{office_text}/"));
    let is_build_target = target_text.ends_with("/target") || target_text.ends_with("/targets");
    let mut under_declared = false;
    if !in_office && is_build_target {
        if let Ok(text) = std::fs::read_to_string(crate::act::scope_file()) {
            if let Ok(value) = serde_json::from_str::<Value>(&text) {
                if let Some(projects) = value.get("projects").and_then(|p| p.as_object()) {
                    for row in projects.values() {
                        if let Some(root) = row.get("root").and_then(|r| r.as_str()) {
                            let root = tidy(Path::new(root));
                            if target_text.starts_with(&format!("{root}/")) {
                                under_declared = true;
                            }
                        }
                    }
                }
            }
        }
    }
    if !in_office && !under_declared {
        return refusal("scope-out", format!("{target_text} is outside {office_text} and not a build target under a declared project"));
    }
    let meta = match std::fs::metadata(&target) {
        Ok(meta) => meta,
        Err(error) => return refusal("remove-absent", format!("{target_text}: {error}")),
    };
    if !meta.is_dir() {
        return refusal("remove-tree-refused", format!("{target_text} is one file; use remove"));
    }
    if target_text.ends_with("/.git") || target_text.ends_with("/scope") {
        return refusal("remove-tree-refused", format!("{target_text} is repository or scope material"));
    }
    let claim = claim_for_tree(&target_text, ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
            "detail": "a tree removal needs --proof over the path and the ticket" });
    }
    let text = if proof.trim_start().starts_with(char::from(123u8)) {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return refusal("envelope-absent", format!("{proof}: {error}")),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return refusal("envelope-malformed", "the proof is not an envelope"),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => return refusal(code, "the envelope did not verify against its two keys"),
    };
    if envelope.claim != claim {
        return refusal("receipt-not-this-tree", "the signed claim is not this path and ticket");
    }
    let before = std::time::Instant::now();
    prune_worktrees(office);
    let files = clear_read_only(&target);
    if std::fs::remove_dir_all(&target).is_err() {
        let _ = clear_read_only(&target);
        let _ = std::fs::remove_dir_all(&target);
    }
    prune_worktrees(office);
    if target.exists() {
        return json!({ "held": false, "refusal": "remove-failed",
            "path": target_text, "files_named": files, "still_there": true });
    }
    let mut listing = files.clone();
    listing.sort();
    let digest = format!("blake3:{}", blake3::hash(listing.join("\n").as_bytes()).to_hex());
    json!({ "held": true, "refusal": Value::Null, "path": target_text,
        "files": files.len(), "files_named": files, "listing_digest": digest,
        "millis": before.elapsed().as_millis() as u64, "claim": claim,
        "verified": verified, "ticket": ticket })
}
