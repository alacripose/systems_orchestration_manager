//! Buffy's signed account-file route: place one private commons account file in the office.
//!
//! Only a signed request from Buffy's route key is admitted. The body names one relative path under
//! `private/commons/` ending in `.json`, the file's sha256, and the bytes in base64. The route refuses
//! paths outside that folder, paths with `..` or a leading slash, paths tracked in Git, a digest that
//! does not match, and files that cannot be written owner-only. A written file stays untracked, gets
//! owner-only permissions, and one commons row is queued under Buffy and flushed once.

use ring::digest;
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use std::process::Command;

use crate::signed_route::{authenticate, clean_path, git, ticket_file, AuthError, AuthOptions};

const ROUTE_PATH: &str = "/door/account-file";
const PREFIX: &str = "account-file";
const MAX_ACCOUNT_BYTES: usize = 1024 * 1024;

fn refused(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "route": "account-file", "refusal": code, "detail": detail.into() })
}

fn auth_refusal(error: AuthError) -> Value {
    refused(&error.code, error.detail)
}

fn valid_account_path(path: &str) -> bool {
    if path.is_empty()
        || path.starts_with('/')
        || path.starts_with('\\')
        || path.contains('\\')
        || path.contains("..")
        || path.chars().any(|c| c.is_control())
    {
        return false;
    }
    let rest = match path.strip_prefix("private/commons/") {
        Some(rest) => rest,
        None => return false,
    };
    if rest.is_empty() || !rest.ends_with(".json") || rest == ".json" {
        return false;
    }
    rest.split('/').all(|part| {
        !part.is_empty()
            && part != "."
            && part != ".."
            && !part.starts_with('.')
            && part.chars().all(|c| c.is_ascii_alphanumeric() || matches!(c, '-' | '_' | '.'))
    })
}

fn path_has_symlink(root: &Path, path: &str) -> bool {
    let mut current = root.to_path_buf();
    for component in path.split('/') {
        current.push(component);
        if let Ok(meta) = std::fs::symlink_metadata(&current) {
            if meta.file_type().is_symlink() {
                return true;
            }
        }
    }
    false
}

fn sha256_hex(bytes: &[u8]) -> String {
    let digest = digest::digest(&digest::SHA256, bytes);
    digest.as_ref().iter().map(|byte| format!("{byte:02x}")).collect()
}

fn valid_sha256(text: &str) -> bool {
    text.len() == 64 && text.chars().all(|c| c.is_ascii_hexdigit())
}

fn tracked_in_git(root: &Path, path: &str) -> Result<bool, String> {
    let (ok, code, out, err) = git(root, &["ls-files", "--", path]);
    if !ok {
        return Err(format!("git ls-files failed (exit {code:?}): {err}"));
    }
    Ok(!out.trim().is_empty())
}

