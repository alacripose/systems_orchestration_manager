// The merge gate: the family checks, the prose pin and the ticket, before any merge.
//
// The plan this repository is on refuses branch protection and rulesets (HTTP 403: "Upgrade to GitHub
// Pro or make this repository public"), so a server-side rule cannot exist. A rule that exists only in
// prose is not a gate. This arm is the gate: it refuses a merge by name, and the door is the only
// route that performs one.

use serde_json::{json, Value};

/// The gate of record, pinned by commit sha in ci.yml. A gate that takes its pin from the file it
/// checks is the only way a moved pin is visible.
const PROSE_PIN: &str = "3de8be73c521526792cc28bd4ebb726b8dbbe13e";

/// The six contexts the CI of record reports. A pull request missing any one of them has not been
/// checked, and a missing check is not a pass.
const REQUIRED: [&str; 6] = [
    "build and test",
    "ratchet (window refusals)",
    "prose gate (pinned)",
    "secrets gate",
    "path rule",
    "write door",
];

fn refused(code: &str, detail: &str) -> Value {
    json!({"held": false, "code": code, "refusal": code, "detail": detail})
}

/// Run the gate over one pull request. `dry` reads everything and merges nothing.
pub fn run(pr: u32, ticket: &str, repo: &str, dry: bool) -> Value {
    let office = crate::act::office();
    let id = crate::ratchet::ticket_id(ticket);
    let ticket_path = format!("{office}/tickets/{id}.md");
    let ticket_read = crate::act::read(&ticket_path, ticket);
    if ticket_read["held"].as_bool() != Some(true) {
        return refused("gate-ticket-absent", &format!("{ticket_path} is not readable, so the merge has no window"));
    }
    let ticket_text = ticket_read["content"].as_str().unwrap_or("");
    if !ticket_text.contains("| 5. Authorized roots") {
        return refused("gate-ticket-absent", &format!("{ticket_path} carries no clause 17 table"));
    }
    let ci_path = format!("{office}/.github/workflows/ci.yml");
    let ci_read = crate::act::read(&ci_path, ticket);
    if ci_read["held"].as_bool() != Some(true) {
        return refused("gate-prose-pin-moved", &format!("{ci_path} is not readable"));
    }
    let ci_text = ci_read["content"].as_str().unwrap_or("");
    if !ci_text.contains(PROSE_PIN) {
        return refused("gate-prose-pin-moved", &format!("ci.yml does not carry the prose pin {PROSE_PIN}"));
    }
    if !ci_text.contains("      - main") {
        return refused("gate-main-not-triggered", "ci.yml does not run on a pull request to main");
    }
    let out = crate::act::run_with_timeout(
        "gh",
        &[
            "pr".to_string(), "view".to_string(), pr.to_string(),
            "--json".to_string(), "state,baseRefName,headRefOid,mergeable,statusCheckRollup".to_string(),
            "-R".to_string(), repo.to_string(),
        ],
        ticket,
        Some(180_000),
    );
    if out["held"].as_bool() != Some(true) {
        return refused("gate-gh-refused", &format!("gh answered {}", out["refusal"].as_str().unwrap_or("no code")));
    }
    let text = out["stdout"].as_str().unwrap_or("");
    let view: Value = match serde_json::from_str(text) {
        Ok(value) => value,
        Err(error) => return refused("gate-gh-unreadable", &format!("gh pr view answered bytes that are not JSON: {error}")),
    };
    if view["baseRefName"].as_str() != Some("main") {
        return refused("gate-not-to-main", &format!("the pull request targets {}", view["baseRefName"]));
    }
    if view["state"].as_str() != Some("OPEN") {
        return refused("gate-not-open", &format!("the pull request is {}", view["state"]));
    }
    let rows = view["statusCheckRollup"].as_array().cloned().unwrap_or_default();
    let mut seen: Vec<String> = Vec::new();
    let mut red: Vec<String> = Vec::new();
    for row in rows {
        let name = row["name"].as_str().or(row["context"].as_str()).unwrap_or("").to_string();
        let state = row["conclusion"].as_str().or(row["state"].as_str()).unwrap_or("").to_string();
        if name.is_empty() || !REQUIRED.contains(&name.as_str()) {
            continue;
        }
        seen.push(name.clone());
        if state != "SUCCESS" {
            red.push(format!("{name}={state}"));
        }
    }
    let missing: Vec<&str> = REQUIRED
        .iter()
        .copied()
        .filter(|name| !seen.iter().any(|counted| counted == name))
        .collect();
    if !missing.is_empty() {
        return refused("gate-checks-absent", &format!("the pull request carries no result for {missing:?}"));
    }
    if !red.is_empty() {
        return refused("gate-check-red", &format!("{red:?}"));
    }
    let head = view["headRefOid"].as_str().unwrap_or("").to_string();
    let digest = format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex());
    if dry {
        return json!({"held": true, "gate": "dry", "pr": pr, "head": head, "checks": seen,
            "prose_pin": PROSE_PIN, "report_digest": digest});
    }
    let merged = crate::act::run_with_timeout(
        "gh",
        &["pr".to_string(), "merge".to_string(), pr.to_string(), "--merge".to_string(), "-R".to_string(), repo.to_string()],
        ticket,
        Some(300_000),
    );
    if merged["held"].as_bool() != Some(true) {
        return refused("gate-merge-refused", &format!("gh pr merge answered {}", merged["refusal"].as_str().unwrap_or("no code")));
    }
    json!({
        "held": true, "gate": "held", "pr": pr, "head": head, "checks": seen,
        "prose_pin": PROSE_PIN, "report_digest": digest,
        "merge_stdout": merged["stdout"].as_str().unwrap_or("").trim(),
    })
}
