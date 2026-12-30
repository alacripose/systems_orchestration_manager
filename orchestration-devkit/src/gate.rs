//! Two gates the door did not have, both named by the fixture rather than by a caller.
//!
//! 1. **A family repository may not be private.** Ala's permanent fixture forbids it. The gate reads the
//!    project's remote from `.git/config` inside the door, asks the remote for its heads with
//!    `git ls-remote` as a ticketed act, and refuses by name when the remote will not answer without
//!    credentials. A private repository and an absent one answer the same way, so the refusal says both.
//! 2. **A family commit is carried by the door.** `git add` and `git commit` are refused through `run`,
//!    which is correct for a caller; this route is the authorised one, and it needs the two keys over the
//!    exact message. Before this route existed, agents committed with a shell and called it acceptable.
//!
//! Neither gate reads outside a declared project: every path goes through `act::inside`.

use serde_json::{json, Value};
use std::path::{Path, PathBuf};

use crate::act;

/// The repository root of a path: the nearest ancestor that holds `.git`, checked in scope at every step.
fn repo_root(path: &str, ticket: &str) -> Result<PathBuf, String> {
    let resolved = act::inside(path, ticket)?;
    let mut cursor: PathBuf = if resolved.is_dir() {
        resolved
    } else {
        resolved.parent().map(Path::to_path_buf).unwrap_or(resolved)
    };
    loop {
        if cursor.join(".git").exists() {
            // The root is a path of its own, so it is checked again rather than implied by its child.
            return act::inside(&cursor.to_string_lossy(), ticket);
        }
        let Some(parent) = cursor.parent().map(Path::to_path_buf) else {
            return Err(format!("repo-not-a-repository: no .git above {path}"));
        };
        if parent == cursor {
            return Err(format!("repo-not-a-repository: no .git above {path}"));
        }
        cursor = parent;
    }
}

/// `owner/repo` out of the remote url, for the https and the ssh spellings git writes.
fn owner_and_repo(url: &str) -> Option<(String, String)> {
    let trimmed = url.trim().trim_end_matches('/');
    let tail = if let Some(rest) = trimmed.strip_prefix("git@") {
        rest.split_once(':').map(|(_, path)| path)?
    } else if let Some(rest) = trimmed.split_once("://").map(|(_, rest)| rest) {
        rest.split_once('/').map(|(_, path)| path)?
    } else {
        return None;
    };
    let tail = tail.trim_end_matches(".git").trim_start_matches('/');
    let mut parts = tail.split('/');
    let owner = parts.next()?.to_string();
    let repo = parts.next()?.to_string();
    if owner.is_empty() || repo.is_empty() {
        return None;
    }
    Some((owner, repo))
}

/// The url of one remote, read from `.git/config` inside the door.
fn remote_url(root: &Path, remote: &str) -> Result<String, String> {
    let config = root.join(".git/config");
    let text = std::fs::read_to_string(&config)
        .map_err(|error| format!("repo-config-unreadable: {}: {error}", config.display()))?;
    let header = format!("[remote \"{remote}\"]");
    let mut inside = false;
    for line in text.lines() {
        let line = line.trim();
        if line.starts_with('[') {
            inside = line == header;
            continue;
        }
        if inside {
            if let Some(value) = line.strip_prefix("url") {
                if let Some(url) = value.trim_start().strip_prefix('=') {
                    return Ok(url.trim().to_string());
                }
            }
        }
    }
    Err(format!(
        "repo-remote-absent: {remote} is not named in {}.git/config",
        root.display()
    ))
}

