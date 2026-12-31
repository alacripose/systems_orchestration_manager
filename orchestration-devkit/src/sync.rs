//! The two verbs the door was missing: a read of a named remote, and a merge that never touches `main`.
//!
//! Buffy's ruling of 2026-12-13 (GATE-0040): the branch was cut from the local `main` while the origin
//! `main` had moved ten commits, so the pull request came back `CONFLICTING`, no workflow ran, and the
//! merge gate refused `gate-checks-absent`. The office had no fetch and no merge of its own, so the
//! branch could not be closed from here. History is never rewritten in this family, so the answer is a
//! merge and not a rebase.
//!
//! Each verb refuses by name, each one takes a dual-signed envelope over its own claim, and a fetch
//! writes the row it read: remote, ref, old head, new head and bytes.

use serde_json::{json, Value};
use std::path::PathBuf;
use std::process::Command;

use crate::act;
use crate::envelope;

/// The register that names the declared remotes beside the declared routes.
fn register_path() -> PathBuf {
    PathBuf::from(act::office())
        .join("orchestration-devkit")
        .join("routes.json")
}

/// The remotes the register names. A register that cannot be read declares none, so every fetch is
/// refused by name rather than admitted by a guess.
pub fn declared_remotes() -> Vec<String> {
    let text = std::fs::read_to_string(register_path()).unwrap_or_default();
    let parsed: Value = serde_json::from_str(&text).unwrap_or(Value::Null);
    parsed
        .get("remotes")
        .and_then(|rows| rows.as_array())
        .map(|rows| {
            rows.iter()
                .filter_map(|row| row.as_str().map(|text| text.to_string()))
                .collect()
        })
        .unwrap_or_default()
}

/// A proof over one claim. Empty is `receipt-absent`, a proof for other words is `receipt-not-this-act`.
fn proof_over(claim: &str, proof: &str) -> Result<(), String> {
    if proof.trim().is_empty() {
        return Err("receipt-absent".to_string());
    }
    let parsed: envelope::Envelope =
        serde_json::from_str(proof).map_err(|_| "envelope-malformed".to_string())?;
    match envelope::verify(&parsed) {
        Ok(_) => {
            if parsed.claim == claim {
                Ok(())
            } else {
                Err("receipt-not-this-act".to_string())
            }
        }
        Err(code) => Err(code.to_string()),
    }
}

fn git(root: &PathBuf, words: &[&str]) -> (bool, String, String) {
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args(words)
        .output();
    match output {
        Ok(done) => (
            done.status.success(),
            String::from_utf8_lossy(&done.stdout).to_string(),
            String::from_utf8_lossy(&done.stderr).to_string(),
        ),
        Err(error) => (false, String::new(), format!("{error}")),
    }
}

fn git_as(root: &PathBuf, words: &[&str], name: &str, email: &str) -> (bool, String, String) {
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args(words)
        .env("GIT_AUTHOR_NAME", name)
        .env("GIT_AUTHOR_EMAIL", email)
        .env("GIT_COMMITTER_NAME", name)
        .env("GIT_COMMITTER_EMAIL", email)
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
        Err(error) => (false, String::new(), format!("{error}")),
    }
}

fn head_of(root: &PathBuf, reference: &str) -> String {
    let (ok, stdout, _) = git(root, &["rev-parse", "--verify", reference]);
    if ok {
        stdout.trim().to_string()
    } else {
        String::new()
    }
}

