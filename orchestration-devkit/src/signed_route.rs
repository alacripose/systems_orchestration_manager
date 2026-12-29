//! Shared signed-request checks for Buffy's route verbs: `main-merge`, `main-push` and `account-file`.
//!
//! Each route keeps its own body rules and answer shape. This module owns the repeated parts: the
//! pinned Ed25519 route key at `route/keys/buffy_route_ed25519.pub`, the 300-second window, the
//! one-use nonce file under `route/state/`, the canonical signature over method, path, query and
//! body, and small Git and ticket helpers.
use ed25519_dalek::{Signature, Verifier, VerifyingKey};
use serde_json::Value;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};

pub struct AuthOptions<'a> {
    pub route_path: &'a str,
    pub prefix: &'a str,
    pub pubkey_env: &'a str,
    pub nonce_dir_env: &'a str,
    pub nonce_dir_default: &'a str,
    pub nonce_replay_code: &'a str,
    pub require_empty_query: bool,
}

pub struct SignedBody {
    pub parsed: Value,
}

pub struct AuthError {
    pub code: String,
    pub detail: String,
}

impl AuthError {
    pub fn new(code: impl Into<String>, detail: impl Into<String>) -> Self {
        AuthError { code: code.into(), detail: detail.into() }
    }
}

pub fn read_u32(bytes: &[u8], at: &mut usize) -> Option<u32> {
    if *at + 4 > bytes.len() {
        return None;
    }
    let value = u32::from_be_bytes([bytes[*at], bytes[*at + 1], bytes[*at + 2], bytes[*at + 3]]);
    *at += 4;
    Some(value)
}

pub fn read_string(bytes: &[u8], at: &mut usize) -> Option<Vec<u8>> {
    let len = read_u32(bytes, at)? as usize;
    if *at + len > bytes.len() {
        return None;
    }
    let value = bytes[*at..*at + len].to_vec();
    *at += len;
    Some(value)
}

pub fn expected_buffy_key(env_override: &str) -> Result<VerifyingKey, String> {
    let root = PathBuf::from(crate::act::office());
    let override_path = std::env::var(env_override).unwrap_or_default();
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

pub fn now_seconds() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0)
}

fn nonce_dir(root: &Path, override_env: &str, default_dir: &str) -> PathBuf {
    let override_dir = std::env::var(override_env).unwrap_or_default();
    if override_dir.trim().is_empty() {
        root.join(default_dir)
    } else {
        PathBuf::from(override_dir)
    }
}

fn record_nonce(
    root: &Path,
    nonce: &str,
    now: u64,
    override_env: &str,
    default_dir: &str,
    replay_code: &str,
    prefix: &str,
) -> Result<(), AuthError> {
    let dir = nonce_dir(root, override_env, default_dir);
    std::fs::create_dir_all(&dir).map_err(|error| {
        AuthError::new(
            format!("{prefix}-nonce-store-failed"),
            format!("{}: {error}", dir.display()),
        )
    })?;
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
            Err(AuthError::new(replay_code, "this nonce was already used"))
        }
        Err(error) => Err(AuthError::new(
            format!("{prefix}-nonce-store-failed"),
            format!("{}: {error}", path.display()),
        )),
    }
}

pub fn authenticate(document: &str, opts: &AuthOptions) -> Result<SignedBody, AuthError> {
    let root = PathBuf::from(crate::act::office());
    let prefix = opts.prefix;
    let doc: Value = serde_json::from_str(document).map_err(|error| {
        AuthError::new(
            format!("{prefix}-request-malformed"),
            format!("signed request is not JSON: {error}"),
        )
    })?;
    let method = doc.get("method").and_then(Value::as_str).unwrap_or("");
    let path = doc.get("path").and_then(Value::as_str).unwrap_or("");
    let query = doc.get("query").and_then(Value::as_str).unwrap_or("");
    if method != "POST" {
        return Err(AuthError::new(
            format!("{prefix}-request-method-refused"),
            format!("a {prefix} request must be POST"),
        ));
    }
    if path != opts.route_path || (opts.require_empty_query && !query.is_empty()) {
        let detail = if opts.require_empty_query {
            format!("a {prefix} request must name {} with no query", opts.route_path)
        } else {
            format!("a {prefix} request must name {}", opts.route_path)
        };
        return Err(AuthError::new(format!("{prefix}-request-path-refused"), detail));
    }
    let body = match doc.get("body").and_then(Value::as_str) {
        Some(body) => body,
        None => {
            return Err(AuthError::new(
                format!("{prefix}-request-malformed"),
                "signed request has no body text",
            ))
        }
    };
    let time_text = match doc.get("time") {
        Some(Value::String(text)) => text.clone(),
        Some(Value::Number(number)) => number.to_string(),
        _ => String::new(),
    };
    let sent_time: u64 = match time_text.parse() {
        Ok(value) => value,
        Err(_) => {
            return Err(AuthError::new(
                format!("{prefix}-time-invalid"),
                "time must be unix seconds",
            ))
        }
    };
    let now = now_seconds();
    if now.abs_diff(sent_time) > 300 {
        return Err(AuthError::new(
            format!("{prefix}-request-stale"),
            format!("request time is outside 300 seconds: now {now}, sent {sent_time}"),
        ));
    }
    let nonce = doc.get("nonce").and_then(Value::as_str).unwrap_or("");
    if nonce.len() < 16 || nonce.len() > 128 || !nonce.chars().all(|c| c.is_ascii_hexdigit() || c == '-') {
        return Err(AuthError::new(
            format!("{prefix}-nonce-invalid"),
            "nonce must be 16 to 128 hex or hyphen characters",
        ));
    }
    let signature_text = doc.get("signature").and_then(Value::as_str).unwrap_or("");
    let signature_bytes = match crate::decode_base64(signature_text) {
        Ok(bytes) => bytes,
        Err(_) => {
            return Err(AuthError::new(
                format!("{prefix}-signature-invalid"),
                "signature is not base64",
            ))
        }
    };
    let signature = match Signature::from_slice(&signature_bytes) {
        Ok(signature) => signature,
        Err(_) => {
            return Err(AuthError::new(
                format!("{prefix}-signature-invalid"),
                "signature is not 64 bytes",
            ))
        }
    };
    let expected = expected_buffy_key(opts.pubkey_env).map_err(|detail| {
        AuthError::new(format!("{prefix}-buffy-key-unreadable"), detail)
    })?;
    let canonical = format!("{method}\n{path}\n{query}\n{body}");
    if expected.verify(canonical.as_bytes(), &signature).is_err() {
        return Err(AuthError::new(
            format!("{prefix}-signature-invalid"),
            "the Ed25519 signature does not verify over method, path, query and body",
        ));
    }
    record_nonce(
        &root,
        nonce,
        now,
        opts.nonce_dir_env,
        opts.nonce_dir_default,
        opts.nonce_replay_code,
        prefix,
    )?;
    let parsed: Value = serde_json::from_str(body).map_err(|error| {
        AuthError::new(
            format!("{prefix}-request-malformed"),
            format!("body is not JSON: {error}"),
        )
    })?;
    Ok(SignedBody { parsed })
}

pub fn git(repo: &Path, args: &[&str]) -> (bool, Option<i32>, String, String) {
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

pub fn clean_path(path: &Path) -> String {
    let text = path.to_string_lossy().replace('\\', "/");
    text.strip_prefix("//?/").unwrap_or(&text).to_string()
}

pub fn ticket_file(root: &Path, ticket: &str) -> Option<PathBuf> {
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
