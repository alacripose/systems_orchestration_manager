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

/// The register both lane refusals are written to, so a reader can find the evidence by name.
pub const LEDGER: &str = "logs/authority/2026-12-12-lane-index-and-commit.jsonl";

/// A life commit may not carry a deletion of a tracked path the ticket does not name.
pub const DELETES_REFUSAL: &str = "commit-deletes-outside-ticket";

/// A lane whose index lost a tracked path was opened wrong, and no commit may paper over that.
pub const INDEX_REFUSAL: &str = "life-index-not-whole";

/// The deletions in a `git diff --cached --name-status` reading that the ticket does not name.
///
/// A deletion is a change to a tracked path, and a life commit carries only what the ticket names. A
/// named folder admits every path under it, so a ticket that names `tickets/` may replace the archive.
pub fn deletions_outside_ticket(name_status: &str, stage: &[String]) -> Vec<String> {
    let mut out: Vec<String> = Vec::new();
    for line in name_status.lines() {
        let mut parts = line.split('\t');
        let kind = parts.next().unwrap_or("");
        let path = parts.next().unwrap_or("");
        if path.is_empty() || !kind.starts_with('D') {
            continue;
        }
        let named = stage.iter().any(|entry| {
            let entry = entry.trim_end_matches('/');
            entry == path || path.starts_with(&format!("{entry}/"))
        });
        if !named {
            out.push(path.to_string());
        }
    }
    out
}

/// A commit that lands on this life branch only, over a signed claim whose root is the life worktree.
pub fn commit(name: &str, message: &str, ticket: &str, proof: &str, author: &str, email: &str, stage: &[String],
              carrier: &str, carrier_email: &str, author_row: &str) -> Value {
    // **A carrier is a second identity, and it needs the row that names the author.** Without that row a
    // commit would record a carrier with nobody carried, which is a false record wearing two names.
    if !carrier.trim().is_empty() {
        if author_row.trim().is_empty() {
            return refused("carrier-without-author-row",
                "a carrier needs --author-row naming the row that names the author");
        }
        let row_text = std::fs::read_to_string(Path::new(ROOT).join(author_row))
            .or_else(|_| std::fs::read_to_string(author_row));
        match row_text {
            Ok(text) if text.contains(author) => {}
            Ok(_) => return refused("carrier-without-author-row",
                &format!("{author_row} does not name {author}")),
            Err(error) => return refused("carrier-without-author-row",
                &format!("{author_row}: {error}")),
        }
    }
    if !valid_name(name) {
        return refused("life-name-invalid", "a life name is lower case letters, digits and single hyphens");
    }
    if !record(name).exists() {
        return refused("life-absent", &format!("no life is open as {name}"));
    }
    if message.trim().is_empty() {
        return refused("life-message-absent", "a commit needs a message");
    }
    let (author, email) = match crate::gate::resolve_identity(name, author, email, author_row) {
        Ok(pair) => pair,
        Err(frame) => return frame,
    };
    let digest = format!("blake3:{}", blake3::hash(message.as_bytes()).to_hex());
    let claim = claim_for_life_commit(name, &digest, ticket);
    if let Err(frame) = envelope_over(&claim, proof) { return frame; }
    for entry in stage {
        if entry.contains("..") {
            return refused("life-path-outside", &format!("{entry} climbs out of the life"));
        }
    }
    let dir = tree(name);
    // A path the ticket names is staged even when the sparse set leaves it off the disk: the ticket is
    // the authority for what this commit carries, and a sparse rule is not a refusal.
    let mut add_args: Vec<&str> = vec!["add", "--sparse"];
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
    // **A commit carries only what the ticket stages.** A path the ticket does not name that would land
    // as a deletion is refused by name, and unstaged again, so the lane is left as the act found it.
    let name_status = git(&dir, &["diff", "--cached", "--name-status"]).1;
    let deletions = deletions_outside_ticket(&name_status, stage);
    if !deletions.is_empty() {
        for path in &deletions {
            let _ = git(&dir, &["restore", "--staged", "--", path.as_str()]);
        }
        return json!({ "held": false, "code": DELETES_REFUSAL, "refusal": DELETES_REFUSAL,
            "register": LEDGER, "deletes": deletions, "named_by_ticket": stage,
            "detail": format!("{} tracked paths would land as deletions the ticket does not name: {}",
                deletions.len(), deletions.iter().take(5).cloned().collect::<Vec<_>>().join(", ")) });
    }
    let who = format!("user.name={author}");
    let mail = format!("user.email={email}");
    // Two identities when a carrier is named: the author line is the writer, the committer line is the
    // carrier. One identity when it is not, so a commit that carries nothing keeps its old shape.
    let (commit_exit, _, commit_err) = if carrier.trim().is_empty() {
        let mut args: Vec<&str> = vec!["-c", who.as_str(), "-c", mail.as_str(), "commit", "-m", message];
        if !stage.is_empty() { args.push("--"); args.extend(stage.iter().map(String::as_str)); }
        git(&dir, &args)
    } else {
        let author_flag = format!("{author} <{email}>");
        let cwho = format!("user.name={carrier}");
        let cmail = format!("user.email={carrier_email}");
        let mut args: Vec<&str> = vec!["-c", cwho.as_str(), "-c", cmail.as_str(), "commit", "--author", author_flag.as_str(), "-m", message];
        if !stage.is_empty() { args.push("--"); args.extend(stage.iter().map(String::as_str)); }
        git(&dir, &args)
    };
    if commit_exit != Some(0) {
        return refused("git-commit-failed", &commit_err.lines().rev().take(2).collect::<Vec<_>>().join(" "));
    }
    let head = git(&dir, &["rev-parse", "HEAD"]).1.trim().to_string();
    let current = git(&dir, &["branch", "--show-current"]).1.trim().to_string();
    json!({ "held": true, "refusal": Value::Null, "commit": head, "branch": current,
        "civilian": name, "worktree": dir.to_string_lossy().to_string(), "ticket": ticket,
        "message_digest": digest, "claim": claim, "staged": staged_count,
        "author": author, "author_email": email, "carrier": carrier, "carrier_email": carrier_email,
        "author_row": author_row })
}

