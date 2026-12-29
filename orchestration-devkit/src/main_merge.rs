//! Buffy's main-merge route: promote one named branch into local `main`, fast-forward only.
//!
//! Only the `buffy` identity with Buffy's route key may call this route. Every other identity
//! receives the door's existing refusal, `merge-would-touch-main`, with the same rule in the same
//! voice. The route never invokes a real merge: `main` must be an ancestor of the named branch,
//! and the branch tip replaces the `main` ref with a three-argument compare-and-swap guard. A
//! branch that cannot fast-forward stops the route with `main-merge-not-fast-forward`.
//!
//! Before the ref moves, the route refuses if a ticket file is missing, if any worktree holds
//! `main`, or if the repository is mid-merge: a `MERGE_HEAD`, an unmerged index or a rebase in
//! progress. A worktree that holds unrelated uncommitted or untracked files is allowed because
//! this route only moves a ref and never writes a working tree. Every run queues one commons row
//! under the acting identity with the refusal code, ticket, branch, old and new `main` heads and
//! the time, then flushes that row in the same run.

use ed25519_dalek::{Signature, SigningKey, Verifier, VerifyingKey};
use serde_json::{json, Value};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};

pub struct Request {
    pub repo: String,
    pub branch: String,
    pub ticket: String,
    pub identity: String,
    pub key: String,
    pub preverified: bool,
}

fn refused(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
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

fn valid_branch(branch: &str) -> bool {
    if branch.is_empty()
        || branch.starts_with('-')
        || branch.contains("..")
        || branch.ends_with('/')
        || branch.ends_with(".lock")
    {
        return false;
    }
    !branch
        .chars()
        .any(|c| c.is_whitespace() || matches!(c, '~' | '^' | ':' | '?' | '*' | '[' | '\\'))
}

fn hex32(text: &str) -> Option<[u8; 32]> {
    if text.len() != 64 || !text.chars().all(|c| c.is_ascii_hexdigit()) {
        return None;
    }
    let mut bytes = [0u8; 32];
    for (index, slot) in bytes.iter_mut().enumerate() {
        *slot = u8::from_str_radix(&text[index * 2..index * 2 + 2], 16).ok()?;
    }
    Some(bytes)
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

fn signing_key_from_file(path: &Path) -> Result<SigningKey, String> {
    let bytes = std::fs::read(path).map_err(|error| format!("{}: {error}", path.display()))?;
    let text = String::from_utf8_lossy(&bytes).to_string();
    let trimmed = text.trim();
    if let Some(seed) = hex32(&trimmed.chars().filter(|c| !c.is_whitespace()).collect::<String>()) {
        return Ok(SigningKey::from_bytes(&seed));
    }
    if bytes.len() == 32 {
        let mut seed = [0u8; 32];
        seed.copy_from_slice(&bytes);
        return Ok(SigningKey::from_bytes(&seed));
    }
    if trimmed.contains("BEGIN PRIVATE KEY") {
        let body: String = trimmed
            .lines()
            .filter(|line| !line.starts_with("-----"))
            .collect::<Vec<_>>()
            .join("");
        let der = crate::decode_base64(&body).map_err(|error| format!("private key PEM: {error}"))?;
        let prefix: [u8; 16] = [
            0x30, 0x2e, 0x02, 0x01, 0x00, 0x30, 0x05, 0x06, 0x03, 0x2b, 0x65, 0x70, 0x04, 0x22,
            0x04, 0x20,
        ];
        if der.len() == 48 && der[..16] == prefix {
            let mut seed = [0u8; 32];
            seed.copy_from_slice(&der[16..48]);
            return Ok(SigningKey::from_bytes(&seed));
        }
        return Err("private key PEM is not an Ed25519 PKCS#8 key".to_string());
    }
    if trimmed.contains("BEGIN OPENSSH PRIVATE KEY") {
        let body: String = trimmed
            .lines()
            .filter(|line| !line.starts_with("-----"))
            .collect::<Vec<_>>()
            .join("");
        let blob = crate::decode_base64(&body).map_err(|error| format!("OpenSSH key: {error}"))?;
        let magic = b"openssh-key-v1\0";
        if !blob.starts_with(magic) {
            return Err("OpenSSH key magic is missing".to_string());
        }
        let mut at = magic.len();
        let cipher = read_string(&blob, &mut at).ok_or("OpenSSH cipher missing")?;
        let kdf = read_string(&blob, &mut at).ok_or("OpenSSH kdf missing")?;
        let _kdf_options = read_string(&blob, &mut at).ok_or("OpenSSH kdf options missing")?;
        if cipher != b"none" || kdf != b"none" {
            return Err("OpenSSH key is encrypted; use an unencrypted key".to_string());
        }
        let _count = read_u32(&blob, &mut at).ok_or("OpenSSH key count missing")?;
        let _public = read_string(&blob, &mut at).ok_or("OpenSSH public key missing")?;
        let private = read_string(&blob, &mut at).ok_or("OpenSSH private key missing")?;
        let mut inside = 0usize;
        let check_one = read_u32(&private, &mut inside).ok_or("OpenSSH checkint missing")?;
        let check_two = read_u32(&private, &mut inside).ok_or("OpenSSH checkint missing")?;
        if check_one != check_two {
            return Err("OpenSSH checkint mismatch".to_string());
        }
        let key_type = read_string(&private, &mut inside).ok_or("OpenSSH key type missing")?;
        if key_type != b"ssh-ed25519" {
            return Err("OpenSSH key is not Ed25519".to_string());
        }
        let _public = read_string(&private, &mut inside).ok_or("OpenSSH public key missing")?;
        let secret = read_string(&private, &mut inside).ok_or("OpenSSH secret missing")?;
        if secret.len() != 64 {
            return Err("OpenSSH Ed25519 secret is not 64 bytes".to_string());
        }
        let mut seed = [0u8; 32];
        seed.copy_from_slice(&secret[..32]);
        return Ok(SigningKey::from_bytes(&seed));
    }
    Err("key is not a 64-hex seed, a PKCS#8 PEM key or an unencrypted OpenSSH private key".to_string())
}

fn expected_buffy_key() -> Result<VerifyingKey, String> {
    let root = PathBuf::from(crate::act::office());
    let override_path = std::env::var("BUFFY_MAIN_MERGE_PUBKEY").unwrap_or_default();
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
    let override_dir = std::env::var("DEVKIT_MAIN_MERGE_NONCE_DIR").unwrap_or_default();
    if override_dir.trim().is_empty() {
        root.join("route/state/main-merge-nonces")
    } else {
        PathBuf::from(override_dir)
    }
}

fn record_nonce(root: &Path, nonce: &str, now: u64) -> Result<(), String> {
    let dir = nonce_dir(root);
    std::fs::create_dir_all(&dir).map_err(|error| format!("main-merge-nonce-store-failed: {}: {error}", dir.display()))?;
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
            Err("main-merge-nonce-replayed: this nonce was already used".to_string())
        }
        Err(error) => Err(format!("main-merge-nonce-store-failed: {}: {error}", path.display())),
    }
}

