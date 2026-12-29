//! Buffy's main-push route: push local `main` to `origin/main` with an exact old-sha lease.
//!
//! Only a signed request from Buffy's route key is admitted. The body names the ticket, the remote
//! `old` sha and the local `new` sha. The route reads the local `main` ref and the real remote ref,
//! checks that `old` is an ancestor of `new`, then runs one push with
//! `--force-with-lease=refs/heads/main:<old>`. It never pushes another ref, tag or remote. After a
//! push it reads the remote ref back and reports success only when it equals `new`. Every run that
//! reaches the ref checks queues and flushes one commons row under Buffy.

use ed25519_dalek::{Signature, Verifier, VerifyingKey};
use serde_json::{json, Value};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};

const ROUTE_PATH: &str = "/door/main-push";

fn refused(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "route": "main-push", "refusal": code, "detail": detail.into() })
}

fn git(repo: &Path, args: &[&str]) -> (bool, Option<i32>, String, String) {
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
            done.status.code(),
            String::from_utf8_lossy(&done.stdout).trim().to_string(),
            String::from_utf8_lossy(&done.stderr).trim().to_string(),
        ),
        Err(error) => (false, None, String::new(), format!("git: {error}")),
    }
}

fn clean_path(path: &Path) -> String {
    let text = path.to_string_lossy().replace('\\', "/");
    text.strip_prefix("//?/").unwrap_or(&text).to_string()
}

fn valid_sha(text: &str) -> bool {
    text.len() == 40 && text.chars().all(|c| c.is_ascii_hexdigit())
}

fn read_u32(bytes: &[u8], at: &mut usize) -> Option<u32> {
    if *at + 4 > bytes.len() {
        return None;
    }
    let value = u32::from_be_bytes([bytes[*at], bytes[*at + 1], bytes[*at + 2], bytes[*at + 3]]);
    *at += 4;
    Some(value)
}

fn read_string(bytes: &[u8], at: &mut usize) -> Option<Vec<u8>> {
    let len = read_u32(bytes, at)? as usize;
    if *at + len > bytes.len() {
        return None;
    }
    let value = bytes[*at..*at + len].to_vec();
    *at += len;
    Some(value)
}

fn expected_buffy_key() -> Result<VerifyingKey, String> {
    let root = PathBuf::from(crate::act::office());
    let override_path = std::env::var("BUFFY_MAIN_PUSH_PUBKEY").unwrap_or_default();
    let path = if override_path.trim().is_empty() {
        root.join("route/keys/buffy_route_ed25519.pub")
    } else if Path::new(&override_path).is_absolute() {
        PathBuf::from(&override_path)
    } else {
        root.join(&override_path)
    };
    let text = std::fs::read_to_string(&path).map_err(|error| format!("{}: {error}", path.display()))?;
    let line = text
        .lines()
        .map(str::trim)
        .find(|line| line.starts_with("ssh-ed25519 "))
        .ok_or_else(|| format!("{} holds no ssh-ed25519 line", path.display()))?;
    let encoded = line.split_whitespace().nth(1).ok_or("public key base64 is missing")?;
    let blob = crate::decode_base64(encoded).map_err(|error| format!("public key base64: {error}"))?;
    let mut at = 0usize;
    let kind = read_string(&blob, &mut at).ok_or("public key type missing")?;
    if kind != b"ssh-ed25519" {
        return Err("public key is not ssh-ed25519".to_string());
    }
    let raw = read_string(&blob, &mut at).ok_or("public key bytes missing")?;
    if raw.len() != 32 {
        return Err("public key is not 32 bytes".to_string());
    }
    let mut bytes = [0u8; 32];
    bytes.copy_from_slice(&raw);
    VerifyingKey::from_bytes(&bytes).map_err(|error| format!("public key invalid: {error}"))
}

fn now_seconds() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0)
}

fn nonce_dir(root: &Path) -> PathBuf {
    let override_dir = std::env::var("DEVKIT_MAIN_PUSH_NONCE_DIR").unwrap_or_default();
    if override_dir.trim().is_empty() {
        root.join("route/state/main-push-nonces")
    } else {
        PathBuf::from(override_dir)
    }
}

