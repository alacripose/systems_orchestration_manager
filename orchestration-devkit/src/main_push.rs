//! Buffy's main-push route: push local `main` to `origin/main` with an exact old-sha lease.
//!
//! Only a signed request from Buffy's route key is admitted. The body names the ticket, the remote
//! `old` sha and the local `new` sha. The route reads the local `main` ref and the real remote ref,
//! checks that `old` is an ancestor of `new`, then runs one push with
//! `--force-with-lease=refs/heads/main:<old>`. It never pushes another ref, tag or remote. After a
//! push it reads the remote ref back and reports success only when it equals `new`. Every run that
//! reaches the ref checks queues and flushes one commons row under Buffy.

use serde_json::{json, Value};
use std::path::{Path, PathBuf};

use crate::signed_route::{authenticate, clean_path, git, ticket_file, AuthOptions};

const ROUTE_PATH: &str = "/door/main-push";

fn refused(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "route": "main-push", "refusal": code, "detail": detail.into() })
}

fn valid_sha(text: &str) -> bool {
    text.len() == 40 && text.chars().all(|c| c.is_ascii_hexdigit())
}

fn remote_main(repo: &Path) -> Result<String, String> {
    let (ok, code, out, err) = git(repo, &["ls-remote", "origin", "refs/heads/main"]);
    if !ok {
        return Err(format!("git ls-remote origin main failed (exit {:?}): {err}", code));
    }
    let line = out
        .lines()
        .find(|line| line.split_whitespace().nth(1) == Some("refs/heads/main"));
    let sha = line.and_then(|line| line.split_whitespace().next()).unwrap_or("");
    if !valid_sha(sha) {
        return Err(format!("origin has no main sha: {}", out.trim()));
    }
    Ok(sha.to_ascii_lowercase())
}

fn note_run(
    root: &Path,
    actor: &str,
    ticket: &str,
    old: &str,
    new: &str,
    result: &str,
    refusal_code: &str,
) -> Value {
    let time = crate::utc_now_iso();
    let refusal = if refusal_code.trim().is_empty() {
        "none"
    } else {
        refusal_code.trim()
    };
    let act = format!(
        "main-push result {result} refusal {refusal} ticket {ticket} old {old} new {new} at {time}"
    );
    let state_override = std::env::var("DEVKIT_OUTBOX_STATE").unwrap_or_default();
    let account_override = std::env::var("DEVKIT_OUTBOX_ACCOUNT").unwrap_or_default();
    let row_id = crate::outbox::new_row_id("mainpush");
    let queued = crate::outbox::enqueue(root, actor, &act, &row_id, &state_override);
    let row = queued.get("row").cloned().unwrap_or(Value::Null);
    let queued_ok = queued.get("held").and_then(Value::as_bool) == Some(true);
    let flush = if queued_ok {
        crate::outbox::flush_row(root, 5, &state_override, &account_override, &row_id)
    } else {
        json!({
            "held": false,
            "refusal": "outbox-row-not-queued",
            "detail": "the commons row was not queued, so no flush ran",
        })
    };
    json!({
        "held": queued_ok,
        "actor": actor,
        "row_id": row.get("row_id").cloned().unwrap_or(Value::String(row_id)),
        "row_time": row.get("time").cloned().unwrap_or(Value::Null),
        "state": queued.get("state").cloned().unwrap_or(Value::Null),
        "flush": flush,
    })
}

fn refusal_answer(
    root: &Path,
    ticket: &str,
    old: &str,
    new: &str,
    repo: &Path,
    code: &str,
    detail: impl Into<String>,
    extra: Value,
) -> Value {
    let commons = note_run(root, "Buffy", ticket, old, new, "refused", code);
    let mut answer = json!({
        "held": false,
        "route": "main-push",
        "refusal": code,
        "detail": detail.into(),
        "ticket": ticket,
        "old": old,
        "new": new,
        "repo": clean_path(repo),
        "identity": "buffy",
        "commons": commons,
    });
    if let (Some(target), Value::Object(more)) = (answer.as_object_mut(), extra) {
        for (key, value) in more {
            target.insert(key, value);
        }
    }
    answer
}