fn git_path(worktree: &Path, name: &str) -> Option<PathBuf> {
    let (ok, _, out, _) = git(worktree, &["rev-parse", "--git-path", name]);
    if !ok || out.trim().is_empty() {
        return None;
    }
    let candidate = PathBuf::from(out.trim());
    Some(if candidate.is_absolute() { candidate } else { worktree.join(candidate) })
}

/// Return the named mid-merge refusal for the repository, if any worktree carries one.
/// Dirty files alone are not a reason: this route moves a ref and never writes a working tree.
fn mid_merge_state(repo: &Path) -> Result<Option<(&'static str, &'static str, String)>, String> {
    let (ok, _, out, err) = git(repo, &["worktree", "list", "--porcelain"]);
    if !ok {
        return Err(err);
    }
    let mut worktrees: Vec<PathBuf> = out
        .lines()
        .filter_map(|line| line.strip_prefix("worktree ").map(|rest| PathBuf::from(rest.trim())))
        .collect();
    if worktrees.is_empty() {
        worktrees.push(repo.to_path_buf());
    }
    for worktree in worktrees {
        if !worktree.exists() {
            continue;
        }
        let rebase = ["rebase-merge", "rebase-apply"]
            .iter()
            .any(|name| git_path(&worktree, name).map(|path| path.exists()).unwrap_or(false));
        if rebase {
            return Ok(Some((
                "main-merge-rebase-in-progress",
                "rebase in progress",
                clean_path(&worktree),
            )));
        }
        if git_path(&worktree, "MERGE_HEAD").map(|path| path.exists()).unwrap_or(false) {
            return Ok(Some((
                "main-merge-merge-head-present",
                "MERGE_HEAD",
                clean_path(&worktree),
            )));
        }
        let (ls_ok, _, ls_out, _) = git(&worktree, &["ls-files", "--unmerged"]);
        if ls_ok && !ls_out.trim().is_empty() {
            return Ok(Some((
                "main-merge-unmerged-index",
                "an unmerged index",
                clean_path(&worktree),
            )));
        }
    }
    Ok(None)
}

