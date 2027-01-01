//! Concurrency routes: a signed branch delete, the proof judge shared with `worktree --remove`,
//! and the selftest rows for those routes and the compare-and-swap write guard.

use serde_json::{json, Value};

/// Judge a signed proof envelope over one exact claim.
///
/// The proof may be the envelope JSON itself or a path to an envelope file. `mismatch` is the refusal code
/// used when the envelope verifies but was signed over another claim. Returns None when the proof holds.
pub fn judge_proof_as(claim: &str, ticket: &str, proof: &str, mismatch: &str) -> Option<Value> {
    if ticket.trim().is_empty() {
        return Some(json!({ "held": false, "refusal": "act-not-ticketed",
            "claim": claim, "detail": "this act needs a ticket" }));
    }
    if proof.trim().is_empty() {
        return Some(json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
            "detail": "this route needs --proof <envelope>: two distinct keys over this claim" }));
    }
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else if proof.contains('/') || proof.contains(std::path::MAIN_SEPARATOR) {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return Some(json!({ "held": false, "refusal": "envelope-absent",
                "claim": claim, "detail": format!("{proof}: {error}") })),
        }
    } else {
        proof.to_string()
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(error) => return Some(json!({ "held": false, "refusal": "envelope-malformed",
            "claim": claim, "detail": error.to_string() })),
    };
    if let Err(code) = crate::envelope::verify(&envelope) {
        return Some(json!({ "held": false, "refusal": code, "claim": claim,
            "detail": "the envelope did not verify against its two keys" }));
    }
    if envelope.claim != claim {
        return Some(json!({ "held": false, "refusal": mismatch, "claim": claim,
            "signed": envelope.claim, "detail": "the signed claim is not this act" }));
    }
    None
}

