//! The rest of the life acts: list, guard and commit.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use super::parts::*;

pub fn list() -> Value {
    let mut lives: Vec<Value> = Vec::new();
    if let Ok(entries) = std::fs::read_dir(lives_root()) {
        for entry in entries.flatten() {
            let name = entry.file_name().to_string_lossy().to_string();
            if record(&name).exists() { lives.push(crate::life::check(&name)); }
        }
    }
    lives.sort_by(|l, r| l["civilian"].as_str().unwrap_or("").cmp(r["civilian"].as_str().unwrap_or("")));
    json!({ "held": true, "refusal": Value::Null, "lives": lives, "count": lives.len() })
}

/// Every act carries its life: a path named by a life act must sit inside that life worktree.
pub fn guard(name: &str, path: &str) -> Option<Value> {
    if !valid_name(name) {
        return Some(refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens"));
    }
    if !record(name).exists() {
        return Some(refused("life-absent", &format!("no life is open as {name}; open one with life --open --name {name} --ticket ...")));
    }
    let root = text_of(&tree(name));
    let candidate = if path.contains(":") { PathBuf::from(path) } else { Path::new(ROOT).join(path) };
    if !text_of(&candidate).starts_with(&format!("{root}/")) {
        return Some(refused("life-path-outside", &format!("{} is not inside {root}", text_of(&candidate))));
    }
    None
}

/// A build or output path never lives inside a life: a life is a sparse checkout of a branch, so a build
/// that grows in it is a life over its own limit. One refusal, named here, for every caller.
pub fn inside(path: &str) -> Value {
    let candidate = if path.contains(":") { PathBuf::from(path) } else { Path::new(ROOT).join(path) };
    let text = text_of(&candidate);
    if let Ok(entries) = std::fs::read_dir(lives_root()) {
        for entry in entries.flatten() {
            let root = text_of(&entry.path());
            if text == root || text.starts_with(&format!("{root}/")) {
                let name = entry.file_name().to_string_lossy().to_string();
                return refused("life-path-inside",
                               &format!("{text} is inside life {name}; a build or output path belongs outside every life"));
            }
        }
    }
    json!({ "held": true, "refusal": Value::Null, "path": text, "state": "outside-every-life" })
}

/// A commit that lands on this life branch only, over a signed claim whose root is the life worktree.
pub fn commit(name: &str, message: &str, ticket: &str, proof: &str, author: &str, email: &str, stage: &[String]) -> Value {
    if !valid_name(name) {
        return refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens");
    }
    if !record(name).exists() {
        return refused("life-absent", &format!("no life is open as {name}"));
    }
    if message.trim().is_empty() {
        return refused("life-message-absent", "a commit needs a message");
    }
    let digest = format!("blake3:{}", blake3::hash(message.as_bytes()).to_hex());
    let claim = claim_for_life_commit(name, &digest, ticket);
    if let Err(frame) = envelope_over(&claim, proof) { return frame; }
    for entry in stage {
        if entry.contains("..") {
            return refused("life-path-outside", &format!("{entry} climbs out of the life"));
        }
    }
    let dir = tree(name);
    let mut add_args: Vec<&str> = vec!["add"];
    if stage.is_empty() { add_args.push("-A"); } else {
        add_args.push("--");
        add_args.extend(stage.iter().map(String::as_str));
    }
    let (add_exit, _, add_err) = git(&dir, &add_args);
    if add_exit != Some(0) {
        return refused("git-add-failed", &add_err.lines().rev().take(2).collect::<Vec<_>>().join(" "));
    }
    let staged = git(&dir, &["diff", "--cached", "--name-only"]).1;
    let staged_count = staged.lines().filter(|line| !line.trim().is_empty()).count();
    if staged_count == 0 {
        return refused("life-nothing-staged", "git add staged no change, so there is nothing to commit");
    }
    let who = format!("user.name={author}");
    let mail = format!("user.email={email}");
    let (commit_exit, _, commit_err) = git(&dir, &["-c", who.as_str(), "-c", mail.as_str(), "commit", "-m", message]);
    if commit_exit != Some(0) {
        return refused("git-commit-failed", &commit_err.lines().rev().take(2).collect::<Vec<_>>().join(" "));
    }
    let head = git(&dir, &["rev-parse", "HEAD"]).1.trim().to_string();
    let current = git(&dir, &["branch", "--show-current"]).1.trim().to_string();
    json!({ "held": true, "refusal": Value::Null, "commit": head, "branch": current,
        "civilian": name, "worktree": dir.to_string_lossy().to_string(), "ticket": ticket,
        "message_digest": digest, "claim": claim, "staged": staged_count })
}

/// Prove each refusal fires. A check that cannot fail is not a check.
pub fn selftest() -> Vec<Value> {
    let mut rows: Vec<Value> = Vec::new();
    let bad = crate::life::open("Bad Name", "T-1@systems_orchestration_manager", "");
    rows.push(json!({ "held": bad["refusal"] == "life-name-invalid", "check": "life-refuses-a-name-that-is-not-plain", "answered": bad["refusal"] }));
    let unticketed = crate::life::open("probe-life", "", "");
    rows.push(json!({ "held": unticketed["refusal"] == "life-ticket-absent", "check": "life-needs-a-ticket", "answered": unticketed["refusal"] }));
    let unsigned = crate::life::open("probe-life", "T-1@systems_orchestration_manager", "");
    rows.push(json!({ "held": unsigned["refusal"] == "life-receipt-absent", "check": "life-needs-two-keys", "answered": unsigned["refusal"] }));
    let absent = crate::life::check("no-such-life");
    rows.push(json!({ "held": absent["refusal"] == "life-absent", "check": "a-life-that-is-not-open-is-absent", "answered": absent["refusal"] }));
    // A stale door digest is refused by name, with both digests, from the record alone: no tree, no branch,
    // no hand write. This is the row that makes the one-door rule real for every life the door ever opens.
    let probe_dir = lives_root().join("probe-mismatch");
    let _ = std::fs::create_dir_all(probe_dir.join("tree"));
    let stale = format!("{}\n", json!({ "civilian": "probe-mismatch", "branch": "life/probe-mismatch",
        "ticket": "T-1@systems_orchestration_manager", "state": "open",
        "door_digest": "blake3:0000000000000000000000000000000000000000000000000000000000000000" }));
    let _ = std::fs::write(record("probe-mismatch"), &stale);
    let stale_answer = crate::life::check("probe-mismatch");
    let _ = std::fs::remove_dir_all(&probe_dir);
    rows.push(json!({ "held": stale_answer["refusal"] == "life-door-mismatch",
        "check": "a-life-with-a-stale-door-digest-is-refused",
        "answered": stale_answer["refusal"], "detail": stale_answer["detail"] }));
    rows.push(json!({ "held": LIFE_PATHS_JOINED.contains("!/tickets/archive/"), "check": "the-sparse-set-excludes-the-archive", "answered": LIFE_PATHS_JOINED }));
    rows.push(json!({ "held": LIFE_PATHS_JOINED.contains("/tickets/") && !LIFE_PATHS_JOINED.contains(",tickets,"), "check": "every-sparse-pattern-is-anchored", "answered": LIFE_PATHS_JOINED }));
    // A build path inside a life is refused by name, from the lives root alone, so no caller needs a
    // copy of the rule; a build path outside every life is admitted with the same reading.
    let probe = lives_root().join("probe-inside");
    let _ = std::fs::create_dir_all(probe.join("tree"));
    let inside_answer = inside(&text_of(&probe.join("tree/target")));
    let outside_answer = inside("orchestration-devkit/target");
    let _ = std::fs::remove_dir_all(&probe);
    rows.push(json!({ "held": inside_answer["refusal"] == "life-path-inside",
        "check": "a-build-path-inside-a-life-is-refused", "answered": inside_answer["refusal"] }));
    rows.push(json!({ "held": outside_answer["held"] == true,
        "check": "a-build-path-outside-every-life-is-admitted", "answered": outside_answer["state"] }));
    // A life that cannot build the door is refused before work, not at compile time by the civilian.
    rows.push(json!({ "held": LIFE_PATHS_JOINED.contains("/orchestration-devkit/xattr-patch/")
        && LIFE_PATHS_JOINED.contains("/orchestration-devkit/Cargo.lock")
        && LIFE_PATHS_JOINED.contains("/orchestration-devkit/scope/"),
        "check": "the-sparse-set-carries-the-build-inputs", "answered": LIFE_PATHS_JOINED }));
    let bare = lives_root().join("probe-sparse").join("tree");
    let _ = std::fs::create_dir_all(&bare);
    let gaps = crate::life::sparse_gaps(&bare);
    let _ = std::fs::remove_dir_all(lives_root().join("probe-sparse"));
    rows.push(json!({ "held": gaps.len() == 3,
        "check": "a-sparse-set-that-cannot-build-is-named",
        "answered": gaps.join(", "), "refusal": "life-sparse-cannot-build" }));
    rows
}

pub const LIFE_PATHS_JOINED: &str = "/AGENTS.md,/orchestration-devkit/src/,/orchestration-devkit/Cargo.toml,/orchestration-devkit/Cargo.lock,/orchestration-devkit/build-family.cmd,/orchestration-devkit/xattr-patch/,/orchestration-devkit/scope/,/tickets/,!/tickets/archive/,/logs/authority/";
