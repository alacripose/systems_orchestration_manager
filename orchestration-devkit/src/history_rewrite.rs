//! The reviewed history-rewrite route: remove one literal from one named branch.
//!
//! The route writes a backup ref and an audit row before it touches the branch. It calls the
//! checked-in `tools/history-rewrite.sh` script, which uses `git filter-branch --tree-filter` and
//! `sed`. It rewrites one branch only, refuses main and master, and never stores the literal in
//! the claim or the audit row. The claim and the audit row carry the literal's BLAKE3 digest.

use serde_json::{json, Value};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};

pub struct Request {
    pub repo: String,
    pub branch: String,
    pub ticket: String,
    pub paths: Vec<String>,
    pub literal: String,
    pub proof: String,
    pub reason: String,
    pub replacement: String,
}

fn refused(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

fn git(repo: &Path, args: &[&str]) -> (bool, String, String) {
    let output = Command::new("git")
        .arg("-C")
        .arg(repo)
        .args(args)
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output();
    match output {
        Ok(done) => (
            done.status.success(),
            String::from_utf8_lossy(&done.stdout).to_string(),
            String::from_utf8_lossy(&done.stderr).to_string(),
        ),
        Err(error) => (false, String::new(), format!("git: {error}")),
    }
}

fn append_row(path: &Path, row: &Value) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent)
            .map_err(|error| format!("{}: {error}", parent.display()))?;
    }
    let mut file = std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(path)
        .map_err(|error| format!("{}: {error}", path.display()))?;
    writeln!(file, "{}", row).map_err(|error| format!("{}: {error}", path.display()))
}

fn clean_path(path: &Path) -> String {
    path.to_string_lossy().replace('\\', "/")
}

fn valid_branch(branch: &str) -> bool {
    if branch.is_empty() || branch.starts_with('-') || branch.contains("..") || branch.ends_with('/') {
        return false;
    }
    !branch.chars().any(|c| c.is_whitespace() || matches!(c, '~' | '^' | ':' | '?' | '*' | '[' | '\\'))
}