/// Delete one branch from a repository under a signed claim.
///
/// Claim: `branch-delete|<repo>|<branch>|<head>|<ticket>`. The route reads the branch head, requires the
/// branch to be named in the ticket, verifies the envelope, refuses while any worktree holds the branch,
/// then deletes that exact branch with `git branch -D`.
pub fn branch_delete(repo_arg: &str, branch: &str, ticket: &str, proof: &str) -> Value {
    if ticket.trim().is_empty() {
        return json!({ "held": false, "refusal": "act-not-ticketed",
            "detail": "a branch delete is an act and needs a ticket" });
    }
    let branch = branch.trim();
    if branch.is_empty() {
        return json!({ "held": false, "refusal": "branch-delete-branch-absent",
            "detail": "a branch delete names --branch" });
    }
    if branch == "main" || branch == "master" {
        return json!({ "held": false, "refusal": "branch-delete-main-refused", "branch": branch,
            "detail": format!("{branch} is never deleted by an agent") });
    }
    let repo = if repo_arg.trim().is_empty() {
        std::path::PathBuf::from(crate::act::office())
    } else {
        match crate::act::inside(repo_arg, ticket) {
            Ok(path) => path,
            Err(refusal) => {
                let code = crate::act::refusal_code(&refusal);
                return json!({ "held": false, "refusal": code, "detail": refusal,
                    "repo": repo_arg, "ticket": ticket });
            }
        }
    };
    if !repo.join(".git").exists() {
        return json!({ "held": false, "refusal": "branch-delete-repo-not-git",
            "repo": repo.to_string_lossy().replace('\\', "/"),
            "detail": "the named repository holds no .git" });
    }
    let repo_text = repo.to_string_lossy().replace('\\', "/");
    let head_read = crate::act::run_with_timeout(
        "git",
        &["-C".to_string(), repo_text.clone(), "rev-parse".to_string(), "--verify".to_string(),
          format!("refs/heads/{branch}")],
        ticket,
        Some(60_000),
    );
    let head = head_read["stdout"].as_str().unwrap_or("").trim().to_string();
    if head.is_empty() {
        return json!({ "held": false, "refusal": "branch-delete-branch-absent",
            "repo": repo_text, "branch": branch,
            "detail": head_read["stderr"].as_str().unwrap_or("branch not found").to_string() });
    }
    let ticket_text = std::fs::read_to_string(
        std::path::Path::new(crate::act::office()).join("tickets")
            .join(format!("{}.md", crate::ratchet::ticket_id(ticket)))
    ).unwrap_or_default();
    if !ticket_text.contains(branch) {
        return json!({ "held": false, "refusal": "gate-branch-delete-branch-unlisted",
            "repo": repo_text, "branch": branch,
            "detail": format!("{branch} is not named in the ticket for this branch delete") });
    }
    let claim = format!("branch-delete|{repo_text}|{branch}|{head}|{ticket}");
    if let Some(frame) = judge_proof_as(&claim, ticket, proof, "receipt-not-this-branch-delete") {
        return frame;
    }
    let list = crate::act::run_with_timeout(
        "git",
        &["-C".to_string(), repo_text.clone(), "worktree".to_string(), "list".to_string(),
          "--porcelain".to_string()],
        ticket,
        Some(60_000),
    );
    let listing = list["stdout"].as_str().unwrap_or("").to_string();
    let mut current_path = String::new();
    let mut checked_out_at: Option<String> = None;
    for line in listing.lines() {
        let line = line.trim();
        if let Some(rest) = line.strip_prefix("worktree ") {
            current_path = rest.to_string();
        }
        if let Some(rest) = line.strip_prefix("branch ") {
            if rest.trim() == format!("refs/heads/{branch}") {
                checked_out_at = Some(current_path.clone());
            }
        }
    }
    if let Some(at) = checked_out_at {
        return json!({ "held": false, "refusal": "branch-delete-checked-out",
            "repo": repo_text, "branch": branch, "checked_out_at": at, "claim": claim,
            "detail": format!("{branch} is checked out at {at}; remove that worktree first") });
    }
    let output = std::process::Command::new("git")
        .arg("-C").arg(&repo).arg("branch").arg("-D").arg(branch)
        .env("GIT_TERMINAL_PROMPT", "0")
        .output();
    let (ok, stdout, stderr) = match output {
        Ok(done) => (done.status.success(),
                     String::from_utf8_lossy(&done.stdout).to_string(),
                     String::from_utf8_lossy(&done.stderr).to_string()),
        Err(error) => (false, String::new(), format!("{error}")),
    };
    let after = crate::act::run_with_timeout(
        "git",
        &["-C".to_string(), repo_text.clone(), "rev-parse".to_string(), "--verify".to_string(),
          format!("refs/heads/{branch}")],
        ticket,
        Some(60_000),
    );
    let after_head = after["stdout"].as_str().unwrap_or("").trim().to_string();
    let deleted = ok && after_head.is_empty();
    json!({
        "held": deleted,
        "refusal": if deleted { Value::Null } else { json!("branch-delete-failed") },
        "code": if deleted { json!("branch-deleted") } else { Value::Null },
        "repo": repo_text,
        "branch": branch,
        "head": head,
        "deleted": deleted,
        "claim": claim,
        "stdout": stdout.trim(),
        "stderr": stderr.trim(),
        "ticket": ticket,
    })
}

