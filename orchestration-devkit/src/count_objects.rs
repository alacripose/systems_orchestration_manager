//! Read-only repository object counts and a live remote reading.
//!
//! `run` refuses `git count-objects`, so the numbers never reached a ticket. This route calls the
//! read-only git command itself, splits loose, packed, prune-packable and garbage, and reads
//! `ls-remote` from the server rather than trusting a stale remote-tracking ref.
use serde_json::{json, Value};
use std::path::Path;
use std::process::Command;

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

/// Parse the `key: value` lines that `git count-objects -v` prints.
pub fn parse(text: &str) -> Value {
    let mut map = serde_json::Map::new();
    for line in text.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let Some((key, value)) = trimmed.split_once(':') else {
            continue;
        };
        let name = key.trim().replace('-', "_");
        let raw = value.trim();
        if let Ok(number) = raw.parse::<u64>() {
            map.insert(name, json!(number));
        } else {
            map.insert(name, json!(raw));
        }
    }
    Value::Object(map)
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

/// Return the object counts and the live `ls-remote` reading for one repository.
pub fn count_objects(repo: &str, remote: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() || !ticket.contains('@') {
        return refusal("act-not-ticketed", "count-objects is an act and needs a ticket with its project");
    }
    let resolved = match crate::act::inside(repo, ticket) {
        Ok(path) => path,
        Err(refused) => {
            let head = refused.split_once(':').map(|(part, _)| part.trim()).unwrap_or("scope-out").to_string();
            let code = match head.as_str() {
                "ticket-does-not-name-the-project" | "project-not-declared" | "project-root-unreadable"
                | "scope-file-invalid" | "scope-out" => head.clone(),
                _ => "scope-out".to_string(),
            };
            return refusal(&code, refused);
        }
    };
    let repo_text = resolved.display().to_string().replace('\\', "/");
    if !Path::new(&repo_text).join(".git").exists() {
        return json!({
            "held": false,
            "refusal": "count-objects-not-a-repository",
            "path": repo_text,
            "detail": format!("{repo_text} holds no .git directory or file"),
            "ticket": ticket
        });
    }
    let (count_ok, count_exit, count_stdout, count_stderr) = match git(&repo_text, &["count-objects", "-v"]) {
        Ok(parts) => parts,
        Err(error) => return refusal("count-objects-failed", error),
    };
    if !count_ok {
        return json!({
            "held": false,
            "refusal": "count-objects-failed",
            "path": repo_text,
            "exit": count_exit,
            "stderr": count_stderr,
            "ticket": ticket
        });
    }
    let counts = parse(&count_stdout);
    let (ls_ok, ls_exit, ls_stdout, ls_stderr) = match git(&repo_text, &["ls-remote", "--heads", remote]) {
        Ok(parts) => parts,
        Err(error) => (false, None, String::new(), error),
    };
    let refs: Vec<Value> = ls_stdout
        .lines()
        .filter_map(|line| {
            let mut parts = line.split_whitespace();
            let head = parts.next()?;
            let name = parts.next()?;
            Some(json!({ "head": head, "ref": name }))
        })
        .collect();
    let local_head = git(&repo_text, &["rev-parse", "--abbrev-ref", "HEAD"])
        .map(|(_, _, out, _)| out.trim().to_string())
        .unwrap_or_default();
    let held = ls_ok;
    json!({
        "held": held,
        "refusal": if held { Value::Null } else { json!("count-objects-ls-remote-failed") },
        "path": repo_text,
        "repository": repo_text,
        "loose": counts.get("count").cloned().unwrap_or(Value::Null),
        "packed": counts.get("in_pack").cloned().unwrap_or(Value::Null),
        "prune_packable": counts.get("prune_packable").cloned().unwrap_or(Value::Null),
        "garbage": counts.get("garbage").cloned().unwrap_or(Value::Null),
        "counts": counts,
        "count_objects": {
            "command": format!("git -C {repo_text} count-objects -v"),
            "exit": count_exit,
            "stdout": count_stdout,
            "stderr": count_stderr
        },
        "remote": remote,
        "ls_remote": {
            "held": ls_ok,
            "refusal": if ls_ok { Value::Null } else { json!("count-objects-ls-remote-failed") },
            "exit": ls_exit,
            "refs": refs,
            "stdout": ls_stdout,
            "stderr": ls_stderr,
            "stdout_digest": format!("blake3:{}", blake3::hash(ls_stdout.as_bytes()).to_hex())
        },
        "head": local_head,
        "ticket": ticket
    })
}

/// Prove the count parser and the non-repository refusal without reading a real repository.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let sample = "count: 7\nsize: 28\nin-pack: 12\npacks: 1\nsize-pack: 96\nprune-packable: 2\ngarbage: 3\nsize-garbage: 6\n";
    let parsed = parse(sample);
    let split = parsed.get("count") == Some(&json!(7))
        && parsed.get("in_pack") == Some(&json!(12))
        && parsed.get("prune_packable") == Some(&json!(2))
        && parsed.get("garbage") == Some(&json!(3));
    rows.push((
        split,
        "a-count-objects-parse-splits-loose-packed-prune-garbage",
        format!(
            "loose {:?}, packed {:?}, prune-packable {:?}, garbage {:?}",
            parsed.get("count"), parsed.get("in_pack"),
            parsed.get("prune_packable"), parsed.get("garbage")
        ),
    ));
    let office = crate::act::office();
    let not_repo = format!("{office}/probes");
    let answer = count_objects(&not_repo, "origin", "T-PROBE-0001 agents=probe@systems_orchestration_manager");
    let refused = answer["refusal"].as_str() == Some("count-objects-not-a-repository");
    rows.push((
        refused,
        "a-count-objects-route-refuses-a-non-repository",
        format!("non-repository answered refusal {:?} at {not_repo}", answer["refusal"]),
    ));
    rows
}