/// The gate. Held when the remote answers without credentials, refused by name when it will not.
pub fn repo_check(path: &str, ticket: &str, remote: &str) -> Value {
    let remote = if remote.is_empty() { "origin" } else { remote };
    let root = match repo_root(path, ticket) {
        Ok(root) => root,
        Err(refusal) => return refused("repo-not-a-repository", &refusal),
    };
    let url = match remote_url(&root, remote) {
        Ok(url) => url,
        Err(refusal) => {
            let code = if refusal.starts_with("repo-remote-absent") {
                "repo-remote-absent"
            } else {
                "repo-config-unreadable"
            };
            return refused(code, &refusal);
        }
    };
    let named = owner_and_repo(&url);
    // The probe is a read act through the door, so the network call is ticketed like every other act.
    // The remote is named, not pasted: `git ls-remote origin` reads the url from the repository's own config,
    // so no url rides in an argument where a scope check would read it as a path to judge.
    let root_text = root.to_string_lossy().to_string();
    let probe = vec![
        "-C".to_string(),
        root_text,
        "ls-remote".to_string(),
        "--heads".to_string(),
        remote.to_string(),
    ];
    let answer = act::run_with_timeout("git", &probe, ticket, Some(120_000));
    // A git that exits non-zero is a result to read, not a door refusal: `run` reports that as `run-failed` with
    // the child's own exit and stderr. Only a refusal without a child exit is the door saying no.
    let child_ran = answer.get("exit").is_some();
    if answer["held"].as_bool() != Some(true) && !child_ran {
        return refused(
            answer["refusal"].as_str().unwrap_or("repo-probe-refused"),
            answer["detail"].as_str().unwrap_or("the door refused the remote probe"),
        );
    }
    let stdout = answer["stdout"].as_str().unwrap_or("").to_string();
    let stderr = answer["stderr"].as_str().unwrap_or("").to_string();
    let exit = answer["exit"].as_i64().unwrap_or(-1);
    let code = if exit == 0 && stdout.contains("refs/heads") {
        "repo-public"
    } else if [
        "could not read Username",
        "Authentication failed",
        "Repository not found",
        "not found",
    ]
    .iter()
    .any(|needle| stderr.to_lowercase().contains(&needle.to_lowercase()))
    {
        // GitHub answers the same way for a private repository and for one that does not exist.
        "repo-private"
    } else {
        "repo-unreachable"
    };
    let held = code == "repo-public";
    let heads = stdout.lines().filter(|line| !line.trim().is_empty()).count();
    json!({
        "held": held,
        "code": code,
        "refusal": if held { Value::Null } else { json!(code) },
        "root": root.to_string_lossy(),
        "remote": remote,
        "url": url,
        "owner": named.as_ref().map(|(owner, _)| owner.clone()),
        "repo": named.as_ref().map(|(_, repo)| repo.clone()),
        "heads": heads,
        "exit": exit,
        "stdout_digest": format!("blake3:{}", blake3::hash(stdout.as_bytes()).to_hex()),
        "stderr_tail": stderr.lines().rev().take(3).collect::<Vec<_>>().into_iter().rev().collect::<Vec<_>>(),
        "detail": if held {
            format!("{url} answered with {heads} heads and no credentials")
        } else {
            format!("{url} did not answer without credentials: private or absent")
        },
        "ticket": ticket,
    })
}

fn refused(code: &str, detail: &str) -> Value {
    json!({ "held": false, "code": code, "refusal": code, "detail": detail })
}

/// The family roster: the authority for a civilian's commit identity.
pub const ROSTER: &str = "orchestration-devkit/roster.json";

fn author_row_email(key: &str, email: &str) -> String {
    let email = email.trim();
    if email.is_empty() {
        format!("{key}@family")
    } else {
        email.to_string()
    }
}

fn forbidden_identity(name: &str, email: &str) -> Option<(&'static str, String)> {
    let lower_name = name.trim().to_lowercase();
    let lower_email = email.trim().to_lowercase();
    let ghost = lower_name == "buffy" || lower_name == "ala"
        || lower_email.starts_with("buffy@") || lower_email.starts_with("ala@");
    if ghost {
        return Some(("commit-author-forbidden",
            format!("{name} <{email}> is a forbidden identity; name the committing civilian")));
    }
    None
}

/// One author row: `{"key":"<slug>","name":"<Name>","email":"<optional>"}`.
/// A missing email comes from the row's own key as `<key>@family`.
fn parse_author_row(value: &Value, source: &str) -> Result<(String, String, String), String> {
    let key = value.get("key").and_then(Value::as_str).unwrap_or("").trim().to_lowercase();
    let name = value.get("name").and_then(Value::as_str).unwrap_or("").trim().to_string();
    if key.is_empty() || name.is_empty() {
        return Err(format!("{source} is not an author row with key and name"));
    }
    if !key.chars().all(|ch| ch.is_ascii_lowercase() || ch.is_ascii_digit() || ch == '-') {
        return Err(format!("{source} has an invalid key {key}"));
    }
    let email = author_row_email(&key, value.get("email").and_then(Value::as_str).unwrap_or(""));
    if !email.contains('@') || email.contains('<') || email.contains('>')
        || email.chars().any(char::is_whitespace) {
        return Err(format!("{source} has an invalid email {email}"));
    }
    Ok((key, name, email))
}