/// `devkit-example fetch --remote <name> --ref <ref> --ticket <id> --proof <envelope>`.
///
/// The remote must be named in the register. The verb writes the row it read under `logs/records/`.
pub fn fetch_remote(remote: &str, reference: &str, ticket: &str, proof: &str) -> Value {
    let declared = declared_remotes();
    if !declared.iter().any(|row| row == remote) {
        return json!({ "held": false, "refusal": "fetch-remote-undeclared",
            "detail": format!("{remote} is not named in {}", register_path().display()),
            "declared": declared, "ticket": ticket });
    }
    if reference.is_empty() {
        return json!({ "held": false, "refusal": "fetch-ref-unnamed",
            "detail": "name the ref to read with --ref", "ticket": ticket });
    }
    let claim = format!("fetch|{remote}|{reference}|{ticket}");
    if let Err(code) = proof_over(&claim, proof) {
        return json!({ "held": false, "refusal": code, "claim": claim, "ticket": ticket });
    }
    let root = PathBuf::from(act::office());
    // The tracking ref is what a fetch moves, so that is what the row names on both sides of the act.
    let tracking = format!("{remote}/{reference}");
    let old_head = head_of(&root, &tracking);
    let (ok, stdout, stderr) = git(&root, &["fetch", remote, reference]);
    let fetched = head_of(&root, "FETCH_HEAD");
    let new_head = if fetched.is_empty() { head_of(&root, &tracking) } else { fetched };
    // A worktree's `.git` is a file, so the path to FETCH_HEAD comes from git rather than from a guess.
    let (path_ok, path_out, _) = git(&root, &["rev-parse", "--git-path", "FETCH_HEAD"]);
    let spelled = path_out.trim().to_string();
    let bytes = if path_ok && !spelled.is_empty() {
        std::fs::read(root.join(&spelled)).map(|body| body.len()).unwrap_or(0)
    } else {
        0
    };
    let at = crate::utc_now_iso();
    let row = json!({ "at": at, "remote": remote, "ref": reference,
        "old_head": old_head, "new_head": new_head, "bytes": bytes,
        "held": ok, "ticket": ticket, "claim_digest": format!("blake3:{}", blake3::hash(claim.as_bytes()).to_hex()),
        "schema": "popit.devkit-fetch/1" });
    let row_text = format!("{}\n", serde_json::to_string(&row).unwrap_or_default());
    let rows_path = root.join("logs").join("records").join("fetches.jsonl");
    if let Some(parent) = rows_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let mut rows = std::fs::read_to_string(&rows_path).unwrap_or_default();
    rows.push_str(&row_text);
    let written = std::fs::write(&rows_path, rows.as_bytes());
    let mut answer = json!({ "held": ok, "remote": remote, "ref": reference,
        "old_head": old_head, "new_head": new_head, "bytes": bytes,
        "refusal": if ok { Value::Null } else { json!("fetch-failed") },
        "row": rows_path.to_string_lossy().to_string(),
        "row_digest": format!("blake3:{}", blake3::hash(row_text.as_bytes()).to_hex()),
        "row_written": written.is_ok(),
        "stdout": stdout, "stderr": stderr, "ticket": ticket });
    if !ok {
        answer["refusal"] = json!("fetch-failed");
    }
    answer
}

/// Which refusal a failed merge is: a conflict is its own word, anything else is `merge-failed`.
fn classify_merge_failure(stderr: &str) -> &'static str {
    if stderr.contains("CONFLICT") || stderr.contains("Automatic merge failed") {
        "merge-blocked-by-conflict"
    } else {
        "merge-failed"
    }
}

/// `devkit-example merge --branch <branch> --from <ref> --worktree <path> --ticket <id> --proof <envelope> --name <name> --email <address>`.
///
/// The target must be a branch, and it is never `main`. A conflict aborts the merge and refuses
/// `merge-blocked-by-conflict`, so a half-merged tree is not left behind. The caller's name and
/// address are required and set both author and committer on the merge commit.
pub fn merge_branch(branch: &str, from: &str, worktree: &str, ticket: &str, proof: &str, name: &str, email: &str) -> Value {
    if branch.is_empty() || branch == "HEAD" || branch == "-" {
        return json!({ "held": false, "refusal": "merge-target-not-a-branch",
            "detail": format!("`{branch}` is not a branch name"), "ticket": ticket });
    }
    if branch == "main" {
        return json!({ "held": false, "refusal": "merge-would-touch-main",
            "detail": "main is merged by Buffy, never by an agent", "ticket": ticket });
    }
    if from.is_empty() {
        return json!({ "held": false, "refusal": "merge-from-absent",
            "detail": "name the ref to merge with --from", "ticket": ticket });
    }
    if from == branch {
        return json!({ "held": false, "refusal": "merge-target-not-a-branch",
            "detail": format!("{from} is the branch itself"), "ticket": ticket });
    }
    let (author_name, author_email) = match crate::gate::resolve_identity("", name, email, "") {
        Ok(pair) => pair,
        Err(mut refusal) => {
            refusal["ticket"] = json!(ticket);
            return refusal;
        }
    };
    let claim = format!("merge|{worktree}|{from}|{branch}|{ticket}");
    if let Err(code) = proof_over(&claim, proof) {
        return json!({ "held": false, "refusal": code, "claim": claim, "ticket": ticket });
    }
    let root = PathBuf::from(act::office());
    let candidate = PathBuf::from(worktree);
    // The door may sit in a worktree of its own, so a sibling office's `lives/` counts as a worktree too,
    // and a path with no `lives/` step in it never does.
    let spelled = worktree.replace('\\', "/");
    let inside_lives = !worktree.is_empty()
        && candidate.is_absolute()
        && !worktree.contains("..")
        && (candidate.starts_with(root.join("lives")) || spelled.contains("/lives/"));
    if !inside_lives {
        return json!({ "held": false, "refusal": "merge-worktree-refused",
            "detail": format!("{worktree} is not under {}/lives", root.display()), "ticket": ticket });
    }
    let (ok_now, current_text, _) = git(&candidate, &["rev-parse", "--abbrev-ref", "HEAD"]);
    let current_branch = if ok_now { current_text.trim().to_string() } else { String::new() };
    if current_branch != branch {
        return json!({ "held": false, "refusal": "merge-target-not-a-branch",
            "detail": format!("{worktree} is on {current_branch}, not {branch}"), "ticket": ticket });
    }
    if branch == "main" {
        return json!({ "held": false, "refusal": "merge-would-touch-main",
            "detail": "the worktree is on main", "ticket": ticket });
    }
    let old_head = head_of(&candidate, "HEAD");
    let message = format!("Merge {from} into {branch} ({ticket})");
    let (ok, stdout, stderr) = git_as(&candidate, &["merge", "--no-ff", from, "-m", &message], &author_name, &author_email);
    if !ok {
        let code = classify_merge_failure(&stderr);
        if code == "merge-blocked-by-conflict" {
            let _ = git(&candidate, &["merge", "--abort"]);
        }
        return json!({ "held": false, "refusal": code, "branch": branch, "from": from,
            "worktree": worktree, "old_head": old_head, "stdout": stdout, "stderr": stderr,
            "ticket": ticket });
    }
    let new_head = head_of(&candidate, "HEAD");
    json!({ "held": true, "branch": branch, "from": from, "worktree": worktree,
        "old_head": old_head, "new_head": new_head,
        "author_name": author_name, "author_email": author_email,
        "refusal": Value::Null, "stdout": stdout, "stderr": stderr, "ticket": ticket })
}

