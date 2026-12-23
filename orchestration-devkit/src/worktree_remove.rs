//! Safe removal of one office live worktree, by branch and path, with state read before and after.
//!
//! `worktree --remove` used two forces and proved only that the directory was gone. Three live
//! office worktrees survived it because they are records under `.git/worktrees`. This route finds
//! the record by branch, reads lock, clean and pushed state, refuses by name, runs
//! `git worktree remove` without force, and proves the record is gone and the branch is free.
use serde_json::{json, Map, Value};
use std::path::{Path, PathBuf};
use std::process::Command;

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

fn tidy(text: &str) -> String {
    text.replace('\\', "/").trim_end_matches('/').to_string()
}

fn tidy_path(path: &Path) -> String {
    tidy(&path.to_string_lossy())
}

fn same_path(left: &str, right: &str) -> bool {
    tidy(left).eq_ignore_ascii_case(&tidy(right))
}

fn branch_name(raw: &str) -> String {
    let clean = raw.trim();
    clean.strip_prefix("refs/heads/").unwrap_or(clean).to_string()
}

fn git(repo: &str, args: &[&str]) -> Result<(bool, Option<i32>, String, String), String> {
    let output = Command::new("git")
        .arg("-C")
        .arg(repo)
        .args(args)
        .env("GIT_TERMINAL_PROMPT", "0")
        .env_remove("GIT_DIR")
        .env_remove("GIT_WORK_TREE")
        .env_remove("GIT_INDEX_FILE")
        .output()
        .map_err(|error| format!("{error}"))?;
    Ok((
        output.status.success(),
        output.status.code(),
        String::from_utf8_lossy(&output.stdout).to_string(),
        String::from_utf8_lossy(&output.stderr).to_string(),
    ))
}

/// One record on disk under `.git/worktrees/<name>`.
#[derive(Clone, Debug)]
pub struct WorktreeRecord {
    pub name: String,
    pub path: String,
    pub gitdir: String,
    pub head: String,
    pub branch: String,
    pub locked: bool,
    pub locked_reason: String,
}

fn scan_records(root: &Path) -> Vec<WorktreeRecord> {
    let mut records: Vec<WorktreeRecord> = Vec::new();
    let bookkeeping = root.join(".git").join("worktrees");
    let Ok(entries) = std::fs::read_dir(&bookkeeping) else {
        return records;
    };
    for entry in entries.flatten() {
        let dir = entry.path();
        if !dir.is_dir() {
            continue;
        }
        let name = entry.file_name().to_string_lossy().to_string();
        let gitdir = std::fs::read_to_string(dir.join("gitdir"))
            .unwrap_or_default()
            .trim()
            .to_string();
        let head = std::fs::read_to_string(dir.join("HEAD"))
            .unwrap_or_default()
            .trim()
            .to_string();
        let branch = head
            .strip_prefix("ref: refs/heads/")
            .map(|value| value.trim().to_string())
            .unwrap_or_default();
        let locked_file = dir.join("locked");
        let locked = locked_file.exists();
        let locked_reason = if locked {
            std::fs::read_to_string(&locked_file)
                .map(|value| value.trim().to_string())
                .unwrap_or_default()
        } else {
            String::new()
        };
        let gitdir_clean = tidy(&gitdir);
        let lower = gitdir_clean.to_lowercase();
        let path = if lower.ends_with("/.git") {
            gitdir_clean[..gitdir_clean.len() - 5].to_string()
        } else {
            gitdir_clean.clone()
        };
        records.push(WorktreeRecord {
            name,
            path,
            gitdir: gitdir_clean,
            head,
            branch,
            locked,
            locked_reason,
        });
    }
    records.sort_by(|a, b| a.name.cmp(&b.name));
    records
}

fn record_json(record: &WorktreeRecord) -> Value {
    json!({
        "record_name": record.name,
        "record_path": record.path,
        "gitdir": record.gitdir,
        "head": record.head,
        "branch": record.branch,
        "locked": record.locked,
        "locked_reason": record.locked_reason
    })
}