fn actor_name(identity: &str) -> String {
    let clean = identity.trim();
    if clean.eq_ignore_ascii_case("buffy") {
        return "Buffy".to_string();
    }
    let mut chars = clean.chars();
    match chars.next() {
        Some(first) if clean.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') => {
            format!("{}{}", first.to_uppercase(), chars.as_str())
        }
        _ => "unknown".to_string(),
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

fn main_worktree(repo: &Path) -> Result<Option<PathBuf>, String> {
    let (ok, _, out, err) = git(repo, &["worktree", "list", "--porcelain"]);
    if !ok {
        return Err(err);
    }
    let mut blocks: Vec<(String, String)> = Vec::new();
    let mut path = String::new();
    let mut branch = String::new();
    for line in out.lines() {
        if let Some(rest) = line.strip_prefix("worktree ") {
            if !path.is_empty() {
                blocks.push((path.clone(), branch.clone()));
            }
            path = rest.trim().to_string();
            branch.clear();
        } else if let Some(rest) = line.strip_prefix("branch ") {
            branch = rest.trim().to_string();
        }
    }
    if !path.is_empty() {
        blocks.push((path, branch));
    }
    for (worktree, held) in blocks {
        if held == "refs/heads/main" {
            return Ok(Some(PathBuf::from(worktree)));
        }
    }
    Ok(None)
}

fn checkout_state(worktree: &Path) -> (bool, Option<String>) {
    let (_, _, status, _) = git(worktree, &["status", "--porcelain"]);
    let dirty = !status.trim().is_empty();
    for operation in [
        "MERGE_HEAD",
        "rebase-merge",
        "rebase-apply",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
    ] {
        let (ok, _, path, _) = git(worktree, &["rev-parse", "--git-path", operation]);
        if !ok || path.trim().is_empty() {
            continue;
        }
        let candidate = PathBuf::from(path.trim());
        let full = if candidate.is_absolute() {
            candidate
        } else {
            worktree.join(candidate)
        };
        if full.exists() {
            return (dirty, Some(operation.to_string()));
        }
    }
    (dirty, None)
}

fn note_run(
    root: &Path,
    actor: &str,
    branch: &str,
    ticket: &str,
    old_main: &str,
    new_main: &str,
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
        "main-merge result {result} refusal {refusal} ticket {ticket} branch {branch} old {old_main} new {new_main} at {time}"
    );
    let state_override = std::env::var("DEVKIT_OUTBOX_STATE").unwrap_or_default();
    let account_override = std::env::var("DEVKIT_OUTBOX_ACCOUNT").unwrap_or_default();
    let row_id = crate::outbox::new_row_id("mainmerge");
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
    actor: &str,
    branch: &str,
    ticket: &str,
    old_main: &str,
    new_main: &str,
    code: &str,
    detail: impl Into<String>,
    extra: Value,
) -> Value {
    let commons = note_run(root, actor, branch, ticket, old_main, new_main, "refused", code);
    let mut answer = json!({
        "held": false,
        "refusal": code,
        "detail": detail.into(),
        "branch": branch,
        "ticket": ticket,
        "old_main": old_main,
        "new_main": new_main,
        "commons": commons,
    });
    if let (Some(target), Value::Object(more)) = (answer.as_object_mut(), extra) {
        for (key, value) in more {
            target.insert(key, value);
        }
    }
    answer
}

/// Best-effort read of the unchanged `main` head for a refusal row. It never mutates and returns
/// empty heads when the repository cannot be read.
fn peek_main(root: &Path, repo_arg: &str) -> (String, String) {
    let named = PathBuf::from(repo_arg.trim());
    let candidate = if repo_arg.trim().is_empty() {
        root.to_path_buf()
    } else if named.is_absolute() {
        named
    } else {
        root.join(named)
    };
    let repo = match std::fs::canonicalize(&candidate) {
        Ok(path) => PathBuf::from(clean_path(&path)),
        Err(_) => return (String::new(), String::new()),
    };
    let root_canon = std::fs::canonicalize(root).unwrap_or_else(|_| root.to_path_buf());
    if !clean_path(&repo).to_lowercase().starts_with(&clean_path(&root_canon).to_lowercase()) {
        return (String::new(), String::new());
    }
    let (ok, _, out, _) = git(&repo, &["rev-parse", "--verify", "--quiet", "refs/heads/main"]);
    let head = if ok { out.lines().next().unwrap_or("").trim().to_string() } else { String::new() };
    (head.clone(), head)
}

