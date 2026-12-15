//! Check a life against its record, the one door, its branch and the office fixture.
use serde_json::{json, Value};
use std::path::Path;
use super::parts::*;
fn digest_of(p: &Path) -> String {
    match std::fs::read(p) { Ok(b) => format!("blake3:{}", blake3::hash(&b).to_hex()), Err(_) => "absent".into() }
}
/// The recursive size of a directory: one act answers what a disk question used to need by hand.
fn dir_bytes(dir: &Path) -> u64 {
    let mut total = 0u64; let mut stack = vec![dir.to_path_buf()];
    while let Some(p) = stack.pop() {
        if let Ok(es) = std::fs::read_dir(&p) { for e in es.flatten() {
            let m = match e.metadata() { Ok(m) => m, Err(_) => continue };
            if m.is_dir() { stack.push(e.path()) } else { total += m.len() }
        }}
    }
    total
}
pub fn check(name: &str) -> Value {
    if !valid_name(name) {
        return refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens");
    }
    let text = match std::fs::read_to_string(record(name)) {
        Ok(t) => t,
        Err(e) => return refused("life-absent", &format!("{}: {e}", record(name).display())),
    };
    let row: Value = match serde_json::from_str(&text) {
        Ok(r) => r,
        Err(_) => return refused("life-absent", "the life record is not a JSON row"),
    };
    // One door, one binary. This is judged first, from the record alone, before any tree or branch is
    // read: the selftest builds a record with a stale digest and needs no other fixture to see it fire.
    // The door's own bytes are the answering binary. When the recorded office path holds no file, the
    // digest of the running image is what this door is, so a stale record is still judged by name.
    let door_now = {
        let recorded = digest_of(&super::open_life::office_door());
        if recorded != "absent" {
            recorded
        } else {
            match std::env::current_exe() {
                Ok(image) => digest_of(&image),
                Err(_) => "absent".to_string(),
            }
        }
    };
    let door_recorded = row["door_digest"].as_str().unwrap_or("absent").to_string();
    if door_recorded != "absent" && door_now != "absent" && door_recorded != door_now {
        return refused("life-door-mismatch", &format!("the life recorded {door_recorded}, the office binary is {door_now}; the life must re-open on the one door"));
    }
    let runs_office_door = door_recorded == door_now && door_now != "absent";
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
    let life_bytes = dir_bytes(&lives_root().join(name));
    json!({ "held": true, "refusal": Value::Null, "civilian": row["civilian"],
        "branch": expected, "worktree": tree(name).to_string_lossy().to_string(),
        "build": build(name).to_string_lossy().to_string(), "ticket": row["ticket"],
        "head": head, "staged": staged.lines().filter(|l| !l.trim().is_empty()).count(),
        "state": row["state"], "open_ms": row["open_ms"], "clone_ms": row["clone_ms"],
        "sparse_ms": row["sparse_ms"], "checkout_ms": row["checkout_ms"],
        "sparse_files": row["sparse_files"], "index_total": row["index_total"],
        "door_digest": door_now, "door_recorded": door_recorded,
        "runs_office_door": runs_office_door,
        "private_binary": build(name).join("devkit-example.exe").exists(),
        "life_bytes": life_bytes, "under_10mb": life_bytes < 10_485_760,
        "fixture_matches": digest_of(&tree(name).join("AGENTS.md")) == digest_of(&Path::new(ROOT).join("AGENTS.md")) })
}