/// Run one signed main-push request. Signature, time and nonce checks run before any repo read.
pub fn run_signed(document: &str) -> Value {
    let root = PathBuf::from(crate::act::office());
    let auth = match authenticate(
        document,
        &AuthOptions {
            route_path: ROUTE_PATH,
            prefix: "main-push",
            pubkey_env: "BUFFY_MAIN_PUSH_PUBKEY",
            nonce_dir_env: "DEVKIT_MAIN_PUSH_NONCE_DIR",
            nonce_dir_default: "route/state/main-push-nonces",
            nonce_replay_code: "main-push-nonce-replayed",
            require_empty_query: true,
        },
    ) {
        Ok(auth) => auth,
        Err(error) => return refused(&error.code, error.detail),
    };
    let parsed = auth.parsed;
    let op = parsed.get("op").and_then(Value::as_str).unwrap_or("");
    if op != "main-push" {
        return refused("main-push-op-refused", "body op must be main-push");
    }
    let ticket = parsed.get("ticket").and_then(Value::as_str).unwrap_or("").trim().to_string();
    if ticket.is_empty() {
        return refused("act-not-ticketed", "a main push is an act and needs a ticket");
    }
    let old_raw = parsed.get("old").and_then(Value::as_str).unwrap_or("").trim().to_ascii_lowercase();
    let new_raw = parsed.get("new").and_then(Value::as_str).unwrap_or("").trim().to_ascii_lowercase();
    if old_raw.is_empty() {
        return refused("main-push-old-absent", "body old must name the remote main sha the request expects");
    }
    if new_raw.is_empty() {
        return refused("main-push-new-absent", "body new must name the local main sha the request expects");
    }
    if !valid_sha(&old_raw) {
        return refused("main-push-old-invalid", "body old must be one 40-hex commit sha");
    }
    if !valid_sha(&new_raw) {
        return refused("main-push-new-invalid", "body new must be one 40-hex commit sha");
    }
    if ticket_file(&root, &ticket).is_none() {
        let id = crate::ratchet::ticket_id(&ticket);
        let repo = root.clone();
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-ticket-absent",
            format!("ticket {id} has no file at tickets/{id}.md or tickets/archive/{id}.md; a main push needs its ticket file"),
            json!({}),
        );
    }
    let repo_arg = parsed.get("repo").and_then(Value::as_str).unwrap_or("").trim().to_string();
    let repo_candidate = if repo_arg.is_empty() {
        root.clone()
    } else {
        let named = PathBuf::from(&repo_arg);
        if named.is_absolute() {
            named
        } else {
            root.join(named)
        }
    };
    let repo = match std::fs::canonicalize(&repo_candidate) {
        Ok(path) => PathBuf::from(clean_path(&path)),
        Err(error) => {
            return refusal_answer(
                &root,
                &ticket,
                &old_raw,
                &new_raw,
                &repo_candidate,
                "main-push-repo-absent",
                format!("{repo_arg}: {error}"),
                json!({}),
            );
        }
    };
    let root_canon = std::fs::canonicalize(&root).unwrap_or_else(|_| root.clone());
    let repo_text = clean_path(&repo).to_lowercase();
    let root_text = clean_path(&root_canon).to_lowercase();
    if !repo_text.starts_with(&root_text) {
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-repo-outside-office",
            format!("{} is outside {}", repo.display(), root.display()),
            json!({}),
        );
    }

    let (local_ok, _, local_out, local_err) =
        git(&repo, &["rev-parse", "--verify", "--quiet", "refs/heads/main"]);
    if !local_ok || local_out.is_empty() {
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-main-absent",
            format!("{} has no local main branch: {local_err}", clean_path(&repo)),
            json!({}),
        );
    }
    let local_main = local_out.lines().next().unwrap_or("").trim().to_ascii_lowercase();
    if local_main != new_raw {
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-local-main-mismatch",
            format!("local main is {local_main}, not new {new_raw}; nothing was pushed"),
            json!({ "local_main": local_main }),
        );
    }

    let remote_before = match remote_main(&repo) {
        Ok(sha) => sha,
        Err(detail) => {
            return refusal_answer(
                &root,
                &ticket,
                &old_raw,
                &new_raw,
                &repo,
                "main-push-remote-read-failed",
                detail,
                json!({ "local_main": local_main }),
            );
        }
    };
    if remote_before != old_raw {
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-old-mismatch",
            format!("origin main is {remote_before}, not old {old_raw}; nothing was pushed"),
            json!({ "local_main": local_main, "remote_main": remote_before }),
        );
    }

    let (ancestor_ok, ancestor_code, _, ancestor_err) =
        git(&repo, &["merge-base", "--is-ancestor", &old_raw, &new_raw]);
    if !ancestor_ok {
        if ancestor_code == Some(1) {
            return refusal_answer(
                &root,
                &ticket,
                &old_raw,
                &new_raw,
                &repo,
                "main-push-not-fast-forward",
                format!("old {old_raw} is not an ancestor of new {new_raw}; main-push keeps history fast-forward only"),
                json!({ "local_main": local_main, "remote_main": remote_before }),
            );
        }
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-git-failed",
            format!("git merge-base --is-ancestor failed: {ancestor_err}"),
            json!({ "local_main": local_main, "remote_main": remote_before }),
        );
    }

    let lease = format!("--force-with-lease=refs/heads/main:{old_raw}");
    let (push_ok, push_code, push_out, push_err) = git(
        &repo,
        &["push", &lease, "origin", "refs/heads/main:refs/heads/main"],
    );
    if !push_ok {
        let remote_after = remote_main(&repo);
        let remote_text = remote_after.as_deref().unwrap_or("").to_string();
        let code = if remote_after.as_deref().map(|sha| sha != old_raw).unwrap_or(false) {
            "main-push-lease-refused"
        } else {
            "main-push-push-failed"
        };
        let detail = if code == "main-push-lease-refused" {
            format!("origin main moved to {remote_text} after the read; exact lease {old_raw} refused the push: {push_err}")
        } else {
            format!("git push with exact lease {old_raw} failed (exit {:?}): {push_err}", push_code)
        };
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            code,
            detail,
            json!({
                "local_main": local_main,
                "remote_main": remote_text,
                "push_exit": push_code,
                "push_stdout": push_out,
                "push_stderr": push_err,
            }),
        );
    }

    let remote_after = match remote_main(&repo) {
        Ok(sha) => sha,
        Err(detail) => {
            return refusal_answer(
                &root,
                &ticket,
                &old_raw,
                &new_raw,
                &repo,
                "main-push-readback-failed",
                format!("push exited 0 but the remote read-back failed: {detail}"),
                json!({
                    "local_main": local_main,
                    "remote_main": "",
                    "push_exit": push_code,
                    "push_stdout": push_out,
                    "push_stderr": push_err,
                }),
            );
        }
    };
    if remote_after != new_raw {
        return refusal_answer(
            &root,
            &ticket,
            &old_raw,
            &new_raw,
            &repo,
            "main-push-readback-failed",
            format!("push exited 0 but origin main reads {remote_after}, not new {new_raw}"),
            json!({
                "local_main": local_main,
                "remote_main": remote_after,
                "push_exit": push_code,
                "push_stdout": push_out,
                "push_stderr": push_err,
            }),
        );
    }

    let commons = note_run(&root, "Buffy", &ticket, &old_raw, &new_raw, "pushed", "");
    let recorded = commons["held"].as_bool() == Some(true);
    json!({
        "held": recorded,
        "route": "main-push",
        "refusal": if recorded { Value::Null } else { json!("main-push-commons-row-failed") },
        "detail": if recorded { Value::Null } else { json!("main pushed, but the commons row could not be queued") },
        "ticket": ticket,
        "old": old_raw,
        "new": new_raw,
        "local_main": local_main,
        "remote_main": remote_after,
        "repo": clean_path(&repo),
        "identity": "buffy",
        "commons": commons,
    })
}