/// Parse `git worktree list --porcelain` into one object per worktree.
pub fn parse_worktree_list(text: &str) -> Vec<Value> {
    let mut rows: Vec<Value> = Vec::new();
    let mut current: Map<String, Value> = Map::new();
    let flush = |current: &mut Map<String, Value>, rows: &mut Vec<Value>| {
        if !current.is_empty() {
            rows.push(Value::Object(std::mem::take(current)));
        }
    };
    for line in text.lines() {
        let trimmed = line.trim_end();
        if trimmed.is_empty() {
            flush(&mut current, &mut rows);
            continue;
        }
        if let Some(rest) = trimmed.strip_prefix("worktree ") {
            flush(&mut current, &mut rows);
            current.insert("path".to_string(), json!(tidy(rest)));
            continue;
        }
        if let Some(rest) = trimmed.strip_prefix("HEAD ") {
            current.insert("head".to_string(), json!(rest.trim()));
            continue;
        }
        if let Some(rest) = trimmed.strip_prefix("branch ") {
            let branch = rest.trim().strip_prefix("refs/heads/").unwrap_or(rest.trim());
            current.insert("branch".to_string(), json!(branch));
            continue;
        }
        if trimmed == "detached" {
            current.insert("detached".to_string(), json!(true));
            continue;
        }
        if trimmed == "bare" {
            current.insert("bare".to_string(), json!(true));
            continue;
        }
        if trimmed == "locked" {
            current.insert("locked".to_string(), json!(true));
            current.insert("locked_reason".to_string(), json!(""));
            continue;
        }
        if let Some(rest) = trimmed.strip_prefix("locked ") {
            current.insert("locked".to_string(), json!(true));
            current.insert("locked_reason".to_string(), json!(rest.trim()));
            continue;
        }
        if trimmed == "prunable" {
            current.insert("prunable".to_string(), json!(true));
            current.insert("prunable_reason".to_string(), json!(""));
            continue;
        }
        if let Some(rest) = trimmed.strip_prefix("prunable ") {
            current.insert("prunable".to_string(), json!(true));
            current.insert("prunable_reason".to_string(), json!(rest.trim()));
            continue;
        }
    }
    flush(&mut current, &mut rows);
    rows
}

fn list_row<'a>(rows: &'a [Value], path: &str, branch: &str) -> Option<&'a Value> {
    rows.iter().find(|row| {
        let row_path = row["path"].as_str().unwrap_or("");
        let row_branch = row["branch"].as_str().unwrap_or("");
        same_path(row_path, path) || (!branch.is_empty() && row_branch == branch)
    })
}

fn worktree_path_refusal(office: &str, path: &str) -> Option<(&'static str, String)> {
    if path.trim().is_empty() || path.contains("..") || path.contains('*') || path.contains('?') {
        return Some((
            "gate-worktree-path-refused",
            format!("{path} is not a named worktree path under {office}/lives/"),
        ));
    }
    let lives = format!("{}/lives", tidy(office));
    let clean = tidy(path);
    if !clean.to_lowercase().starts_with(&(lives.to_lowercase() + "/")) {
        return Some((
            "gate-worktree-path-refused",
            format!("{clean} is not under {lives}/"),
        ));
    }
    None
}

fn map_scope_refusal(refused: &str) -> String {
    let head = refused
        .split_once(':')
        .map(|(part, _)| part.trim())
        .unwrap_or("scope-out");
    match head {
        "ticket-does-not-name-the-project"
        | "project-not-declared"
        | "project-root-unreadable"
        | "scope-file-invalid"
        | "scope-out" => head.to_string(),
        "temp-path-refused" => crate::tempguard::REFUSAL.to_string(),
        _ => "scope-out".to_string(),
    }
}

fn map_agents_refusal(refused: &str) -> String {
    let head = refused
        .split_once(':')
        .map(|(part, _)| part.trim())
        .unwrap_or("agents-not-read");
    if head.starts_with("agents-") {
        head.to_string()
    } else {
        "agents-not-read".to_string()
    }
}

fn state_answer(
    code: &str,
    detail: impl Into<String>,
    path: &str,
    branch: &str,
    ticket: &str,
    worktrees_before: &[Value],
    count_before: usize,
    state_before: &Value,
) -> Value {
    json!({
        "held": false,
        "refusal": code,
        "detail": detail.into(),
        "path": tidy(path),
        "branch": branch,
        "ticket": ticket,
        "worktree_list_before": worktrees_before,
        "count_before": count_before,
        "state_before": state_before
    })
}

