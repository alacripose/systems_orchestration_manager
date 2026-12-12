//! Open a life with a resume, and check it.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use super::parts::*;
use super::LIFE_PATHS;

fn digest_of(path: &Path) -> String {
    match std::fs::read(path) {
        Ok(bytes) => format!("blake3:{}", blake3::hash(&bytes).to_hex()),
        Err(_) => "absent".to_string(),
    }
}

fn count_files(dir: &Path) -> usize {
    let mut count = 0usize;
    let mut stack: Vec<PathBuf> = vec![dir.to_path_buf()];
    while let Some(path) = stack.pop() {
        if let Ok(entries) = std::fs::read_dir(&path) {
            for entry in entries.flatten() {
                if entry.file_name() == ".git" { continue; }
                match entry.metadata() {
                    Ok(meta) if meta.is_dir() => stack.push(entry.path()),
                    Ok(_) => count += 1,
                    Err(_) => {}
                }
            }
        }
    }
    count
}

/// A tree or a branch with no record is a half-open life: the door was killed before the record.
pub fn open(name: &str, ticket: &str, proof: &str) -> Value {
    if !valid_name(name) {
        return refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens");
    }
    if ticket.trim().is_empty() || !ticket.contains("@") {
        return refused("life-ticket-absent", "a life carries a ticket with its project, as T-... @project");
    }
    if record(name).exists() {
        return refused("life-already-open", &format!("{} already holds a record", record(name).display()));
    }
    let claim = claim_for_life(name, ticket);
    let verified = match envelope_over(&claim, proof) {
        Ok(verified) => verified,
        Err(frame) => return frame,
    };
    let branch_name = branch(name);
    let (exists, _, _) = git(Path::new(ROOT), &["rev-parse", "--verify", branch_name.as_str()]);
    let resumed = if exists == Some(0) || tree(name).exists() { clear_half_open(name) } else { Vec::new() };
    if let Err(error) = std::fs::create_dir_all(lives_root().join(name)) {
        return refused("life-worktree-failed", &format!("{}", error));
    }
    let started = std::time::Instant::now();
    let tree_text = tree(name).to_string_lossy().to_string();
    // A shared clone from the local office path, not a file:// URL: the URL form packs the whole history.
    let source = ROOT.to_string();
    let args = ["clone", "--no-checkout", "--shared", "--single-branch", source.as_str(), tree_text.as_str()];
    let (clone_exit, _, clone_err) = git(Path::new(ROOT), &args);
    if clone_exit != Some(0) {
        return refused("life-worktree-failed", &clone_err.lines().rev().take(3).collect::<Vec<_>>().join(" "));
    }
    let mut sparse: Vec<&str> = vec!["sparse-checkout", "set", "--no-cone", "--"];
    sparse.extend(LIFE_PATHS.iter().copied());
    let (sparse_exit, _, sparse_err) = git(&tree(name), &sparse);
    if sparse_exit != Some(0) {
        let why = sparse_err.lines().rev().take(2).collect::<Vec<_>>().join(" ");
        return refused("life-worktree-failed", &format!("sparse-checkout: {why}"));
    }
    let (out_exit, _, out_err) = git(&tree(name), &["checkout", "--quiet", "-b", branch_name.as_str()]);
    if out_exit != Some(0) {
        let why = out_err.lines().rev().take(2).collect::<Vec<_>>().join(" ");
        return refused("life-worktree-failed", &format!("checkout: {why}"));
    }
    // The office AGENTS.md is a working file the office index hides, so the clone gets the committed blob.
    // A life carries the office fixture itself, and records both digests, or the ratchet refuses every write.
    let office_fixture = Path::new(ROOT).join("AGENTS.md");
    let life_fixture = tree(name).join("AGENTS.md");
    let fixture_copied = std::fs::copy(&office_fixture, &life_fixture).is_ok();
    let open_ms = started.elapsed().as_millis() as u64;
    if let Err(error) = std::fs::create_dir_all(build(name)) {
        return refused("life-worktree-failed", &format!("{}", error));
    }
    let head = git(&tree(name), &["rev-parse", "HEAD"]).1.trim().to_string();
    let index_total = git(&tree(name), &["ls-files"]).1.lines().filter(|l| !l.trim().is_empty()).count();
    let sparse_files = count_files(&tree(name));
    let row = json!({
        "schema": "popit.family-life/1", "civilian": name, "branch": branch_name,
        "worktree": tree_text, "build": build(name).to_string_lossy().to_string(),
        "ticket": ticket, "head_at_open": head, "sparse_paths": LIFE_PATHS,
        "sparse_files": sparse_files, "index_total": index_total, "open_ms": open_ms,
        "fixture_digest": digest_of(&life_fixture),
        "office_fixture_digest": digest_of(&office_fixture),
        "fixture_copied": fixture_copied, "resumed": resumed,
        "state": if resumed.is_empty() { "open" } else { "resumed" },
        "claim": claim, "verified": verified,
    });
    if let Err(error) = std::fs::write(record(name), format!("{}\n", row)) {
        return refused("life-worktree-failed", &format!("{}", error));
    }
    row
}

pub fn check(name: &str) -> Value {
    if !valid_name(name) {
        return refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens");
    }
    let text = match std::fs::read_to_string(record(name)) {
        Ok(text) => text,
        Err(error) => return refused("life-absent", &format!("{}: {error}", record(name).display())),
    };
    let row: Value = match serde_json::from_str(&text) {
        Ok(row) => row,
        Err(_) => return refused("life-absent", "the life record is not a JSON row"),
    };
    if !tree(name).is_dir() {
        return refused("life-absent", "the life worktree is gone");
    }
    let current = git(&tree(name), &["branch", "--show-current"]).1.trim().to_string();
    let expected = branch(name);
    if current != expected {
        return refused("life-branch-mismatch", &format!("the worktree is on {current}, not on {expected}"));
    }
    let head = git(&tree(name), &["rev-parse", "HEAD"]).1.trim().to_string();
    let staged = git(&tree(name), &["diff", "--cached", "--name-only"]).1;
    let life_fixture = tree(name).join("AGENTS.md");
    let office_fixture = Path::new(ROOT).join("AGENTS.md");
    json!({
        "held": true, "refusal": Value::Null, "civilian": row["civilian"],
        "branch": expected, "worktree": tree(name).to_string_lossy().to_string(),
        "build": build(name).to_string_lossy().to_string(), "ticket": row["ticket"],
        "head": head, "staged": staged.lines().filter(|l| !l.trim().is_empty()).count(),
        "state": row["state"], "open_ms": row["open_ms"],
        "sparse_files": row["sparse_files"], "index_total": row["index_total"],
        "fixture_digest": digest_of(&life_fixture),
        "office_fixture_digest": digest_of(&office_fixture),
        "fixture_matches": digest_of(&life_fixture) == digest_of(&office_fixture),
    })
}
