//! Open a life with a resume. The timings say what the open costs, stage by stage.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use std::time::Instant;
use super::parts::*;
use super::LIFE_PATHS;
fn digest_of(p: &Path) -> String {
    match std::fs::read(p) { Ok(b) => format!("blake3:{}", blake3::hash(&b).to_hex()), Err(_) => "absent".into() }
}
/// The office binary is the one door. A life runs it and never a copy of it.
pub fn office_door() -> PathBuf {
    Path::new(ROOT).join("orchestration-devkit/target/release/devkit-example.exe")
}
/// What a compile needs and the sparse set does not carry. Empty means the life can build the door.
pub fn sparse_gaps(root: &Path) -> Vec<&'static str> {
    super::BUILD_INPUTS
        .iter()
        .copied()
        .filter(|relative| !root.join(relative).exists())
        .collect()
}

fn count_files(dir: &Path) -> usize {
    let mut n = 0; let mut s = vec![dir.to_path_buf()];
    while let Some(p) = s.pop() {
        if let Ok(es) = std::fs::read_dir(&p) { for e in es.flatten() {
            if e.file_name() == ".git" { continue; }
            let m = match e.metadata() { Ok(m) => m, Err(_) => continue };
            if m.is_dir() { s.push(e.path()) } else { n += 1 }
        }}
    }
    n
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
    // One door, one binary: a life that built its own copy is the pattern this ticket refactors away.
    let private = build(name).join("devkit-example.exe");
    if private.exists() {
        return refused("life-private-build", &format!("{} is a private copy of the office binary; a life runs {} instead", text_of(&private), text_of(&office_door())));
    }
    let claim = claim_for_life(name, ticket);
    let verified = match envelope_over(&claim, proof) { Ok(v) => v, Err(f) => return f };
    let branch_name = branch(name);
    let (exists, _, _) = git(Path::new(ROOT), &["rev-parse", "--verify", branch_name.as_str()]);
    let resumed = if exists == Some(0) || tree(name).exists() { clear_half_open(name) } else { Vec::new() };
    if let Err(e) = std::fs::create_dir_all(lives_root().join(name)) {
        return refused("life-worktree-failed", &format!("{}", e));
    }
    let t = Instant::now();
    let tree_text = tree(name).to_string_lossy().to_string();
    // A shared clone from the local office path, not a file:// URL: the URL form packs the whole history.
    let source = ROOT.to_string();
    let args = ["clone", "--no-checkout", "--shared", "--single-branch", source.as_str(), tree_text.as_str()];
    let (cx, _, ce) = git(Path::new(ROOT), &args);
    if cx != Some(0) {
        return refused("life-worktree-failed", &ce.lines().rev().take(3).collect::<Vec<_>>().join(" "));
    }
    let clone_ms = t.elapsed().as_millis() as u64;
    let t = Instant::now();
    let mut sparse: Vec<&str> = vec!["sparse-checkout", "set", "--no-cone", "--"];
    sparse.extend(LIFE_PATHS.iter().copied());
    // Every crate the manifest points at, so a build input is declared once, in Cargo.toml.
    let crates = crate::life::path_dependencies();
    sparse.extend(crates.iter().map(String::as_str));
    let (sx, _, se) = git(&tree(name), &sparse);
    if sx != Some(0) {
        return refused("life-worktree-failed", &format!("sparse-checkout: {}", se.lines().rev().take(2).collect::<Vec<_>>().join(" ")));
    }
    let sparse_ms = t.elapsed().as_millis() as u64;
    // update-ref plus read-tree -mu writes the sparse paths once, without stat-ing the whole 4579 entry index.
    let t = Instant::now();
    // A lane starts from the trunk, never from whatever branch the office happens to have checked out:
    // the trunk is what the lane merges into, and the checked-out branch may not carry the modules its
    // own main.rs calls. The trunk is `main` on the source, then the source's default branch.
    let trunk = ["refs/heads/main", "refs/remotes/origin/main"]
        .iter()
        .find_map(|reference| {
            let (exit, out, _) = git(Path::new(ROOT), &["rev-parse", "--verify", reference]);
            if exit == Some(0) { Some(out.trim().to_string()) } else { None }
        });
    let head_commit = match trunk {
        Some(sha) => sha,
        None => git(&tree(name), &["rev-parse", "HEAD"]).1.trim().to_string(),
    };
    let ref_name = format!("refs/heads/{branch_name}");
    let _ = git(&tree(name), &["update-ref", ref_name.as_str(), head_commit.as_str()]);
    let (hx, _, he) = git(&tree(name), &["symbolic-ref", "HEAD", ref_name.as_str()]);
    let (ux, _, ue) = if hx == Some(0) { git(&tree(name), &["read-tree", "-mu", "HEAD"]) } else { (Some(1), String::new(), he) };
    if ux != Some(0) {
        return refused("life-worktree-failed", &format!("read-tree: {}", ue.lines().rev().take(2).collect::<Vec<_>>().join(" ")));
    }
    let checkout_ms = t.elapsed().as_millis() as u64;
    // **A life whose sparse set cannot build the door is refused here, by name, before any work.**
    // The third civilian to meet this fault found it at compile time; this is the one rule instead.
    let gaps = sparse_gaps(&tree(name));
    if !gaps.is_empty() {
        let _ = clear_half_open(name);
        return refused(
            "life-sparse-cannot-build",
            &format!(
                "the sparse set leaves {} out, so this life cannot build the door; add the path to LIFE_PATHS",
                gaps.join(", ")
            ),
        );
    }
    // The office AGENTS.md is a working file the office index hides, so the clone gets the committed blob.
    let t = Instant::now();
    let office_fixture = Path::new(ROOT).join("AGENTS.md");
    let life_fixture = tree(name).join("AGENTS.md");
    let fixture_copied = std::fs::copy(&office_fixture, &life_fixture).is_ok();
    let fixture_ms = t.elapsed().as_millis() as u64;
    let open_ms = clone_ms + sparse_ms + checkout_ms + fixture_ms;
    // A life holds no binary. It holds the digest of the one door it runs.
    let door_digest = digest_of(&office_door());
    let mut door_text = false;
    if std::fs::create_dir_all(build(name)).is_ok() {
        door_text = std::fs::write(build(name).join("door-digest.txt"), format!("{door_digest}\n")).is_ok();
    }
    let head = git(&tree(name), &["rev-parse", "HEAD"]).1.trim().to_string();
    let index_total = git(&tree(name), &["ls-files"]).1.lines().filter(|l| !l.trim().is_empty()).count();
    let sparse_files = count_files(&tree(name));
    let row = json!({
        "schema": "popit.family-life/1", "civilian": name, "branch": branch_name,
        "worktree": tree_text, "build": build(name).to_string_lossy().to_string(),
        "ticket": ticket, "head_at_open": head, "sparse_paths": LIFE_PATHS,
        "sparse_files": sparse_files, "index_total": index_total, "open_ms": open_ms,
        "clone_ms": clone_ms, "sparse_ms": sparse_ms, "checkout_ms": checkout_ms,
        "fixture_ms": fixture_ms, "fixture_digest": digest_of(&life_fixture),
        "office_fixture_digest": digest_of(&office_fixture),
        "fixture_copied": fixture_copied, "resumed": resumed,
        "door_digest": door_digest, "door_digest_written": door_text,
        "runs_office_door": true,
        "state": if resumed.is_empty() { "open" } else { "resumed" },
        "claim": claim, "verified": verified,
    });
    if let Err(e) = std::fs::write(record(name), format!("{}\n", row)) {
        return refused("life-worktree-failed", &format!("{}", e));
    }
    row
}