/// Prove each refusal fires. A check that cannot fail is not a check.
pub fn selftest() -> Vec<Value> {
    let mut rows: Vec<Value> = Vec::new();
    // Derived from the set the door opens with: one list, so a row cannot pass on a stale copy.
    let life_paths_joined = crate::life::LIFE_PATHS.join(",");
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
    rows.push(json!({ "held": life_paths_joined.contains("!/tickets/archive/"), "check": "the-sparse-set-excludes-the-archive", "answered": life_paths_joined }));
    rows.push(json!({ "held": life_paths_joined.contains("/tickets/") && !life_paths_joined.contains(",tickets,"), "check": "every-sparse-pattern-is-anchored", "answered": life_paths_joined }));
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
    rows.push(json!({ "held": life_paths_joined.contains("/orchestration-devkit/xattr-patch/")
        && life_paths_joined.contains("/orchestration-devkit/Cargo.lock")
        && life_paths_joined.contains("/orchestration-devkit/scope/"),
        "check": "the-sparse-set-carries-the-build-inputs", "answered": life_paths_joined }));
    let bare = lives_root().join("probe-sparse").join("tree");
    let _ = std::fs::create_dir_all(&bare);
    let gaps = crate::life::sparse_gaps(&bare);
    let _ = std::fs::remove_dir_all(lives_root().join("probe-sparse"));
    // A deletion the ticket does not name is refused; a deletion inside a folder it names is admitted.
    let sample = "D\torchestration-devkit/src/life.rs\nM\ttickets/T-RUAN-0007.md";
    let unnamed: Vec<String> = vec!["tickets/T-RUAN-0007.md".to_string()];
    let caught = deletions_outside_ticket(sample, &unnamed);
    rows.push(json!({ "held": caught.len() == 1 && caught[0] == "orchestration-devkit/src/life.rs",
        "check": "a-life-commit-refuses-a-deletion-the-ticket-does-not-name",
        "answered": caught.join(","), "refusal": DELETES_REFUSAL, "register": LEDGER }));
    let named_dir: Vec<String> = vec!["orchestration-devkit/src/".to_string()];
    rows.push(json!({ "held": deletions_outside_ticket(sample, &named_dir).is_empty(),
        "check": "a-deletion-inside-a-folder-the-ticket-names-is-admitted",
        "answered": deletions_outside_ticket(sample, &named_dir).join(",") }));
    rows.push(json!({ "held": gaps.len() == 3,
        "check": "a-sparse-set-that-cannot-build-is-named",
        "answered": gaps.join(", "), "refusal": "life-sparse-cannot-build" }));
    // A carrier is a second identity with a row behind it. Named without that row, or with a row that
    // does not name the writer, the commit refuses by name and records nothing.
    let no_row = commit("orla-office", "probe", "T-1@systems_orchestration_manager", "", "Nell",
        "nell@family", &[], "Orla", "orla@family", "");
    rows.push(json!({ "held": no_row["refusal"] == "carrier-without-author-row",
        "check": "a-carrier-without-the-authors-row-is-refused", "answered": no_row["refusal"] }));
    let wrong_row = commit("orla-office", "probe", "T-1@systems_orchestration_manager", "", "Nobody",
        "nobody@family", &[], "Orla", "orla@family",
        "logs/authority/2026-12-12-orla-carrier-field-proof.md");
    rows.push(json!({ "held": wrong_row["refusal"] == "carrier-without-author-row",
        "check": "a-carrier-whose-row-does-not-name-the-writer-is-refused",
        "answered": wrong_row["refusal"] }));
    // Commit identity: no silent default. An absent identity and a row that names another civilian refuse by name.
    let absent_identity = crate::gate::resolve_identity("", "", "", "");
    let absent_code = absent_identity.as_ref().err()
        .and_then(|frame| frame["refusal"].as_str()).unwrap_or("").to_string();
    rows.push(json!({ "held": absent_code == "commit-author-absent",
        "check": "commit-identity-refuses-absent-flags-without-author-row",
        "answered": absent_code }));
    let row_identity = crate::gate::resolve_identity("ruan", "", "", "");
    let resolved = match row_identity {
        Ok((author, mail)) => format!("{author} <{mail}>"),
        Err(_) => String::new(),
    };
    rows.push(json!({ "held": resolved == "Ruan <ruan@family>",
        "check": "commit-identity-uses-the-roster-row-naming-the-civilian",
        "answered": resolved }));
    let wrong_civilian = crate::gate::resolve_identity("ruan", "", "",
        "{\"key\":\"maren\",\"name\":\"Maren\",\"email\":\"maren@family\"}");
    let wrong_code = wrong_civilian.as_ref().err()
        .and_then(|frame| frame["refusal"].as_str()).unwrap_or("").to_string();
    rows.push(json!({ "held": wrong_code == "commit-author-row-mismatch",
        "check": "commit-identity-refuses-an-author-row-that-names-another-civilian",
        "answered": wrong_code }));
    let forbidden = crate::gate::resolve_identity("", "Buffy", "buffy@family", "");
    let forbidden_code = forbidden.as_ref().err()
        .and_then(|frame| frame["refusal"].as_str()).unwrap_or("").to_string();
    rows.push(json!({ "held": forbidden_code == "commit-author-forbidden",
        "check": "commit-identity-refuses-a-forbidden-ghost-identity",
        "answered": forbidden_code }));
    rows
}