/// Remove one live worktree by branch and path, after state checks, and prove the result.
pub fn worktree_remove(path: &str, branch_raw: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() || !ticket.contains('@') {
        return refusal(
            "worktree-remove-ticket-absent",
            "no ticket with its project was named for this worktree-remove",
        );
    }
    let ticket_id = crate::ratchet::ticket_id(ticket);
    let office = crate::act::office().to_string();
    let root = PathBuf::from(&office);
    let branch = branch_name(branch_raw);
    if ticket_id.is_empty() {
        return json!({
            "held": false,
            "refusal": "worktree-remove-ticket-absent",
            "detail": "no ticket id was named for this worktree-remove",
            "path": tidy(path),
            "branch": branch,
            "ticket": ticket
        });
    }
    let ticket_candidates = [
        root.join("tickets").join(format!("{ticket_id}.md")),
        root.join("tickets").join("archive").join(format!("{ticket_id}.md")),
        root.join("lives/ruan/remove-declared-tree/tickets").join(format!("{ticket_id}.md")),
    ];
    let mut ticket_found: Option<(PathBuf, String)> = None;
    for candidate in &ticket_candidates {
        if let Ok(text) = std::fs::read_to_string(candidate) {
            if !text.trim().is_empty() {
                ticket_found = Some((candidate.clone(), text));
                break;
            }
        }
    }
    let Some((ticket_path, ticket_text)) = ticket_found else {
        return json!({
            "held": false,
            "refusal": "worktree-remove-ticket-absent",
            "detail": format!("ticket file for {ticket_id} was not readable in the office ticket folders"),
            "ticket": ticket,
            "ticket_id": ticket_id,
            "path": tidy(path),
            "branch": branch,
            "searched": ticket_candidates.iter().map(|p| tidy_path(p)).collect::<Vec<String>>()
        });
    };
    let resolved = match crate::act::inside(path, ticket) {
        Ok(target) => target,
        Err(refused) => {
            let code = map_scope_refusal(&refused);
            return refusal(&code, refused);
        }
    };
    let resolved_text = tidy_path(&resolved);
    if let Err(refused) = crate::act::agents_gate(&root, ticket) {
        let code = map_agents_refusal(&refused);
        return refusal(&code, refused);
    }
    if let Some((code, detail)) = worktree_path_refusal(&office, path) {
        return refusal(code, detail);
    }
    if !ticket_text.contains(&branch) {
        return json!({
            "held": false,
            "refusal": "gate-worktree-branch-unlisted",
            "detail": format!("{branch} is not named in ticket {ticket_id}"),
            "ticket": ticket,
            "ticket_path": tidy_path(&ticket_path),
            "path": resolved_text,
            "branch": branch
        });
    }

    let (list_ok, list_exit, list_stdout, list_stderr) =
        match git(&office, &["worktree", "list", "--porcelain"]) {
            Ok(parts) => parts,
            Err(error) => return refusal("worktree-remove-list-failed", error),
        };
    if !list_ok {
        return json!({
            "held": false,
            "refusal": "worktree-remove-list-failed",
            "detail": "git worktree list failed before removal",
            "exit": list_exit,
            "stderr": list_stderr,
            "ticket": ticket
        });
    }
    let worktrees_before = parse_worktree_list(&list_stdout);
    let count_before = worktrees_before.len();
    let records_before = scan_records(&root);
    let record = records_before
        .iter()
        .find(|record| record.branch == branch)
        .cloned();
    let Some(record) = record else {
        return json!({
            "held": false,
            "refusal": "worktree-remove-not-a-worktree",
            "detail": format!("no office worktree record holds branch {branch} under {office}/.git/worktrees"),
            "path": resolved_text,
            "branch": branch,
            "ticket": ticket,
            "worktree_list_before": worktrees_before,
            "count_before": count_before,
            "records_before": records_before.iter().map(record_json).collect::<Vec<Value>>()
        });
    };
    if !same_path(&record.path, path) || !same_path(&record.path, &resolved_text) {
        return json!({
            "held": false,
            "refusal": "worktree-remove-path-mismatch",
            "detail": format!(
                "branch {branch} is recorded at {}, not at {resolved_text}",
                record.path
            ),
            "path": resolved_text,
            "expected_path": record.path,
            "branch": branch,
            "ticket": ticket,
            "record": record_json(&record),
            "worktree_list_before": worktrees_before,
            "count_before": count_before
        });
    }

    let row_before = list_row(&worktrees_before, &record.path, &branch).cloned();
    let row_locked = row_before
        .as_ref()
        .and_then(|row| row["locked"].as_bool())
        .unwrap_or(false);
    let locked = record.locked || row_locked;
    let locked_reason = {
        let listed = row_before
            .as_ref()
            .and_then(|row| row["locked_reason"].as_str())
            .unwrap_or("")
            .to_string();
        if !listed.is_empty() {
            listed
        } else {
            record.locked_reason.clone()
        }
    };
    let dir_exists_before = Path::new(&record.path).exists();
    let branch_of_tree = if dir_exists_before {
        match git(&record.path, &["rev-parse", "--abbrev-ref", "HEAD"]) {
            Ok((true, _, out, _)) => out.trim().to_string(),
            _ => String::new(),
        }
    } else {
        String::new()
    };
    let (status_ok, status_exit, status_stdout, status_stderr) = if dir_exists_before {
        match git(&record.path, &["status", "--porcelain"]) {
            Ok((ok, exit, out, err)) => (ok, exit, out, err),
            Err(error) => (false, None, String::new(), error),
        }
    } else {
        (true, Some(0), String::new(), String::new())
    };
    let clean = status_ok && status_stdout.trim().is_empty();
    let local_ref = format!("refs/heads/{branch}");
    let (local_ok, local_exit, local_stdout, local_stderr) =
        match git(&office, &["rev-parse", "--verify", &local_ref]) {
            Ok(parts) => parts,
            Err(error) => (false, None, String::new(), error),
        };
    let local_head = if local_ok {
        local_stdout.trim().to_string()
    } else {
        String::new()
    };
    let (ls_ok, ls_exit, ls_stdout, ls_stderr) =
        match git(&office, &["ls-remote", "origin", &local_ref]) {
            Ok(parts) => parts,
            Err(error) => (false, None, String::new(), error),
        };
    let remote_head = ls_stdout.lines().find_map(|line| {
        let mut parts = line.split_whitespace();
        let head = parts.next()?;
        let name = parts.next()?;
        if name == local_ref {
            Some(head.to_string())
        } else {
            None
        }
    });
    let pushed = local_ok
        && ls_ok
        && !local_head.is_empty()
        && remote_head.as_deref() == Some(local_head.as_str());
    let prunable = !dir_exists_before
        || row_before
            .as_ref()
            .and_then(|row| row["prunable"].as_bool())
            .unwrap_or(false);
    let prunable_reason = row_before
        .as_ref()
        .and_then(|row| row["prunable_reason"].as_str())
        .unwrap_or("")
        .to_string();
    let state_before = json!({
        "path": resolved_text,
        "record": record_json(&record),
        "record_path": record.path,
        "record_name": record.name,
        "record_head": record.head,
        "record_branch": record.branch,
        "branch": branch,
        "branch_of_tree": if branch_of_tree.is_empty() { Value::Null } else { json!(branch_of_tree) },
        "directory_exists": dir_exists_before,
        "locked": locked,
        "locked_reason": if locked_reason.is_empty() { Value::Null } else { json!(locked_reason) },
        "prunable": prunable,
        "prunable_reason": if prunable_reason.is_empty() { Value::Null } else { json!(prunable_reason) },
        "clean": clean,
        "status": {
            "ok": status_ok,
            "exit": status_exit,
            "stdout": status_stdout,
            "stderr": status_stderr
        },
        "local_ref": local_ref,
        "local_head": if local_head.is_empty() { Value::Null } else { json!(local_head) },
        "local_read": { "ok": local_ok, "exit": local_exit, "stderr": local_stderr },
        "remote": "origin",
        "remote_ref": local_ref,
        "remote_head": remote_head.clone().map(Value::String).unwrap_or(Value::Null),
        "remote_ls": { "ok": ls_ok, "exit": ls_exit, "stdout": ls_stdout, "stderr": ls_stderr },
        "pushed": pushed,
        "worktree_list_before": worktrees_before,
        "count_before": count_before
    });

    if locked {
        let reason = if locked_reason.is_empty() {
            "no reason recorded".to_string()
        } else {
            locked_reason.clone()
        };
        return state_answer(
            "worktree-remove-locked",
            format!("{} is locked: {reason}", record.path),
            path,
            &branch,
            ticket,
            &worktrees_before,
            count_before,
            &state_before,
        );
    }
    if dir_exists_before && !branch_of_tree.is_empty() && branch_of_tree != branch {
        return state_answer(
            "worktree-remove-not-a-worktree",
            format!(
                "{} is on branch {branch_of_tree}, and the record names {branch}",
                record.path
            ),
            path,
            &branch,
            ticket,
            &worktrees_before,
            count_before,
            &state_before,
        );
    }
    if dir_exists_before && !status_ok {
        return state_answer(
            "worktree-remove-not-a-worktree",
            format!(
                "git status could not read {}: {}",
                record.path,
                status_stderr.trim()
            ),
            path,
            &branch,
            ticket,
            &worktrees_before,
            count_before,
            &state_before,
        );
    }
    if !clean {
        return state_answer(
            "worktree-remove-dirty",
            format!("{} has uncommitted changes", record.path),
            path,
            &branch,
            ticket,
            &worktrees_before,
            count_before,
            &state_before,
        );
    }
    if !pushed {
        let detail = if !local_ok {
            format!("branch {branch} has no local ref to compare with origin")
        } else if !ls_ok {
            format!("live remote read for {branch} failed: {}", ls_stderr.trim())
        } else if remote_head.is_none() {
            format!("branch {branch} is not on origin at {local_ref}")
        } else {
            format!(
                "branch {branch} local head {local_head} differs from origin {}",
                remote_head.unwrap_or_default()
            )
        };
        return state_answer(
            "worktree-remove-branch-unpushed",
            detail,
            path,
            &branch,
            ticket,
            &worktrees_before,
            count_before,
            &state_before,
        );
    }

    // The directory may already be gone for a prunable record. `git worktree remove` still runs
    // first. If git declines because the directory is gone, `git worktree prune` drops the record
    // alone without force; the branch and its commits are untouched.
    let (remove_ok, remove_exit, remove_stdout, remove_stderr) =
        match git(&office, &["worktree", "remove", &record.path]) {
            Ok(parts) => parts,
            Err(error) => (false, None, String::new(), error),
        };
    let mut fallback: Option<Value> = None;
    let mut effective_ok = remove_ok;
    if !remove_ok && !dir_exists_before {
        match git(&office, &["worktree", "prune", "--expire", "now"]) {
            Ok((prune_ok, prune_exit, prune_stdout, prune_stderr)) => {
                fallback = Some(json!({
                    "command": "git worktree prune --expire now",
                    "ok": prune_ok,
                    "exit": prune_exit,
                    "stdout": prune_stdout,
                    "stderr": prune_stderr
                }));
                effective_ok = prune_ok;
            }
            Err(error) => {
                fallback = Some(json!({
                    "command": "git worktree prune --expire now",
                    "ok": false,
                    "stderr": error
                }));
            }
        }
    }

    let (list2_ok, list2_exit, list2_stdout, list2_stderr) =
        match git(&office, &["worktree", "list", "--porcelain"]) {
            Ok(parts) => parts,
            Err(error) => (false, None, String::new(), error),
        };
    let worktrees_after = if list2_ok {
        parse_worktree_list(&list2_stdout)
    } else {
        Vec::new()
    };
    let count_after = worktrees_after.len();
    let listed_after = list_row(&worktrees_after, &record.path, &branch).is_some();
    let records_after = scan_records(&root);
    let record_after = records_after
        .iter()
        .find(|row| same_path(&row.path, &record.path) || row.branch == branch)
        .cloned();
    let record_gone = record_after.is_none();
    let dir_absent = !Path::new(&record.path).exists() && !Path::new(path).exists();
    let (branch_ok, branch_exit, branch_stdout, branch_stderr) =
        match git(&office, &["rev-parse", "--verify", &local_ref]) {
            Ok(parts) => parts,
            Err(error) => (false, None, String::new(), error),
        };
    let branch_after = if branch_ok {
        branch_stdout.trim().to_string()
    } else {
        String::new()
    };
    let branch_still_present = branch_ok && !branch_after.is_empty();
    let branch_free = branch_still_present && branch_after == local_head && !listed_after;
    let held = effective_ok && list2_ok && record_gone && dir_absent && branch_free;
    json!({
        "held": held,
        "refusal": if held {
            Value::Null
        } else if !effective_ok || !list2_ok {
            json!("worktree-remove-failed")
        } else {
            json!("worktree-remove-incomplete")
        },
        "detail": if held {
            Value::Null
        } else if !effective_ok {
            json!(remove_stderr.trim())
        } else if !list2_ok {
            json!(list2_stderr.trim())
        } else {
            json!(format!(
                "record gone {record_gone}, directory absent {dir_absent}, branch free {branch_free}"
            ))
        },
        "route": "worktree-remove",
        "path": record.path,
        "branch": branch,
        "ticket": ticket,
        "ticket_path": tidy_path(&ticket_path),
        "state_before": state_before,
        "worktrees_before": worktrees_before,
        "worktree_list_before": worktrees_before,
        "count_before": count_before,
        "worktrees_after": worktrees_after,
        "worktree_list_after": worktrees_after,
        "count_after": count_after,
        "removal": {
            "command": format!("git -C {office} worktree remove {}", record.path),
            "ok": remove_ok,
            "exit": remove_exit,
            "stdout": remove_stdout,
            "stderr": remove_stderr
        },
        "fallback": fallback,
        "record_before": record_json(&record),
        "record_after": record_after.as_ref().map(record_json),
        "record_gone": record_gone,
        "directory_absent": dir_absent,
        "branch_after": if branch_after.is_empty() { Value::Null } else { json!(branch_after) },
        "branch_read": {
            "ok": branch_ok,
            "exit": branch_exit,
            "stderr": branch_stderr,
            "still_present": branch_still_present,
            "same_hash": branch_after == local_head,
            "listed_as_worktree": listed_after,
            "free": branch_free
        }
    })
}

