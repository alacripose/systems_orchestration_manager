//! Narrow office-root checkout route: move the office root checkout to main and no other branch.
//! Needs a ticket with its project and a dual-signed envelope over `office-checkout|main|<ticket>`.
//! Refuses any other target, detached HEAD, in-progress git operation, dirty or untracked tree, or
//! main held by another worktree. Nothing switches until the proof verifies.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

pub fn claim_for_checkout(branch: &str, ticket: &str) -> String {
    format!("office-checkout|{branch}|{ticket}")
}

fn git(office: &str, args: &[&str]) -> Result<String, String> {
    let done = std::process::Command::new("git").arg("-C").arg(office).args(args).output();
    match done {
        Ok(done) if done.status.success() => Ok(String::from_utf8_lossy(&done.stdout).trim().to_string()),
        Ok(done) => Err(format!("git {} failed: {}", args.join(" "), String::from_utf8_lossy(&done.stderr).trim())),
        Err(error) => Err(format!("git {} could not start: {error}", args.join(" "))),
    }
}

fn git_dir(office: &str) -> Option<PathBuf> {
    let path = PathBuf::from(git(office, &["rev-parse", "--git-dir"]).ok()?);
    Some(if path.is_absolute() { path } else { Path::new(office).join(path) })
}

fn worktree_holding_main(office: &str) -> Option<String> {
    let mut dir = PathBuf::from(git(office, &["rev-parse", "--git-common-dir"]).ok()?);
    if !dir.is_absolute() { dir = Path::new(office).join(dir); }
    for entry in std::fs::read_dir(dir.join("worktrees")).ok()?.flatten() {
        let wt = entry.path();
        if std::fs::read_to_string(wt.join("HEAD")).unwrap_or_default().trim() == "ref: refs/heads/main" {
            let gitdir = std::fs::read_to_string(wt.join("gitdir")).unwrap_or_default();
            let clean = gitdir.trim().replace(char::from(92u8), "/");
            let clean = clean.trim_end_matches("/.git").to_string();
            if !clean.is_empty() { return Some(clean); }
        }
    }
    None
}
pub fn checkout_with_proof(branch: &str, ticket: &str, proof: &str) -> Value {
    if ticket.trim().is_empty() || !ticket.contains(char::from(64u8)) {
        return refusal("act-not-ticketed", "a checkout is an act and needs a ticket with its project");
    }
    let branch = branch.trim();
    if branch != "main" {
        return refusal("office-checkout-target-refused", format!("{branch:?} is not main; the office root route moves only to main"));
    }
    let office = crate::act::office();
    let office_text = office.replace(char::from(92u8), "/").trim_end_matches(char::from(47u8)).to_string();
    if !Path::new(office).join(".git").exists() {
        return refusal("office-checkout-not-repo", format!("{office_text} holds no .git"));
    }
    let claim = claim_for_checkout("main", ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
            "detail": "a root checkout needs --proof over main and the ticket" });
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
        return refusal("receipt-not-this-checkout", "the signed claim is not main and this ticket");
    }
    let main_head = match git(office, &["rev-parse", "--verify", "refs/heads/main"]) {
        Ok(head) => head,
        Err(error) => return refusal("office-checkout-main-absent", format!("refs/heads/main is not readable: {error}")),
    };
    let branch_before = match git(office, &["rev-parse", "--abbrev-ref", "HEAD"]) {
        Ok(value) => value,
        Err(error) => return refusal("office-checkout-branch-unreadable", error),
    };
    if branch_before == "HEAD" {
        return refusal("office-checkout-detached", format!("{office_text} is on a detached HEAD; name the branch first"));
    }
    let head_before = git(office, &["rev-parse", "HEAD"]).unwrap_or_default();
    let origin_main = git(office, &["rev-parse", "--verify", "refs/remotes/origin/main"]).unwrap_or_default();
    if branch_before == "main" {
        return json!({ "held": true, "refusal": Value::Null, "changed": false, "already_main": true,
            "path": office_text, "branch_before": branch_before, "branch_after": "main",
            "head_before": head_before, "head_after": head_before, "main_head": main_head,
            "origin_main": origin_main, "claim": claim, "verified": verified, "ticket": ticket });
    }
    let gitdir = match git_dir(office) {
        Some(path) => path,
        None => return refusal("office-checkout-gitdir-absent", format!("no git directory for {office_text}")),
    };
    let mut markers: Vec<&str> = Vec::new();
    for name in ["MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG", "rebase-merge", "rebase-apply", "index.lock"] {
        if gitdir.join(name).exists() { markers.push(name); }
    }
    if !markers.is_empty() {
        return json!({ "held": false, "refusal": "office-checkout-in-progress",
            "detail": format!("{} holds {}; finish or clear it before any checkout", office_text, markers.join(", ")),
            "markers": markers, "branch": branch_before, "claim": claim, "verified": verified });
    }
    let status = match git(office, &["status", "--porcelain=v1"]) {
        Ok(text) => text,
        Err(error) => return refusal("office-checkout-status-failed", error),
    };
    let mut dirty: Vec<String> = status.lines().filter(|line| !line.trim().is_empty()).map(str::to_string).collect();
    if !dirty.is_empty() {
        dirty.sort();
        let digest = format!("blake3:{}", blake3::hash(dirty.join("\n").as_bytes()).to_hex());
        let sample: Vec<String> = dirty.iter().take(12).cloned().collect();
        return json!({ "held": false, "refusal": "office-checkout-dirty",
            "detail": format!("{} paths are modified, deleted or untracked in {}; nothing was switched and the root stays on {}", dirty.len(), office_text, branch_before),
            "path": office_text, "branch": branch_before, "dirty_paths": dirty.len(), "sample": sample,
            "status_digest": digest, "claim": claim, "verified": verified, "ticket": ticket });
    }
    if let Some(other) = worktree_holding_main(office) {
        let other_text = other.replace(char::from(92u8), "/");
        if !other_text.eq_ignore_ascii_case(&office_text) {
            return json!({ "held": false, "refusal": "office-checkout-main-checked-out",
                "detail": format!("refs/heads/main is checked out at {other_text}"), "path": office_text,
                "checked_out_at": other_text, "branch": branch_before, "claim": claim, "verified": verified });
        }
    }
    let done = match std::process::Command::new("git").arg("-C").arg(office).arg("switch").arg("main").output() {
        Ok(done) => done,
        Err(error) => return refusal("office-checkout-failed", format!("git switch main could not start: {error}")),
    };
    if !done.status.success() {
        let stderr = String::from_utf8_lossy(&done.stderr).trim().to_string();
        return json!({ "held": false, "refusal": "office-checkout-failed", "detail": stderr,
            "path": office_text, "branch": branch_before, "main_head": main_head, "claim": claim, "verified": verified });
    }
    let branch_after = git(office, &["rev-parse", "--abbrev-ref", "HEAD"]).unwrap_or_default();
    let head_after = git(office, &["rev-parse", "HEAD"]).unwrap_or_default();
    if branch_after != "main" || head_after != main_head {
        return json!({ "held": false, "refusal": "office-checkout-verify-failed",
            "detail": format!("after switch HEAD is {branch_after} at {head_after}; wanted main at {main_head}"),
            "path": office_text, "branch_before": branch_before, "branch_after": branch_after,
            "head_before": head_before, "head_after": head_after, "claim": claim, "verified": verified });
    }
    json!({ "held": true, "refusal": Value::Null, "changed": true, "already_main": false,
        "path": office_text, "branch_before": branch_before, "branch_after": branch_after,
        "head_before": head_before, "head_after": head_after, "main_head": main_head,
        "origin_main": origin_main, "matched_origin_main": !origin_main.is_empty() && main_head == origin_main,
        "clean": true, "claim": claim, "verified": verified, "ticket": ticket })
}

pub fn guards() -> Vec<(bool, &'static str, String)> {
    let ticket = "T-GUARD-0001 agents=blake3:0000@systems_orchestration_manager";
    let unticketed = checkout_with_proof("main", "", "");
    let wrong = checkout_with_proof("feature/x", ticket, "");
    let absent = checkout_with_proof("main", ticket, "");
    let claim = absent["claim"].as_str().unwrap_or("").to_string();
    let wanted = claim_for_checkout("main", ticket);
    vec![
        (unticketed["refusal"].as_str() == Some("act-not-ticketed"), "office-checkout-needs-a-ticket",
            format!("unticketed refused as {:?}", unticketed["refusal"])),
        (wrong["refusal"].as_str() == Some("office-checkout-target-refused"), "office-checkout-target-is-only-main",
            format!("feature/x refused as {:?}", wrong["refusal"])),
        (absent["refusal"].as_str() == Some("receipt-absent") && claim == wanted, "office-checkout-needs-a-signed-proof",
            format!("absent proof refused as {:?} with claim {claim}", absent["refusal"])),
    ]
}