fn set_owner_only(path: &Path) -> Result<Value, String> {
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let mut permissions = std::fs::metadata(path)
            .map_err(|error| format!("metadata {}: {error}", path.display()))?
            .permissions();
        permissions.set_mode(0o600);
        std::fs::set_permissions(path, permissions)
            .map_err(|error| format!("chmod 0600 {}: {error}", path.display()))?;
        return Ok(json!({ "owner_only": true, "mode": "0600" }));
    }
    #[cfg(windows)]
    {
        let user = Command::new("whoami")
            .output()
            .map_err(|error| format!("whoami: {error}"))?;
        if !user.status.success() {
            return Err(format!("whoami failed: {}", String::from_utf8_lossy(&user.stderr).trim()));
        }
        let owner = String::from_utf8_lossy(&user.stdout).trim().to_string();
        if owner.is_empty() {
            return Err("whoami answered no user".to_string());
        }
        let target = path.to_string_lossy().to_string();
        let grant = format!("{owner}:F");
        let applied = Command::new("icacls")
            .args([&target, "/inheritance:r", "/grant:r", &grant])
            .output()
            .map_err(|error| format!("icacls: {error}"))?;
        if !applied.status.success() {
            return Err(format!(
                "icacls failed (exit {:?}): {}",
                applied.status.code(),
                String::from_utf8_lossy(&applied.stderr).trim()
            ));
        }
        let readback = Command::new("icacls")
            .arg(&target)
            .output()
            .map_err(|error| format!("icacls read-back: {error}"))?;
        if !readback.status.success() {
            return Err(format!(
                "icacls read-back failed (exit {:?}): {}",
                readback.status.code(),
                String::from_utf8_lossy(&readback.stderr).trim()
            ));
        }
        let acl = String::from_utf8_lossy(&readback.stdout).to_string();
        let aces: Vec<&str> = acl
            .lines()
            .map(str::trim)
            .filter(|line| line.contains(":(") && !line.starts_with("Successfully"))
            .collect();
        let expected = format!("{}:(f)", owner.to_ascii_lowercase());
        let owner_only = aces.len() == 1 && aces[0].to_ascii_lowercase().contains(&expected);
        if !owner_only {
            return Err(format!("owner-only ACL read-back did not hold: {}", acl.trim()));
        }
        return Ok(json!({ "owner_only": true, "mode": "windows-acl", "owner": owner, "acl": aces[0] }));
    }
    #[cfg(not(any(unix, windows)))]
    {
        let _ = path;
        Err("owner-only permissions are not implemented on this platform".to_string())
    }
}