/// Prove the list parser, path comparison, ticket refusal and path gate without touching a worktree.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let sample = "worktree F:/office/lives/ruan/a\nHEAD 111\nbranch refs/heads/ruan/a\nlocked maintenance window\n\nworktree F:/office/lives/ruan/b\nHEAD 222\nbranch refs/heads/ruan/b\nprunable gitdir file points to non-existent location\n";
    let parsed = parse_worktree_list(sample);
    let parsed_ok = parsed.len() == 2
        && parsed[0]["branch"] == "ruan/a"
        && parsed[0]["locked"] == true
        && parsed[0]["locked_reason"] == "maintenance window"
        && parsed[1]["branch"] == "ruan/b"
        && parsed[1]["prunable"] == true
        && parsed[1]["prunable_reason"] == "gitdir file points to non-existent location";
    rows.push((
        parsed_ok,
        "a-worktree-remove-parses-list-lock-and-prunable",
        format!(
            "rows {}, first lock {:?} reason {:?}, second prunable {:?} reason {:?}",
            parsed.len(),
            parsed.get(0).map(|row| &row["locked"]),
            parsed.get(0).map(|row| &row["locked_reason"]),
            parsed.get(1).map(|row| &row["prunable"]),
            parsed.get(1).map(|row| &row["prunable_reason"])
        ),
    ));
    let path_ok = same_path("F:\\Office\\lives\\ruan\\A\\", "f:/office/lives/ruan/a");
    let path_diff = !same_path("F:/office/lives/ruan/a", "F:/office/lives/ruan/b");
    rows.push((
        path_ok && path_diff,
        "a-worktree-remove-compares-paths-across-slash-and-case",
        format!("same {path_ok}, different {path_diff}"),
    ));
    let office = crate::act::office();
    let outside = worktree_path_refusal(office, "F:/agent_god_build/not-lives").map(|(code, _)| code);
    let inside = worktree_path_refusal(office, &format!("{office}/lives/ruan/build/t41-prep/fixtures/a"));
    rows.push((
        outside == Some("gate-worktree-path-refused") && inside.is_none(),
        "a-worktree-remove-refuses-a-path-outside-lives",
        format!("outside {outside:?}, inside ok {}", inside.is_none()),
    ));
    let missing_ticket = worktree_remove(
        &format!("{office}/lives/ruan/build/t41-prep/fixtures/not-a-worktree"),
        "ruan/t41-fixture-missing",
        "",
    );
    let refused = missing_ticket["refusal"] == "worktree-remove-ticket-absent";
    rows.push((
        refused,
        "a-worktree-remove-route-refuses-a-missing-ticket",
        format!("empty ticket answered refusal {:?}", missing_ticket["refusal"]),
    ));
    rows
}