fn roster_row(civilian: &str) -> Result<Option<(String, String, String)>, String> {
    let wanted = civilian.trim().to_lowercase();
    if wanted.is_empty() {
        return Ok(None);
    }
    let path = Path::new(crate::act::office()).join(ROSTER);
    let text = std::fs::read_to_string(&path)
        .map_err(|error| format!("{}: {error}", path.display()))?;
    let value: Value = serde_json::from_str(&text)
        .map_err(|error| format!("{}: {error}", path.display()))?;
    let rows = value.get("members").and_then(Value::as_array)
        .ok_or_else(|| format!("{}: no members array", path.display()))?;
    for row in rows {
        let key = row.get("key").and_then(Value::as_str).unwrap_or("").trim();
        let name = row.get("name").and_then(Value::as_str).unwrap_or("").trim();
        if key.eq_ignore_ascii_case(&wanted) || name.eq_ignore_ascii_case(&wanted) {
            return parse_author_row(row, &format!("roster row for {wanted}")).map(Some);
        }
    }
    Ok(None)
}

fn resolve_author_row(source: &str) -> Result<(String, String, String), String> {
    let trimmed = source.trim();
    if trimmed.is_empty() {
        return Err("author row is empty".to_string());
    }
    if trimmed.starts_with('{') {
        let value: Value = serde_json::from_str(trimmed)
            .map_err(|error| format!("inline author row: {error}"))?;
        return parse_author_row(&value, "inline author row");
    }
    if let Ok(Some(row)) = roster_row(trimmed) {
        return Ok(row);
    }
    let path = if Path::new(trimmed).is_absolute() {
        PathBuf::from(trimmed)
    } else {
        Path::new(crate::act::office()).join(trimmed)
    };
    let text = std::fs::read_to_string(&path)
        .map_err(|error| format!("{}: {error}", path.display()))?;
    let content = text.trim();
    if content.starts_with('{') {
        let value: Value = serde_json::from_str(content)
            .map_err(|error| format!("{}: {error}", path.display()))?;
        return parse_author_row(&value, trimmed);
    }
    for line in content.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let value: Value = serde_json::from_str(line)
            .map_err(|error| format!("{}: {error}", path.display()))?;
        return parse_author_row(&value, trimmed);
    }
    Err(format!("{}: author row is empty", path.display()))
}

/// Resolve the commit identity. The author row is authority. With no row, both flags must be explicit.
/// Refusal names: `commit-author-row-unreadable`, `commit-author-row-mismatch`,
/// `commit-author-absent`, `commit-author-forbidden`.
pub fn resolve_identity(civilian: &str, name: &str, email: &str, author_row: &str)
    -> Result<(String, String), Value> {
    let name = name.trim();
    let email = email.trim();
    let explicit = !name.is_empty() || !email.is_empty();
    let row = if !author_row.trim().is_empty() {
        match resolve_author_row(author_row) {
            Ok(row) => Some(row),
            Err(detail) => return Err(refused("commit-author-row-unreadable", &detail)),
        }
    } else if !civilian.trim().is_empty() {
        match roster_row(civilian) {
            Ok(row) => row,
            Err(detail) => return Err(refused("commit-author-row-unreadable", &detail)),
        }
    } else {
        None
    };
    let (author, mail) = match row {
        Some((key, row_name, row_email)) => {
            if !civilian.trim().is_empty()
                && !key.eq_ignore_ascii_case(civilian.trim())
                && !row_name.eq_ignore_ascii_case(civilian.trim()) {
                return Err(refused("commit-author-row-mismatch",
                    &format!("author row names {row_name} <{row_email}>, not the committing civilian {civilian}")));
            }
            if explicit {
                let name_ok = name.is_empty() || name.eq_ignore_ascii_case(&row_name);
                let email_ok = email.is_empty() || email.eq_ignore_ascii_case(&row_email);
                if !name_ok || !email_ok {
                    return Err(refused("commit-author-row-mismatch",
                        &format!("author row names {row_name} <{row_email}>, but --name/--email give {name} <{email}>")));
                }
            }
            (row_name, row_email)
        }
        None => {
            if name.is_empty() || email.is_empty() {
                let missing = match (name.is_empty(), email.is_empty()) {
                    (true, true) => "no --name and no --email",
                    (true, false) => "no --name",
                    (_ , true) => "no --email",
                    (false, false) => "no identity",
                };
                return Err(refused("commit-author-absent",
                    &format!("{missing}, and no author row names the committing civilian; a commit author is never guessed")));
            }
            (name.to_string(), email.to_string())
        }
    };
    if let Some((code, detail)) = forbidden_identity(&author, &mail) {
        return Err(refused(code, &detail));
    }
    Ok((author, mail))
}