fn note_run(
    root: &Path,
    actor: &str,
    ticket: &str,
    path: &str,
    sha256: &str,
    result: &str,
    refusal_code: &str,
) -> Value {
    let time = crate::utc_now_iso();
    let refusal = if refusal_code.trim().is_empty() { "none" } else { refusal_code.trim() };
    let act = format!(
        "account-file result {result} refusal {refusal} ticket {ticket} path {path} sha256 {sha256} at {time}"
    );
    let state_override = std::env::var("DEVKIT_OUTBOX_STATE").unwrap_or_default();
    let account_override = std::env::var("DEVKIT_OUTBOX_ACCOUNT").unwrap_or_default();
    let row_id = crate::outbox::new_row_id("accountfile");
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
    path: &str,
    sha256: &str,
    code: &str,
    detail: impl Into<String>,
    extra: Value,
) -> Value {
    let commons = note_run(root, "Buffy", ticket, path, sha256, "refused", code);
    let mut answer = json!({
        "held": false,
        "route": "account-file",
        "refusal": code,
        "detail": detail.into(),
        "ticket": ticket,
        "path": path,
        "sha256": sha256,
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

/// Run one signed account-file request. Signature, time and nonce checks run before any path or Git read.
pub fn run_signed(document: &str) -> Value {
    let root = PathBuf::from(crate::act::office());
    let auth = match authenticate(
        document,
        &AuthOptions {
            route_path: ROUTE_PATH,
            prefix: PREFIX,
            pubkey_env: "BUFFY_ACCOUNT_FILE_PUBKEY",
            nonce_dir_env: "DEVKIT_ACCOUNT_FILE_NONCE_DIR",
            nonce_dir_default: "route/state/account-file-nonces",
            nonce_replay_code: "account-file-nonce-used",
            require_empty_query: true,
        },
    ) {
        Ok(auth) => auth,
        Err(error) => return auth_refusal(error),
    };
    let parsed = auth.parsed;
    let op = parsed.get("op").and_then(Value::as_str).unwrap_or("");
    if op != "account-file" {
        return refused("account-file-op-refused", "body op must be account-file");
    }
    let ticket = parsed.get("ticket").and_then(Value::as_str).unwrap_or("").trim().to_string();
    if ticket.is_empty() {
        return refused("act-not-ticketed", "an account file write is an act and needs a ticket");
    }
    let path = parsed.get("path").and_then(Value::as_str).unwrap_or("").to_string();
    let sha256 = parsed.get("sha256").and_then(Value::as_str).unwrap_or("").trim().to_ascii_lowercase();
    let content_text = parsed.get("content_base64").and_then(Value::as_str).unwrap_or("");

    if ticket_file(&root, &ticket).is_none() {
        let id = crate::ratchet::ticket_id(&ticket);
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-ticket-absent",
            format!("ticket {id} has no file at tickets/{id}.md or tickets/archive/{id}.md; an account file write needs its ticket file"),
            json!({}),
        );
    }
    if !valid_account_path(&path) {
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-path-refused",
            "path must be one relative path under private/commons/ ending in .json, with no .., backslash or leading slash",
            json!({}),
        );
    }
    if !valid_sha256(&sha256) {
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-sha256-invalid",
            "body sha256 must be 64 hex characters",
            json!({}),
        );
    }
    let bytes = match crate::decode_base64(content_text) {
        Ok(bytes) => bytes,
        Err(error) => {
            return refusal_answer(
                &root,
                &ticket,
                &path,
                &sha256,
                "account-file-content-invalid",
                format!("body content_base64 is not base64: {error}"),
                json!({}),
            )
        }
    };
    if bytes.len() > MAX_ACCOUNT_BYTES {
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-content-too-large",
            format!("account file is {} bytes; the limit is {MAX_ACCOUNT_BYTES}", bytes.len()),
            json!({ "bytes": bytes.len() }),
        );
    }
    let observed = sha256_hex(&bytes);
    if observed != sha256 {
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-sha256-mismatch",
            format!("body sha256 {sha256} does not match the content sha256 {observed}"),
            json!({ "observed_sha256": observed, "bytes": bytes.len() }),
        );
    }
    if path_has_symlink(&root, &path) {
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-path-refused",
            "path or one of its parents is a symbolic link",
            json!({}),
        );
    }
    match tracked_in_git(&root, &path) {
        Ok(true) => {
            return refusal_answer(
                &root,
                &ticket,
                &path,
                &sha256,
                "account-file-tracked-refused",
                format!("{path} is tracked in Git; an account file must be written untracked"),
                json!({ "tracked": true }),
            )
        }
        Err(detail) => {
            return refusal_answer(
                &root,
                &ticket,
                &path,
                &sha256,
                "account-file-git-failed",
                detail,
                json!({}),
            )
        }
        Ok(false) => {}
    }

    let target = root.join(&path);
    if let Some(parent) = target.parent() {
        if let Err(error) = std::fs::create_dir_all(parent) {
            return refusal_answer(
                &root,
                &ticket,
                &path,
                &sha256,
                "account-file-write-failed",
                format!("{}: {error}", parent.display()),
                json!({}),
            );
        }
    }
    if let Err(error) = std::fs::write(&target, &bytes) {
        return refusal_answer(
            &root,
            &ticket,
            &path,
            &sha256,
            "account-file-write-failed",
            format!("{}: {error}", target.display()),
            json!({ "bytes": bytes.len() }),
        );
    }
    let permissions = match set_owner_only(&target) {
        Ok(permissions) => permissions,
        Err(detail) => {
            let _ = std::fs::remove_file(&target);
            return refusal_answer(
                &root,
                &ticket,
                &path,
                &sha256,
                "account-file-permissions-failed",
                detail,
                json!({}),
            );
        }
    };
    let commons = note_run(&root, "Buffy", &ticket, &path, &observed, "wrote", "");
    let recorded = commons["held"].as_bool() == Some(true);
    json!({
        "held": recorded,
        "route": "account-file",
        "refusal": if recorded { Value::Null } else { json!("account-file-commons-row-failed") },
        "detail": if recorded { Value::Null } else { json!("account file written, but the commons row could not be queued") },
        "ticket": ticket,
        "path": path,
        "absolute_path": clean_path(&target),
        "sha256": observed,
        "bytes": bytes.len(),
        "untracked": true,
        "permissions": permissions,
        "identity": "buffy",
        "commons": commons,
    })
}
