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

use ed25519_dalek::{SigningKey, Verifier};
use serde_json::{json, Value};
use std::fs;
use std::path::{Path, PathBuf};

use crate::signed_route::{authenticate, clean_path, git, read_string, read_u32, ticket_file, AuthOptions};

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

/// The per-worktree git directory, read from the worktree's own `.git` directory or `.git` file.
/// A plain directory is the main worktree; a linked worktree's `.git` file holds `gitdir:`.
fn worktree_gitdir(worktree: &Path) -> Option<PathBuf> {
    let dot = worktree.join(".git");
    let meta = fs::metadata(&dot).ok()?;
    if meta.is_dir() {
        return Some(dot);
    }
    if !meta.is_file() {
        return None;
    }
    let text = fs::read_to_string(&dot).ok()?;
    let rest = text.lines().next()?.trim().strip_prefix("gitdir:")?.trim();
    if rest.is_empty() {
        return None;
    }
    let candidate = PathBuf::from(rest);
    let dir = if candidate.is_absolute() { candidate } else { worktree.join(candidate) };
    if dir.is_dir() { Some(dir) } else { None }
}

enum IndexScan {
    Clean,
    Unmerged,
    Fallback,
}

/// Read stage bits and entry lengths from an index v2/v3 file without starting git. A stage other
/// than zero is an unmerged entry. Unknown versions, split-index links and malformed bytes ask the
/// caller to fall back to one `git ls-files --unmerged` for this worktree only.
fn index_scan_bytes(bytes: &[u8]) -> IndexScan {
    if bytes.len() < 12 || &bytes[..4] != b"DIRC" {
        return IndexScan::Fallback;
    }
    let version = u32::from_be_bytes([bytes[4], bytes[5], bytes[6], bytes[7]]);
    if version != 2 && version != 3 {
        return IndexScan::Fallback;
    }
    let count = u32::from_be_bytes([bytes[8], bytes[9], bytes[10], bytes[11]]) as usize;
    let mut at = 12usize;
    for _ in 0..count {
        if at + 62 > bytes.len() {
            return IndexScan::Fallback;
        }
        let flags = u16::from_be_bytes([bytes[at + 60], bytes[at + 61]]);
        if ((flags >> 12) & 3) != 0 {
            return IndexScan::Unmerged;
        }
        let extended = (flags & 0x4000) != 0;
        if extended && version < 3 {
            return IndexScan::Fallback;
        }
        let base = 62 + if extended { 2 } else { 0 };
        if at + base > bytes.len() {
            return IndexScan::Fallback;
        }
        let name_len = (flags & 0x0FFF) as usize;
        let unpadded = if name_len < 0x0FFF {
            base + name_len + 1
        } else {
            match bytes[at + base..].iter().position(|&byte| byte == 0) {
                Some(offset) => base + offset + 1,
                None => return IndexScan::Fallback,
            }
        };
        let padded = (unpadded + 7) & !7;
        if at + padded > bytes.len() {
            return IndexScan::Fallback;
        }
        at += padded;
    }
    let checksum_start = match bytes.len().checked_sub(20) {
        Some(value) => value,
        None => return IndexScan::Fallback,
    };
    let mut ext_at = at;
    while ext_at < checksum_start {
        if ext_at + 8 > checksum_start {
            return IndexScan::Fallback;
        }
        if &bytes[ext_at..ext_at + 4] == b"link" {
            return IndexScan::Fallback;
        }
        let size = u32::from_be_bytes([
            bytes[ext_at + 4],
            bytes[ext_at + 5],
            bytes[ext_at + 6],
            bytes[ext_at + 7],
        ]) as usize;
        let next = match ext_at.checked_add(8).and_then(|value| value.checked_add(size)) {
            Some(next) => next,
            None => return IndexScan::Fallback,
        };
        if next > checksum_start {
            return IndexScan::Fallback;
        }
        ext_at = next;
    }
    IndexScan::Clean
}

fn index_scan(path: &Path) -> IndexScan {
    match fs::read(path) {
        Ok(bytes) => index_scan_bytes(&bytes),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => IndexScan::Clean,
        Err(_) => IndexScan::Fallback,
    }
}

fn worktree_mid_merge(worktree: &Path) -> Option<(&'static str, &'static str)> {
    let gitdir = worktree_gitdir(worktree)?;
    let rebase = ["rebase-merge", "rebase-apply"]
        .iter()
        .any(|name| gitdir.join(name).exists());
    if rebase {
        return Some(("main-merge-rebase-in-progress", "rebase in progress"));
    }
    if gitdir.join("MERGE_HEAD").exists() {
        return Some(("main-merge-merge-head-present", "MERGE_HEAD"));
    }
    match index_scan(&gitdir.join("index")) {
        IndexScan::Clean => None,
        IndexScan::Unmerged => Some(("main-merge-unmerged-index", "an unmerged index")),
        IndexScan::Fallback => {
            let (ls_ok, _, ls_out, _) = git(worktree, &["ls-files", "--unmerged"]);
            if ls_ok && !ls_out.trim().is_empty() {
                Some(("main-merge-unmerged-index", "an unmerged index"))
            } else {
                None
            }
        }
    }
}