fn record_nonce(root: &Path, nonce: &str, now: u64) -> Result<(), String> {
    let dir = nonce_dir(root);
    std::fs::create_dir_all(&dir).map_err(|error| format!("main-push-nonce-store-failed: {}: {error}", dir.display()))?;
    if let Ok(entries) = std::fs::read_dir(&dir) {
        for entry in entries.flatten() {
            if let Ok(meta) = entry.metadata() {
                if let Ok(modified) = meta.modified() {
                    let age = modified.duration_since(UNIX_EPOCH).map(|d| now.saturating_sub(d.as_secs())).unwrap_or(0);
                    if age > 900 {
                        let _ = std::fs::remove_file(entry.path());
                    }
                }
            }
        }
    }
    let path = dir.join(nonce);
    match std::fs::OpenOptions::new().write(true).create_new(true).open(&path) {
        Ok(mut file) => {
            let _ = write!(file, "{now}");
            Ok(())
        }
        Err(error) if error.kind() == std::io::ErrorKind::AlreadyExists => {
            Err("main-push-nonce-replayed: this nonce was already used".to_string())
        }
        Err(error) => Err(format!("main-push-nonce-store-failed: {}: {error}", path.display())),
    }
}

fn ticket_file(root: &Path, ticket: &str) -> Option<PathBuf> {
    let id = crate::ratchet::ticket_id(ticket);
    if id.is_empty() {
        return None;
    }
    for relative in [format!("tickets/{id}.md"), format!("tickets/archive/{id}.md")] {
        let path = root.join(&relative);
        if path.is_file() {
            return Some(path);
        }
    }
    None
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
    let doc: Value = match serde_json::from_str(document) {
        Ok(value) => value,
        Err(error) => return refused("main-push-request-malformed", format!("signed request is not JSON: {error}")),
    };
    let method = doc.get("method").and_then(Value::as_str).unwrap_or("");
    let path = doc.get("path").and_then(Value::as_str).unwrap_or("");
    let query = doc.get("query").and_then(Value::as_str).unwrap_or("");
    if method != "POST" {
        return refused("main-push-request-method-refused", "a main-push request must be POST");
    }
    if path != ROUTE_PATH || !query.is_empty() {
        return refused("main-push-request-path-refused", "a main-push request must name /door/main-push with no query");
    }
    let body = match doc.get("body").and_then(Value::as_str) {
        Some(body) => body,
        None => return refused("main-push-request-malformed", "signed request has no body text"),
    };
    let time_text = match doc.get("time") {
        Some(Value::String(text)) => text.clone(),
        Some(Value::Number(number)) => number.to_string(),
        _ => String::new(),
    };
    let sent_time: u64 = match time_text.parse() {
        Ok(value) => value,
        Err(_) => return refused("main-push-time-invalid", "time must be unix seconds"),
    };
    let now = now_seconds();
    if now.abs_diff(sent_time) > 300 {
        return refused("main-push-request-stale", format!("request time is outside 300 seconds: now {now}, sent {sent_time}"));
    }
    let nonce = doc.get("nonce").and_then(Value::as_str).unwrap_or("");
    if nonce.len() < 16 || nonce.len() > 128 || !nonce.chars().all(|c| c.is_ascii_hexdigit() || c == '-') {
        return refused("main-push-nonce-invalid", "nonce must be 16 to 128 hex or hyphen characters");
    }
    let signature_text = doc.get("signature").and_then(Value::as_str).unwrap_or("");
    let signature_bytes = match crate::decode_base64(signature_text) {
        Ok(bytes) => bytes,
        Err(_) => return refused("main-push-signature-invalid", "signature is not base64"),
    };
    let signature = match Signature::from_slice(&signature_bytes) {
        Ok(signature) => signature,
        Err(_) => return refused("main-push-signature-invalid", "signature is not 64 bytes"),
    };
    let expected = match expected_buffy_key() {
        Ok(key) => key,
        Err(detail) => return refused("main-push-buffy-key-unreadable", detail),
    };
    let canonical = format!("{method}\n{path}\n{query}\n{body}");
    if expected.verify(canonical.as_bytes(), &signature).is_err() {
        return refused("main-push-signature-invalid", "the Ed25519 signature does not verify over method, path, query and body");
    }
    if let Err(code) = record_nonce(&root, nonce, now) {
        let (name, detail) = code.split_once(": ").unwrap_or((code.as_str(), "nonce store failed"));
        return refused(name, detail);
    }
    let parsed: Value = match serde_json::from_str(body) {
        Ok(value) => value,
        Err(error) => return refused("main-push-request-malformed", format!("body is not JSON: {error}")),
    };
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
