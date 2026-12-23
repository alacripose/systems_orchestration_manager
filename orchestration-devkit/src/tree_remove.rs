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
    if !target_text.starts_with(&format!("{office_text}/")) {
        return refusal("scope-out", format!("{target_text} is outside {office_text}"));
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
pub fn claim_for_declared_tree(path: &str, ticket: &str) -> String {
    format!("remove-declared-tree|{path}|{ticket}")
}

/// Refuse a path that is not a declared tree outside the office.
///
/// The office root and every path inside it are refused here. A path that is, or lies inside, a
/// \`.git\` directory is refused by component before any scan. A wildcard is refused by name.
fn declared_tree_path_refusal(path: &str, office: &str) -> Option<(&'static str, String)> {
    if path.contains('*') || path.contains('?') {
        return Some(("remove-declared-tree-wildcard-refused", format!("{path} names a pattern")));
    }
    let clean = tidy(Path::new(path));
    let lower = clean.replace('\\', "/").to_lowercase();
    let office_lower = tidy(Path::new(office)).to_lowercase();
    if lower == office_lower {
        return Some(("remove-declared-tree-refused", format!("{clean} is the office root, not a declared tree outside it")));
    }
    if lower.starts_with(&(office_lower.clone() + "/")) {
        return Some(("remove-declared-tree-office-refused", format!("{clean} is inside the office root; use remove-tree for office trees")));
    }
    if Path::new(&clean).components().any(|part| part.as_os_str().to_string_lossy().eq_ignore_ascii_case(".git")) {
        return Some(("remove-declared-tree-git-refused", format!("{clean} is or lies inside a .git directory")));
    }
    None
}

/// True when the tree below \`dir\` holds any entry named \`.git\`.
fn contains_git_directory(dir: &Path, depth: usize) -> bool {
    if depth > 64 {
        return false;
    }
    let entries = match std::fs::read_dir(dir) {
        Ok(entries) => entries,
        Err(_) => return false,
    };
    for entry in entries.flatten() {
        if entry.file_name().to_string_lossy().eq_ignore_ascii_case(".git") {
            return true;
        }
        let kind = match entry.file_type() {
            Ok(kind) => kind,
            Err(_) => continue,
        };
        if kind.is_dir() && !kind.is_symlink() && contains_git_directory(&entry.path(), depth + 1) {
            return true;
        }
    }
    false
}

pub fn remove_declared_tree_with_proof(path: &str, ticket: &str, proof: &str) -> Value {
    if ticket.trim().is_empty() {
        return refusal("act-not-ticketed", "a removal is an act and needs a ticket with its project");
    }
    let office = crate::act::office();
    if let Some((code, detail)) = declared_tree_path_refusal(path, office) {
        return refusal(code, detail);
    }
    let target_text = tidy(&PathBuf::from(path));
    let project = ticket
        .rsplit_once('@')
        .map(|(_, name)| name.trim().to_string())
        .unwrap_or_default();
    let resolved = match crate::act::inside(path, ticket) {
        Ok(target) => target,
        Err(refused) => {
            let code = if refused.starts_with("ticket-does-not-name-the-project") {
                "ticket-does-not-name-the-project"
            } else if refused.starts_with("project-not-declared") {
                "project-not-declared"
            } else if refused.starts_with("project-root-unreadable") {
                "project-root-unreadable"
            } else if refused.starts_with("scope-file-invalid") {
                "scope-file-invalid"
            } else if refused.starts_with(crate::tempguard::REFUSAL) {
                crate::tempguard::REFUSAL
            } else {
                "scope-out"
            };
            return refusal(code, refused);
        }
    };
    if let Some((code, detail)) = declared_tree_path_refusal(&tidy(&resolved), office) {
        return refusal(code, detail);
    }
    let meta = match std::fs::metadata(&resolved) {
        Ok(meta) => meta,
        Err(error) => return refusal("remove-absent", format!("{target_text}: {error}")),
    };
    if !meta.is_dir() {
        return refusal("remove-declared-tree-refused", format!("{target_text} is one file; use remove"));
    }
    if contains_git_directory(&resolved, 0) {
        return refusal("remove-declared-tree-git-refused", format!("{target_text} holds a .git directory"));
    }
    let claim = claim_for_declared_tree(&target_text, ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
            "detail": "a declared tree removal needs --proof over the path and the ticket" });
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
        return refusal("receipt-not-this-tree", "the signed claim is not this declared path and ticket");
    }
    let before = std::time::Instant::now();
    let files = clear_read_only(&resolved);
    if std::fs::remove_dir_all(&resolved).is_err() {
        let _ = clear_read_only(&resolved);
        let _ = std::fs::remove_dir_all(&resolved);
    }
    if resolved.exists() {
        return json!({ "held": false, "refusal": "remove-failed",
            "path": target_text, "project": project, "files_named": files, "still_there": true });
    }
    let mut listing = files.clone();
    listing.sort();
    let digest = format!("blake3:{}", blake3::hash(listing.join("\n").as_bytes()).to_hex());
    json!({ "held": true, "refusal": Value::Null, "path": target_text, "project": project,
        "files": files.len(), "files_named": files, "listing_digest": digest,
        "millis": before.elapsed().as_millis() as u64, "claim": claim,
        "verified": verified, "ticket": ticket, "route": "remove-declared-tree" })
}

/// Prove the declared tree refusals and claim shape without deleting a family path.
pub fn declared_selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let claim = claim_for_declared_tree("F:/agent_god_build/t37-probe", "T-PROBE-0001@agent_god_build");
    rows.push((
        claim == "remove-declared-tree|F:/agent_god_build/t37-probe|T-PROBE-0001@agent_god_build",
        "a-declared-tree-claim-names-path-and-ticket",
        format!("claim {claim}"),
    ));
    let office = crate::act::office();
    let office_refused = declared_tree_path_refusal(office, office).map(|(code, _)| code);
    let inside_path = format!("{}/lives", tidy(Path::new(office)));
    let inside_refused = declared_tree_path_refusal(&inside_path, office).map(|(code, _)| code);
    let git_refused = declared_tree_path_refusal("F:/agent_god_build/t37-probe/.git", office).map(|(code, _)| code);
    let wild_refused = declared_tree_path_refusal("F:/agent_god_build/t37-*", office).map(|(code, _)| code);
    let declared_ok = declared_tree_path_refusal("F:/agent_god_build/t37-probe", office).is_none();
    rows.push((
        office_refused == Some("remove-declared-tree-refused")
            && inside_refused == Some("remove-declared-tree-office-refused")
            && git_refused == Some("remove-declared-tree-git-refused")
            && wild_refused == Some("remove-declared-tree-wildcard-refused")
            && declared_ok,
        "a-declared-tree-route-refuses-the-office-root",
        format!("office {office_refused:?}, inside {inside_refused:?}, git {git_refused:?}, wildcard {wild_refused:?}, declared ok {declared_ok}"),
    ));
    let src = Path::new(office).join("orchestration-devkit").join("src");
    let clean = !contains_git_directory(&src, 0);
    let missing = !contains_git_directory(Path::new("F:/agent_god_build/t37-no-such-dir-for-probe"), 0);
    rows.push((
        clean && missing,
        "a-declared-tree-scan-finds-no-git-in-an-ordinary-tree",
        format!("source tree clean {clean}, missing tree clean {missing}"),
    ));
    rows
}