/// Return the named mid-merge refusal for the repository, if any worktree carries one.
/// Dirty files alone are not a reason: this route moves a ref and never writes a working tree.
/// Only existing worktrees whose `.git` resolves to a live gitdir are inspected; the merge and
/// rebase markers and the index stages are read directly from that gitdir, so no git process runs
/// per worktree for the normal v2/v3 index files.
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
    let picked: Vec<PathBuf> = worktrees.into_iter().filter(|worktree| worktree.exists()).collect();
    if picked.is_empty() {
        return Ok(None);
    }
    let results: Vec<std::sync::OnceLock<Option<(&'static str, &'static str)>>> =
        (0..picked.len()).map(|_| std::sync::OnceLock::new()).collect();
    let next = std::sync::atomic::AtomicUsize::new(0);
    let workers = picked.len().min(8);
    std::thread::scope(|scope| {
        for _ in 0..workers {
            scope.spawn(|| loop {
                let index = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                if index >= picked.len() {
                    break;
                }
                let _ = results[index].set(worktree_mid_merge(&picked[index]));
            });
        }
    });
    for (worktree, slot) in picked.iter().zip(results.iter()) {
        if let Some(Some((code, state))) = slot.get() {
            return Ok(Some((code, state, clean_path(worktree))));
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
    let auth = match authenticate(
        document,
        &AuthOptions {
            route_path: "/door/main-merge",
            prefix: "main-merge",
            pubkey_env: "BUFFY_MAIN_MERGE_PUBKEY",
            nonce_dir_env: "DEVKIT_MAIN_MERGE_NONCE_DIR",
            nonce_dir_default: "route/state/main-merge-nonces",
            nonce_replay_code: "main-merge-nonce-replayed",
            require_empty_query: false,
        },
    ) {
        Ok(auth) => auth,
        Err(error) => return refused(&error.code, error.detail),
    };
    let parsed = auth.parsed;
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
    let expected = match crate::signed_route::expected_buffy_key("BUFFY_MAIN_MERGE_PUBKEY") {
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

#[cfg(test)]
mod tests {
    use super::*;

    fn index_bytes(version: u32, name: &str, flags: u16, extended: bool) -> Vec<u8> {
        let mut bytes = Vec::new();
        bytes.extend_from_slice(b"DIRC");
        bytes.extend_from_slice(&version.to_be_bytes());
        bytes.extend_from_slice(&1u32.to_be_bytes());
        bytes.extend_from_slice(&[0u8; 40]);
        bytes.extend_from_slice(&[0u8; 20]);
        bytes.extend_from_slice(&flags.to_be_bytes());
        if extended {
            bytes.extend_from_slice(&[0u8; 2]);
        }
        bytes.extend_from_slice(name.as_bytes());
        while (bytes.len() - 12) % 8 != 0 {
            bytes.push(0);
        }
        bytes.extend_from_slice(&[0u8; 20]);
        bytes
    }

    #[test]
    fn clean_v2_index_is_not_unmerged() {
        let bytes = index_bytes(2, "src/lib.rs", 8, false);
        assert!(matches!(index_scan_bytes(&bytes), IndexScan::Clean));
    }

    #[test]
    fn each_conflict_stage_is_unmerged() {
        for stage in 1u16..=3u16 {
            let flags = (stage << 12) | 8;
            let bytes = index_bytes(2, "src/lib.rs", flags, false);
            assert!(matches!(index_scan_bytes(&bytes), IndexScan::Unmerged), "stage {stage}");
        }
    }

    #[test]
    fn v3_extended_clean_index_is_clean() {
        let bytes = index_bytes(3, "src/lib.rs", 0x4008, true);
        assert!(matches!(index_scan_bytes(&bytes), IndexScan::Clean));
    }

    #[test]
    fn v4_and_split_index_ask_for_one_git_fallback() {
        let v4 = index_bytes(4, "src/lib.rs", 8, false);
        assert!(matches!(index_scan_bytes(&v4), IndexScan::Fallback));
        let mut split = index_bytes(2, "src/lib.rs", 8, false);
        let checksum = split.len() - 20;
        split.splice(checksum..checksum, b"link\0\0\0\0".iter().copied());
        assert!(matches!(index_scan_bytes(&split), IndexScan::Fallback));
    }

    #[test]
    #[ignore]
    fn live_office_scan_matches_git_and_times() {
        let repo = match std::env::var("BUFFY_SCAN_REPO") {
            Ok(value) if !value.trim().is_empty() => value,
            _ => return,
        };
        let repo = Path::new(&repo);
        let started = std::time::Instant::now();
        let state = mid_merge_state(repo).expect("scan");
        let elapsed = started.elapsed();
        assert!(state.is_none(), "office has a mid-merge state: {state:?}");
        let (ok, _, out, err) = git(repo, &["worktree", "list", "--porcelain"]);
        assert!(ok, "git worktree list: {err}");
        let mut picked = 0usize;
        let mut fallbacks = 0usize;
        for line in out.lines() {
            let worktree = match line.strip_prefix("worktree ") {
                Some(rest) => PathBuf::from(rest.trim()),
                None => continue,
            };
            if !worktree.exists() {
                continue;
            }
            let gitdir = match worktree_gitdir(&worktree) {
                Some(dir) => dir,
                None => continue,
            };
            picked += 1;
            let scan = index_scan(&gitdir.join("index"));
            if matches!(scan, IndexScan::Fallback) {
                fallbacks += 1;
                continue;
            }
            let (ls_ok, _, ls_out, _) = git(&worktree, &["ls-files", "--unmerged"]);
            let git_unmerged = ls_ok && !ls_out.trim().is_empty();
            assert_eq!(matches!(scan, IndexScan::Unmerged), git_unmerged, "{}", worktree.display());
        }
        println!("scan_ms={} picked_worktrees={} fallbacks={}", elapsed.as_millis(), picked, fallbacks);
        assert_eq!(fallbacks, 0, "a picked worktree asked for git fallback");
    }
}