/// Selftest rows for the signed branch delete, the proof judge and the shared-write guard.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let claim = "branch-delete|F:/repo|ruan/selftest|0123|T-SELFTEST";
    let other = "branch-delete|F:/repo|ruan/selftest|4567|T-SELFTEST";
    let key_a = ed25519_dalek::SigningKey::from_bytes(&[7u8; 32]);
    let key_b = ed25519_dalek::SigningKey::from_bytes(&[9u8; 32]);
    let envelope = crate::envelope::sign(other, &key_a, &key_b);
    let proof = serde_json::to_string(&envelope).unwrap_or_default();

    let absent = judge_proof_as(claim, "T-1", "", "receipt-not-this-branch-delete");
    rows.push((
        absent.as_ref().and_then(|frame| frame["refusal"].as_str()) == Some("receipt-absent"),
        "a-signed-route-refuses-a-missing-proof",
        format!("answered {:?}", absent.as_ref().and_then(|frame| frame["refusal"].as_str())),
    ));
    let malformed = judge_proof_as(claim, "T-1", "not-json", "receipt-not-this-branch-delete");
    rows.push((
        malformed.as_ref().and_then(|frame| frame["refusal"].as_str()) == Some("envelope-malformed"),
        "a-signed-route-refuses-a-malformed-proof",
        format!("answered {:?}", malformed.as_ref().and_then(|frame| frame["refusal"].as_str())),
    ));
    let mismatch = judge_proof_as(claim, "T-1", &proof, "receipt-not-this-branch-delete");
    rows.push((
        mismatch.as_ref().and_then(|frame| frame["refusal"].as_str()) == Some("receipt-not-this-branch-delete"),
        "a-proof-for-another-claim-refuses-by-name",
        format!("answered {:?}", mismatch.as_ref().and_then(|frame| frame["refusal"].as_str())),
    ));
    let exact = crate::envelope::sign(claim, &key_a, &key_b);
    let exact_proof = serde_json::to_string(&exact).unwrap_or_default();
    rows.push((
        judge_proof_as(claim, "T-1", &exact_proof, "receipt-not-this-branch-delete").is_none(),
        "a-dual-signed-proof-over-the-exact-claim-holds",
        "the envelope verified over the exact claim".to_string(),
    ));
    let main_refused = branch_delete("", "main", "T-1", "");
    rows.push((
        main_refused["refusal"].as_str() == Some("branch-delete-main-refused"),
        "branch-delete-main-refused",
        format!("answered {:?}", main_refused["refusal"].as_str()),
    ));
    let missing = branch_delete("", "selftest-branch-absent-9f3a", "T-1", "");
    rows.push((
        missing["refusal"].as_str() == Some("branch-delete-branch-absent"),
        "branch-delete-branch-absent",
        format!("answered {:?}", missing["refusal"].as_str()),
    ));

    let base = std::path::Path::new(crate::act::office())
        .join("probes").join("work").join("concurrent-selftest");
    let target = base.join("orchestration-devkit").join("roster.json");
    if let Some(parent) = target.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let body = b"{\"schema\":\"popit.family-roster/1\",\"members\":[]}";
    let _ = std::fs::write(&target, body);
    let required = crate::act::shared_write_guard(&target, "");
    rows.push((
        required.as_ref().err().and_then(|frame| frame["refusal"].as_str()) == Some("write-if-digest-required"),
        "write-if-digest-required-on-a-shared-file",
        format!("answered {:?}", required.as_ref().err().and_then(|frame| frame["refusal"].as_str())),
    ));
    let changed = crate::act::shared_write_guard(&target, "blake3:0000");
    rows.push((
        changed.as_ref().err().and_then(|frame| frame["refusal"].as_str()) == Some("write-digest-changed"),
        "write-digest-changed-when-the-file-moved",
        format!("answered {:?}", changed.as_ref().err().and_then(|frame| frame["refusal"].as_str())),
    ));
    let digest = format!("blake3:{}", blake3::hash(body).to_hex());
    let matching = crate::act::shared_write_guard(&target, &digest);
    rows.push((
        matching.is_ok(),
        "write-if-digest-matches-the-bytes-the-writer-read",
        format!("digest {digest} answered {:?}", matching.as_ref().err().and_then(|frame| frame["refusal"].as_str())),
    ));
    let plain = base.join("notes.txt");
    let _ = std::fs::write(&plain, b"x");
    rows.push((
        crate::act::shared_write_guard(&plain, "").is_ok(),
        "a-private-file-needs-no-if-digest",
        "a non-shared path was admitted without a digest".to_string(),
    ));
    let _ = std::fs::remove_dir_all(&base);
    rows
}