pub fn run_signed(document: &str) -> Value {
    let root = PathBuf::from(crate::act::office());
    let doc: Value = match serde_json::from_str(document) {
        Ok(value) => value,
        Err(error) => return refused("main-merge-request-malformed", format!("signed request is not JSON: {error}")),
    };
    let method = doc.get("method").and_then(Value::as_str).unwrap_or("");
    let path = doc.get("path").and_then(Value::as_str).unwrap_or("");
    let query = doc.get("query").and_then(Value::as_str).unwrap_or("");
    if method != "POST" {
        return refused("main-merge-request-method-refused", "a main-merge request must be POST");
    }
    if path != "/door/main-merge" {
        return refused("main-merge-request-path-refused", "a main-merge request must name /door/main-merge");
    }
    let body = match doc.get("body").and_then(Value::as_str) {
        Some(body) => body,
        None => return refused("main-merge-request-malformed", "signed request has no body text"),
    };
    let time_text = match doc.get("time") {
        Some(Value::String(text)) => text.clone(),
        Some(Value::Number(number)) => number.to_string(),
        _ => String::new(),
    };
    let sent_time: u64 = match time_text.parse() {
        Ok(value) => value,
        Err(_) => return refused("main-merge-time-invalid", "time must be unix seconds"),
    };
    let now = now_seconds();
    if now.abs_diff(sent_time) > 300 {
        return refused("main-merge-request-stale", format!("request time is outside 300 seconds: now {now}, sent {sent_time}"));
    }
    let nonce = doc.get("nonce").and_then(Value::as_str).unwrap_or("");
    if nonce.len() < 16 || nonce.len() > 128 || !nonce.chars().all(|c| c.is_ascii_hexdigit() || c == '-') {
        return refused("main-merge-nonce-invalid", "nonce must be 16 to 128 hex or hyphen characters");
    }
    let signature_text = doc.get("signature").and_then(Value::as_str).unwrap_or("");
    let signature_bytes = match crate::decode_base64(signature_text) {
        Ok(bytes) => bytes,
        Err(_) => return refused("main-merge-signature-invalid", "signature is not base64"),
    };
    let signature = match Signature::from_slice(&signature_bytes) {
        Ok(signature) => signature,
        Err(_) => return refused("main-merge-signature-invalid", "signature is not 64 bytes"),
    };
    let expected = match expected_buffy_key() {
        Ok(key) => key,
        Err(detail) => return refused("main-merge-buffy-key-unreadable", detail),
    };
    let canonical = format!("{method}\n{path}\n{query}\n{body}");
    if expected.verify(canonical.as_bytes(), &signature).is_err() {
        return refused("main-merge-signature-invalid", "the Ed25519 signature does not verify over method, path, query and body");
    }
    if let Err(code) = record_nonce(&root, nonce, now) {
        let (name, detail) = code.split_once(": ").unwrap_or((code.as_str(), "nonce store failed"));
        return refused(name, detail);
    }
    let parsed: Value = match serde_json::from_str(body) {
        Ok(value) => value,
        Err(error) => return refused("main-merge-request-malformed", format!("body is not JSON: {error}")),
    };
    let op = parsed.get("op").and_then(Value::as_str).unwrap_or("");
    if op != "main-merge" {
        return refused("main-merge-op-refused", "body op must be main-merge");
    }
    let branch = parsed.get("branch").and_then(Value::as_str).unwrap_or("").trim().to_string();
    let ticket = parsed.get("ticket").and_then(Value::as_str).unwrap_or("").trim().to_string();
    let repo = parsed.get("repo").and_then(Value::as_str).unwrap_or("").to_string();
    run(Request { repo, branch, ticket, identity: "buffy".to_string(), key: String::new(), preverified: true })
}