pub fn run(req: Request) -> Value {
    if req.ticket.trim().is_empty() {
        return json!({
            "held": false,
            "refusal": "act-not-ticketed",
            "detail": "a history rewrite is an act and needs a ticket",
        });
    }
    if req.branch.trim().is_empty() {
        return refused("history-rewrite-branch-absent", "a rewrite names one branch");
    }
    let branch = req.branch.trim().to_string();
    if branch == "main" || branch == "master" {
        return refused("history-rewrite-main-refused", format!("{branch} is never rewritten by an agent"));
    }
    if !valid_branch(&branch) {
        return refused("history-rewrite-branch-invalid", format!("{branch} is not a safe branch name"));
    }
    if req.paths.is_empty() {
        return refused("history-rewrite-path-absent", "a rewrite names at least one file path to edit");
    }
    let mut paths: Vec<String> = Vec::new();
    for raw in &req.paths {
        let path = raw.trim().replace('\\', "/");
        if path.is_empty()
            || path.starts_with('/')
            || path.starts_with('-')
            || path.contains("..")
            || path.contains(':')
            || path.chars().any(|c| c.is_whitespace() || c == '\n' || c == '\r' || c == '\0')
        {
            return refused("history-rewrite-path-invalid", format!("{raw} is not a safe relative file path"));
        }
        if !paths.iter().any(|held| held == &path) {
            paths.push(path);
        }
    }
    if req.literal.is_empty() {
        return refused("history-rewrite-literal-absent", "the literal to remove is empty");
    }
    if req.literal.chars().any(|c| c == '\n' || c == '\r' || c == '\0') {
        return refused("history-rewrite-literal-unsafe", "the literal holds a newline or NUL byte");
    }
    let replacement = if req.replacement.is_empty() {
        "REMOVED".to_string()
    } else {
        req.replacement.clone()
    };
    if replacement.chars().any(|c| c == '\n' || c == '\r' || c == '\0') {
        return refused("history-rewrite-replacement-unsafe", "the replacement holds a newline or NUL byte");
    }
    if req.reason.chars().any(|c| c == '\n' || c == '\r' || c == '\0') {
        return refused("history-rewrite-reason-unsafe", "the reason holds a newline or NUL byte");
    }

    let root = PathBuf::from(crate::act::office());
    let repo_candidate = if req.repo.trim().is_empty() {
        root.clone()
    } else {
        let named = PathBuf::from(&req.repo);
        if named.is_absolute() { named } else { root.join(named) }
    };
    let repo = match std::fs::canonicalize(&repo_candidate) {
        Ok(path) => path,
        Err(error) => return refused("history-rewrite-repo-absent", format!("{}: {error}", req.repo)),
    };
    let repo_clean = clean_path(&repo);
    let repo_clean = repo_clean.strip_prefix("//?/").unwrap_or(&repo_clean).to_string();
    let repo = PathBuf::from(&repo_clean);
    let root_canon = std::fs::canonicalize(&root).unwrap_or_else(|_| root.clone());
    let root_clean = clean_path(&root_canon);
    let root_clean = root_clean.strip_prefix("//?/").unwrap_or(&root_clean).to_string();
    let repo_text = repo_clean.to_lowercase();
    let root_text = root_clean.to_lowercase();
    if !repo_text.starts_with(&root_text) {
        return refused("history-rewrite-repo-outside-office", format!("{} is outside {}", repo.display(), root.display()));
    }
    let (inside, _, _) = git(&repo, &["rev-parse", "--is-inside-work-tree"]);
    if !inside {
        return refused("history-rewrite-not-a-repository", format!("{} is not a Git worktree", repo.display()));
    }
    let (clean, status_out, status_err) = git(&repo, &["status", "--porcelain"]);
    if !clean {
        return refused("history-rewrite-status-failed", status_err.trim());
    }
    if !status_out.trim().is_empty() {
        return refused("history-rewrite-worktree-dirty", "the worktree has changes; commit or clear them before a rewrite");
    }

    let ticket_id = req.ticket.split('@').next().unwrap_or("").split_whitespace().next().unwrap_or("");
    let ticket_path = root.join("tickets").join(format!("{ticket_id}.md"));
    let ticket_text = match std::fs::read_to_string(&ticket_path) {
        Ok(text) if !text.is_empty() => text,
        _ => return refused("history-rewrite-ticket-absent", format!("{} is not readable", ticket_path.display())),
    };
    if !ticket_text.contains(&branch) {
        return refused("history-rewrite-branch-unlisted", format!("{branch} is not named in tickets/{ticket_id}.md"));
    }

    let ref_name = format!("refs/heads/{branch}");
    let (branch_ok, old_tip_out, _) = git(&repo, &["rev-parse", "--verify", &ref_name]);
    let old_tip = old_tip_out.trim().to_string();
    if !branch_ok || old_tip.is_empty() {
        return refused("history-rewrite-branch-absent", format!("{branch} is not a branch in {}", repo.display()));
    }
    let scan_arg = format!("-S{}", req.literal);
    let (scan_ok, scan_out, scan_err) = git(&repo, &["log", &ref_name, "--format=%H", &scan_arg]);
    if !scan_ok {
        return refused("history-rewrite-scan-failed", scan_err.trim());
    }
    if scan_out.trim().is_empty() {
        return refused("history-rewrite-literal-absent-on-branch", "the literal does not occur on this branch; nothing to rewrite");
    }

    let literal_digest = format!("blake3:{}", blake3::hash(req.literal.as_bytes()).to_hex());
    let paths_text = paths.join(",");
    let claim = format!(
        "history-rewrite|{}|{}|{}|{}|{}|{}|{}|{}",
        clean_path(&repo), branch, old_tip, literal_digest, paths_text, replacement, req.ticket, req.reason
    );
    let secs = SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0);
    let backup_ref = format!("refs/backup/history-rewrite/{branch}/{secs}");

    if req.proof.trim().is_empty() {
        return json!({
            "held": false,
            "refusal": "receipt-absent",
            "detail": "a history rewrite needs --proof <envelope>: two distinct keys over this claim",
            "claim": claim,
            "branch": branch,
            "old_tip": old_tip,
            "literal_digest": literal_digest,
            "backup_ref": backup_ref,
            "paths": paths,
            "ticket": req.ticket,
        });
    }
    let proof_text = if req.proof.trim_start().starts_with('{') {
        req.proof.clone()
    } else {
        match std::fs::read_to_string(req.proof.trim()) {
            Ok(text) => text,
            Err(error) => return refused("envelope-malformed", format!("{}: {error}", req.proof.trim())),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&proof_text) {
        Ok(envelope) => envelope,
        Err(error) => return refused("envelope-malformed", error.to_string()),
    };
    if let Err(code) = crate::envelope::verify(&envelope) {
        return refused(code, "the envelope did not verify against its two keys");
    }
    if envelope.claim != claim {
        return json!({
            "held": false,
            "refusal": "receipt-not-this-act",
            "detail": "the signed claim is not this repository, branch, old tip, paths, literal digest and ticket",
            "claim": claim,
            "signed": envelope.claim,
        });
    }

    let script = Path::new(env!("CARGO_MANIFEST_DIR")).join("tools").join("history-rewrite.sh");
    if !script.is_file() {
        return refused("history-rewrite-script-absent", format!("{} is not on disk", script.display()));
    }

    let (backup_ok, _, backup_err) = git(&repo, &["update-ref", &backup_ref, &old_tip]);
    if !backup_ok {
        return refused("history-rewrite-backup-failed", backup_err.trim());
    }
    let audit_path = root.join("orchestration-devkit").join("logs").join("history-rewrite.jsonl");
    let at = crate::utc_now_iso();
    let pre_row = json!({
        "at": at,
        "route": "history-rewrite",
        "stage": "before",
        "held": true,
        "refusal": Value::Null,
        "ticket": req.ticket,
        "branch": branch,
        "old_tip": old_tip,
        "new_tip": Value::Null,
        "backup_ref": backup_ref,
        "literal_digest": literal_digest,
        "paths": paths,
        "replacement": replacement,
        "reason": req.reason,
        "verification_digest": Value::Null,
    });
    if let Err(error) = append_row(&audit_path, &pre_row) {
        return refused("history-rewrite-audit-unwritable", error);
    }

    let mut command = Command::new("bash");
    command
        .arg(&script)
        .arg(&repo)
        .arg(&branch)
        .arg(&replacement)
        .args(&paths)
        .env("HISTORY_REWRITE_LITERAL", &req.literal);
    let output = command.output();
    let (script_ok, script_out, script_err) = match output {
        Ok(done) => (
            done.status.success(),
            String::from_utf8_lossy(&done.stdout).to_string(),
            String::from_utf8_lossy(&done.stderr).to_string(),
        ),
        Err(error) => (false, String::new(), format!("bash: {error}")),
    };
    if !script_ok {
        let fail_row = json!({
            "at": crate::utc_now_iso(),
            "route": "history-rewrite",
            "stage": "failed",
            "held": false,
            "refusal": "history-rewrite-script-failed",
            "ticket": req.ticket,
            "branch": branch,
            "old_tip": old_tip,
            "new_tip": Value::Null,
            "backup_ref": backup_ref,
            "literal_digest": literal_digest,
            "paths": paths,
            "replacement": replacement,
            "reason": req.reason,
            "verification_digest": Value::Null,
            "script_exit": "nonzero",
            "stderr_tail": script_err.lines().rev().take(4).collect::<Vec<_>>().into_iter().rev().collect::<Vec<_>>(),
        });
        let _ = append_row(&audit_path, &fail_row);
        return json!({
            "held": false,
            "refusal": "history-rewrite-script-failed",
            "detail": script_err.trim(),
            "branch": branch,
            "old_tip": old_tip,
            "backup_ref": backup_ref,
            "ticket": req.ticket,
            "stdout": script_out,
            "stderr": script_err,
        });
    }

    let original_ref = format!("refs/original/refs/heads/{branch}");
    let had_original = git(&repo, &["rev-parse", "--verify", "--quiet", &original_ref]).0;
    if had_original {
        let _ = git(&repo, &["update-ref", "-d", &original_ref]);
    }
    let still_original = git(&repo, &["rev-parse", "--verify", "--quiet", &original_ref]).0;
    if still_original {
        return refused("history-rewrite-original-ref-remains", "the filter-branch original ref is still present");
    }
    let (new_ok, new_out, new_err) = git(&repo, &["rev-parse", "--verify", &ref_name]);
    let new_tip = new_out.trim().to_string();
    if !new_ok || new_tip.is_empty() {
        return refused("history-rewrite-new-tip-absent", new_err.trim());
    }
    let (verify_ok, verify_out, verify_err) = git(&repo, &["log", &ref_name, "--format=%H", &scan_arg]);
    if !verify_ok {
        return refused("history-rewrite-verify-failed", verify_err.trim());
    }
    let literal_absent = verify_out.trim().is_empty();
    let (backup_read_ok, backup_read_out, _) = git(&repo, &["rev-parse", "--verify", &backup_ref]);
    let backup_points_old = backup_read_ok && backup_read_out.trim() == old_tip;
    let verification_digest = format!(
        "blake3:{}",
        blake3::hash(format!("history-rewrite-verified|{branch}|{new_tip}|{literal_absent}|{paths_text}").as_bytes()).to_hex()
    );
    let final_row = json!({
        "at": crate::utc_now_iso(),
        "route": "history-rewrite",
        "stage": "after",
        "held": literal_absent && backup_points_old,
        "refusal": if literal_absent && backup_points_old { Value::Null } else { json!("history-rewrite-verify-failed") },
        "ticket": req.ticket,
        "branch": branch,
        "old_tip": old_tip,
        "new_tip": new_tip,
        "backup_ref": backup_ref,
        "backup_points_old": backup_points_old,
        "literal_digest": literal_digest,
        "paths": paths,
        "replacement": replacement,
        "reason": req.reason,
        "literal_absent": literal_absent,
        "refs_original_removed": !still_original,
        "verification_digest": verification_digest,
    });
    if let Err(error) = append_row(&audit_path, &final_row) {
        return refused("history-rewrite-audit-unwritable", error);
    }
    if !literal_absent {
        return json!({
            "held": false,
            "refusal": "history-rewrite-literal-remains",
            "detail": "the literal still appears in the rewritten branch history",
            "branch": branch,
            "old_tip": old_tip,
            "new_tip": new_tip,
            "backup_ref": backup_ref,
            "literal_digest": literal_digest,
            "verification_digest": verification_digest,
            "ticket": req.ticket,
        });
    }
    if !backup_points_old {
        return refused("history-rewrite-backup-mismatch", "the backup ref does not point at the old tip");
    }
    let _ = crate::outbox::note(&root, &req.ticket, "history-rewrite", &format!("branch {branch} {new_tip}"));
    json!({
        "held": true,
        "refusal": Value::Null,
        "route": "history-rewrite",
        "branch": branch,
        "old_tip": old_tip,
        "new_tip": new_tip,
        "backup_ref": backup_ref,
        "backup_points_old": backup_points_old,
        "literal_digest": literal_digest,
        "paths": paths,
        "replacement": replacement,
        "reason": req.reason,
        "literal_absent": literal_absent,
        "refs_original_removed": !still_original,
        "verification_digest": verification_digest,
        "audit_row": clean_path(&audit_path),
        "script": clean_path(&script),
        "ticket": req.ticket,
    })
}