/// The suite cases for the two verbs. Each refusal is proved by calling the verb, not by a note.
pub fn guards() -> Vec<(bool, &'static str, String)> {
    let ticket = "T-SYNC@systems_orchestration_manager";
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let code_of = |answer: &Value| answer["refusal"].as_str().unwrap_or("").to_string();

    let undeclared = fetch_remote("upstream", "main", ticket, "");
    rows.push((
        code_of(&undeclared) == "fetch-remote-undeclared",
        "a-fetch-of-an-undeclared-remote-is-refused",
        format!("{} said {}", "upstream", code_of(&undeclared)),
    ));

    let no_proof = fetch_remote("origin", "main", ticket, "");
    rows.push((
        code_of(&no_proof) == "receipt-absent",
        "a-fetch-without-a-proof-is-refused",
        format!("origin said {}", code_of(&no_proof)),
    ));

    let head = merge_branch("HEAD", "origin/main", "", ticket, "", "", "");
    rows.push((
        code_of(&head) == "merge-target-not-a-branch",
        "a-merge-target-that-is-not-a-branch-is-refused",
        format!("HEAD said {}", code_of(&head)),
    ));

    let main = merge_branch("main", "origin/main", "", ticket, "", "", "");
    rows.push((
        code_of(&main) == "merge-would-touch-main",
        "a-merge-into-main-is-refused",
        format!("main said {}", code_of(&main)),
    ));

    let conflict = classify_merge_failure("CONFLICT (content): Merge conflict in src/main.rs");
    rows.push((
        conflict == "merge-blocked-by-conflict",
        "a-merge-blocked-by-conflict-is-refused",
        format!("a conflict said {conflict}"),
    ));

    let none = classify_merge_failure("fatal: not something we can merge");
    rows.push((
        none == "merge-failed",
        "a-merge-that-fails-for-another-reason-is-named",
        format!("a plain failure said {none}"),
    ));

    let no_author = merge_branch("ruan/branch", "origin/main", "C:/office/lives/ruan/wt", ticket, "", "", "");
    rows.push((
        code_of(&no_author) == "commit-author-absent",
        "a-merge-without-a-caller-identity-is-refused",
        format!("no identity said {}", code_of(&no_author)),
    ));

    let no_email = merge_branch("ruan/branch", "origin/main", "C:/office/lives/ruan/wt", ticket, "", "Ruan", "");
    rows.push((
        code_of(&no_email) == "commit-author-absent",
        "a-merge-without-a-caller-address-is-refused",
        format!("no address said {}", code_of(&no_email)),
    ));

    let forbidden = merge_branch("ruan/branch", "origin/main", "C:/office/lives/ruan/wt", ticket, "", "Buffy", "buffy@family");
    rows.push((
        code_of(&forbidden) == "commit-author-forbidden",
        "a-merge-for-buffy-is-refused",
        format!("Buffy said {}", code_of(&forbidden)),
    ));

    let named = merge_branch("ruan/branch", "origin/main", "C:/office/lives/ruan/wt", ticket, "", "Ruan", "ruan@family");
    rows.push((
        code_of(&named) == "receipt-absent",
        "a-merge-with-a-caller-identity-still-needs-its-proof",
        format!("named Ruan said {}", code_of(&named)),
    ));

    rows
}