fn civilian_from_path(root: &Path) -> String {
    let root_text = root.to_string_lossy().replace('\\', "/");
    let office = crate::act::office().replace('\\', "/");
    let prefix = format!("{}/lives/", office.trim_end_matches('/'));
    if let Some(rest) = root_text.strip_prefix(&prefix) {
        if let Some(first) = rest.split('/').next() {
            return first.to_string();
        }
    }
    String::new()
}

/// The claim a commit signs: the exact string `commit` compares.
pub fn claim_for_commit(root: &str, message_digest: &str, ticket: &str) -> String {
    format!("commit|{root}|{message_digest}|{ticket}")
}

fn run_git(root: &Path, args: &[&str], name: &str, email: &str) -> (Option<i32>, String, String) {
    let output = std::process::Command::new("git")
        .arg("-C")
        .arg(root)
        .args(args)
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
            done.status.code(),
            String::from_utf8_lossy(&done.stdout).to_string(),
            String::from_utf8_lossy(&done.stderr).to_string(),
        ),
        Err(error) => (None, String::new(), format!("git: {error}")),
    }
}

/// Stage every change and commit it, carried by a signed claim over the message. Returns both frames.
/// 
/// The paths the index holds that this commit did not name. One tree and one index serve several session chats, so
/// a staged path outside the caller's list is another session's work, and this commit must not carry it. A path counts
/// as named when it equals an entry, or when one side is a suffix of the other on a `/` boundary, so a caller may name
/// a file by its repository path or by a path with a directory prefix.
fn foreign_paths(named: &[String], staged: &str) -> Vec<String> {
    let mut foreign: Vec<String> = Vec::new();
    for line in staged.lines() {
        let path = line.trim().replace('\\', "/");
        if path.is_empty() {
            continue;
        }
        let listed = named.iter().any(|entry| {
            entry == &path || path.ends_with(&format!("/{entry}")) || entry.ends_with(&format!("/{path}"))
        });
        if !listed {
            foreign.push(path);
        }
    }
    foreign.sort();
    foreign
}