pub fn run(req: Request) -> Value {
    let root = PathBuf::from(crate::act::office());
    let identity = req.identity.trim().to_string();
    let branch = req.branch.trim().to_string();
    let ticket = req.ticket.trim().to_string();
    let actor = actor_name(&identity);

    if ticket.is_empty() {
        return refused("act-not-ticketed", "a main merge is an act and needs a ticket");
    }
    if !req.preverified && identity.to_ascii_lowercase() != "buffy" {
        let (old_main, new_main) = peek_main(&root, &req.repo);
        return refusal_answer(
            &root,
            &actor,
            &branch,
            &ticket,
            &old_main,
            &new_main,
            "merge-would-touch-main",
            "main is merged by Buffy, never by an agent",
            json!({ "identity": identity }),
        );
    }
    if branch.is_empty() {
        let (old_main, _) = peek_main(&root, &req.repo);
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-branch-absent",
            "name one branch to promote into main",
            json!({ "identity": "buffy" }),
        );
    }
    if branch == "main" || branch == "master" {
        let (old_main, _) = peek_main(&root, &req.repo);
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-branch-is-main",
            format!("{branch} cannot be promoted into main; name another branch"),
            json!({ "identity": "buffy" }),
        );
    }
    if !valid_branch(&branch) {
        let (old_main, _) = peek_main(&root, &req.repo);
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-branch-invalid",
            format!("{branch} is not a safe branch name"),
            json!({ "identity": "buffy" }),
        );
    }
    if !req.preverified {
    let key = match signing_key_from_file(Path::new(&req.key)) {
        Ok(key) => key,
        Err(detail) => {
            let (old_main, _) = peek_main(&root, &req.repo);
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                "main-merge-key-unreadable",
                format!("{}: {detail}", req.key),
                json!({ "identity": "buffy" }),
            );
        }
    };
    let expected = match expected_buffy_key() {
        Ok(key) => key,
        Err(detail) => {
            let (old_main, _) = peek_main(&root, &req.repo);
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                "main-merge-buffy-key-unreadable",
                detail,
                json!({ "identity": "buffy" }),
            );
        }
    };
    if key.verifying_key().to_bytes() != expected.to_bytes() {
        let (old_main, _) = peek_main(&root, &req.repo);
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-buffy-key-refused",
            "the key does not match Buffy's key; main is merged by Buffy, never by an agent",
            json!({ "identity": "buffy" }),
        );
    }
    }
    if ticket_file(&root, &ticket).is_none() {
        let (old_main, _) = peek_main(&root, &req.repo);
        let id = crate::ratchet::ticket_id(&ticket);
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-ticket-absent",
            format!(
                "ticket {id} has no file at tickets/{id}.md or tickets/archive/{id}.md; a main merge needs its ticket file"
            ),
            json!({ "identity": "buffy" }),
        );
    }

    let repo_candidate = if req.repo.trim().is_empty() {
        root.clone()
    } else {
        let named = PathBuf::from(&req.repo);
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
                "Buffy",
                &branch,
                &ticket,
                "",
                "",
                "main-merge-repo-absent",
                format!("{}: {error}", req.repo),
                json!({ "identity": "buffy" }),
            );
        }
    };
    let root_canon = std::fs::canonicalize(&root).unwrap_or_else(|_| root.clone());
    let repo_text = clean_path(&repo).to_lowercase();
    let root_text = clean_path(&root_canon).to_lowercase();
    if !repo_text.starts_with(&root_text) {
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            "",
            "",
            "main-merge-repo-outside-office",
            format!("{} is outside {}", repo.display(), root.display()),
            json!({ "identity": "buffy" }),
        );
    }

    let (old_ok, _, old_out, old_err) =
        git(&repo, &["rev-parse", "--verify", "--quiet", "refs/heads/main"]);
    if !old_ok || old_out.is_empty() {
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            "",
            "",
            "main-merge-main-absent",
            format!("{} has no local main branch: {}", clean_path(&repo), old_err),
            json!({ "identity": "buffy", "repo": clean_path(&repo) }),
        );
    }
    let old_main = old_out.lines().next().unwrap_or("").trim().to_string();
    let (branch_ok, _, branch_out, branch_err) =
        git(&repo, &["rev-parse", "--verify", "--quiet", &format!("refs/heads/{branch}")]);
    if !branch_ok || branch_out.is_empty() {
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-branch-absent",
            format!("{} has no branch {branch}: {}", clean_path(&repo), branch_err),
            json!({ "identity": "buffy", "repo": clean_path(&repo) }),
        );
    }
    let branch_tip = branch_out.lines().next().unwrap_or("").trim().to_string();

    match main_worktree(&repo) {
        Err(error) => {
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                "main-merge-git-failed",
                format!("git worktree list failed: {error}"),
                json!({ "identity": "buffy", "repo": clean_path(&repo) }),
            );
        }
        Ok(Some(worktree)) => {
            let (dirty, operation) = checkout_state(&worktree);
            let state = match &operation {
                Some(operation) => operation.clone(),
                None if dirty => "dirty".to_string(),
                None => "clean".to_string(),
            };
            let detail = match &operation {
                Some(operation) => format!(
                    "main is checked out at {} with {operation} in progress; move it away before promoting",
                    clean_path(&worktree)
                ),
                None if dirty => format!(
                    "main is checked out at {} and the worktree is dirty; clean or move it away before promoting",
                    clean_path(&worktree)
                ),
                None => format!(
                    "main is checked out at {}; move it away before promoting so no checkout sits behind a moved ref",
                    clean_path(&worktree)
                ),
            };
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                "main-merge-main-checked-out",
                detail,
                json!({
                    "identity": "buffy",
                    "repo": clean_path(&repo),
                    "worktree": clean_path(&worktree),
                    "dirty": dirty,
                    "operation": operation,
                    "checkout_state": state,
                }),
            );
        }
        Ok(None) => {}
    }

    match mid_merge_state(&repo) {
        Err(error) => {
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                "main-merge-git-failed",
                format!("git worktree list failed: {error}"),
                json!({ "identity": "buffy", "repo": clean_path(&repo) }),
            );
        }
        Ok(Some((code, state, worktree))) => {
            let detail = format!(
                "the repository is mid-merge: {state} is present in worktree {worktree}; finish or abort it before promoting"
            );
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                code,
                detail,
                json!({
                    "identity": "buffy",
                    "repo": clean_path(&repo),
                    "worktree": worktree,
                    "mid_merge_state": state,
                }),
            );
        }
        Ok(None) => {}
    }

    let (ancestor_ok, ancestor_code, _, ancestor_err) =
        git(&repo, &["merge-base", "--is-ancestor", &old_main, &branch_tip]);
    if !ancestor_ok {
        if ancestor_code == Some(1) {
            return refusal_answer(
                &root,
                "Buffy",
                &branch,
                &ticket,
                &old_main,
                &old_main,
                "main-merge-not-fast-forward",
                "main cannot fast-forward to the branch: main has moved in a way that needs a real merge, and this route promotes fast-forward only",
                json!({ "identity": "buffy", "repo": clean_path(&repo) }),
            );
        }
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-git-failed",
            format!("git merge-base --is-ancestor failed: {ancestor_err}"),
            json!({ "identity": "buffy", "repo": clean_path(&repo) }),
        );
    }

    let (update_ok, _, _, update_err) = git(
        &repo,
        &["update-ref", "refs/heads/main", &branch_tip, &old_main],
    );
    if !update_ok {
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &old_main,
            "main-merge-update-failed",
            format!("main did not move: {update_err}"),
            json!({ "identity": "buffy", "repo": clean_path(&repo) }),
        );
    }
    let (verify_ok, _, verify_out, verify_err) =
        git(&repo, &["rev-parse", "--verify", "--quiet", "refs/heads/main"]);
    let new_main = verify_out.lines().next().unwrap_or("").trim().to_string();
    if !verify_ok || new_main != branch_tip {
        return refusal_answer(
            &root,
            "Buffy",
            &branch,
            &ticket,
            &old_main,
            &new_main,
            "main-merge-verify-failed",
            format!("main reads {new_main}, not {branch_tip}: {verify_err}"),
            json!({ "identity": "buffy", "repo": clean_path(&repo) }),
        );
    }
    let commons = note_run(
        &root,
        "Buffy",
        &branch,
        &ticket,
        &old_main,
        &new_main,
        "moved",
        "",
    );
    let recorded = commons["held"].as_bool() == Some(true);
    json!({
        "held": recorded,
        "refusal": if recorded { Value::Null } else { json!("main-merge-commons-row-failed") },
        "detail": if recorded { Value::Null } else { json!("main moved, but the commons row could not be queued") },
        "route": "main-merge",
        "branch": branch,
        "old_main": old_main,
        "new_main": new_main,
        "ticket": ticket,
        "repo": clean_path(&repo),
        "identity": "buffy",
        "commons": commons,
    })
}