pub fn commit(
    path: &str,
    message: &str,
    ticket: &str,
    proof: &str,
    name: &str,
    email: &str,
    stage: &[String],
    author_row: &str,
) -> Value {
    let root = match repo_root(path, ticket) {
        Ok(root) => root,
        Err(refusal) => return refused("repo-not-a-repository", &refusal),
    };
    let civilian = civilian_from_path(&root);
    let (author, mail) = match resolve_identity(&civilian, name, email, author_row) {
        Ok(pair) => pair,
        Err(frame) => return frame,
    };
    if message.trim().is_empty() {
        return refused("commit-message-absent", "a commit needs a message");
    }
    let root_text = root.to_string_lossy().to_string();
    let digest = format!("blake3:{}", blake3::hash(message.as_bytes()).to_hex());
    let claim = claim_for_commit(&root_text, &digest, ticket);
    if proof.trim().is_empty() {
        // The exact claim comes back, so a caller signs the string the door compares instead of rebuilding it from
        // a path it guessed. A rebuilt claim is how two signed commits were refused as `receipt-not-this-commit`.
        return json!({
            "held": false,
            "code": "receipt-absent",
            "refusal": "receipt-absent",
            "detail": "a commit needs --proof <envelope>: two distinct keys over this claim",
            "claim": claim,
            "message_digest": digest,
            "root": root_text,
        });
    }
    let text = if proof.trim_start().starts_with('{') {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return refused("envelope-absent", &format!("{proof}: {error}")),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return refused("envelope-malformed", "the proof is not an envelope"),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => return refused(code, "the envelope did not verify against its two keys"),
    };
    if envelope.claim != claim {
        return refused(
            "receipt-not-this-commit",
            "the signed claim is not this repository, message and ticket",
        );
    }
    // A commit that names its paths stages those and nothing else. `git add -A` is the default only when the caller
    // names none, because staging a whole tree drags unrelated and large change into a run that had one subject.
    for entry in stage {
        if entry.contains("..") {
            return refused("commit-path-outside", &format!("{entry} climbs out of the repository"));
        }
    }
    let mut add_args: Vec<&str> = vec!["add"];
    if stage.is_empty() {
        add_args.push("-A");
    } else {
        add_args.push("--");
        add_args.extend(stage.iter().map(String::as_str));
    }
    let (add_exit, add_out, add_err) = run_git(&root, &add_args, &author, &mail);
    if add_exit != Some(0) {
        return json!({ "held": false, "code": "git-add-failed", "refusal": "git-add-failed",
                       "detail": add_err.lines().rev().take(2).collect::<Vec<_>>().join(" "),
                       "exit": add_exit, "stdout": add_out, "stderr": add_err });
    }
    let staged = run_git(&root, &["diff", "--cached", "--name-only"], &author, &mail);
    let staged_count = staged.1.lines().filter(|line| !line.trim().is_empty()).count();
    // **A commit carries only the paths its caller names.** One tree and one index serve several session chats, so an
    // index that still holds another session's staged paths would sweep them into this commit and hand the prose hook
    // their files. When the caller names paths, every staged path must be one of them; otherwise the commit refuses
    // and names the extras, so the other session commits its own work instead of this one carrying it.
    if !stage.is_empty() {
        let named: Vec<String> = stage.iter().map(|entry| entry.replace('\\', "/")).collect();
        let foreign = foreign_paths(&named, &staged.1);
        if !foreign.is_empty() {
            return json!({
                "held": false,
                "code": "foreign-paths-staged",
                "refusal": "foreign-paths-staged",
                "detail": "the index holds staged paths this commit did not name; the session that staged them commits them",
                "extra": foreign,
                "named": named,
                "staged": staged_count,
                "head": run_git(&root, &["rev-parse", "HEAD"], &author, &mail).1.trim(),
                "root": root_text,
            });
        }
    }
    if staged_count == 0 {
        return json!({ "held": false, "code": "commit-nothing-staged", "refusal": "commit-nothing-staged",
                       "detail": "git add staged no change, so there is nothing to commit", "root": root_text });
    }
    let (commit_exit, commit_out, commit_err) =
        run_git(&root, &["commit", "-m", message], &author, &mail);
    if commit_exit != Some(0) {
        return json!({ "held": false, "code": "git-commit-failed", "refusal": "git-commit-failed",
                       "detail": commit_err.lines().rev().take(3).collect::<Vec<_>>().join(" "),
                       "exit": commit_exit, "stdout": commit_out, "stderr": commit_err,
                       "staged": staged_count, "root": root_text });
    }
    let head = run_git(&root, &["rev-parse", "HEAD"], &author, &mail)
        .1
        .trim()
        .to_string();
    json!({
        "held": true,
        "code": "commit-carried",
        "refusal": Value::Null,
        "root": root_text,
        "staged": staged_count,
        "head": head,
        "message_digest": digest,
        "claim": claim,
        "author": author,
        "author_email": mail,
        "author_row": author_row,
        "verified": verified,
        "signers": envelope.signers.len(),
        "add": { "exit": add_exit, "stderr_digest": format!("blake3:{}", blake3::hash(add_err.as_bytes()).to_hex()) },
        "commit": { "exit": commit_exit, "stdout": commit_out.trim(),
                    "stdout_digest": format!("blake3:{}", blake3::hash(commit_out.as_bytes()).to_hex()) },
        "ticket": ticket,
    })
}

#[cfg(test)]
mod commit_path_list {
    use super::foreign_paths;

    #[test]
    fn a_named_list_passes_when_the_index_holds_only_those_paths() {
        let named = vec![
            "tickets/BASEMENT-0008.md".to_string(),
            "orchestration-devkit/src/gate.rs".to_string(),
        ];
        let staged = "orchestration-devkit/src/gate.rs\ntickets/BASEMENT-0008.md\n";
        assert!(foreign_paths(&named, staged).is_empty());
    }

    #[test]
    fn a_foreign_staged_path_is_named() {
        let named = vec!["orchestration-devkit/src/gate.rs".to_string()];
        let staged = "orchestration-devkit/src/gate.rs\ntickets/T-TAMSIN-0001.md\n";
        assert_eq!(foreign_paths(&named, staged), vec!["tickets/T-TAMSIN-0001.md".to_string()]);
    }
}
