// The merge gate: the family checks, the prose pin and the ticket, before any merge.
//
// The plan this repository is on refuses branch protection and rulesets (HTTP 403: "Upgrade to GitHub
// Pro or make this repository public"), so a server-side rule cannot exist. A rule that exists only in
// prose is not a gate. This arm is the gate: it refuses a merge by name, and the door is the only
// route that performs one.
//
// One input, `bootstrap`, reads one recorded row. The row names one head, one context and the scope
// `bootstrap-only`. The gate skips that one context only for that head, and it names the row in its
// result. A row that is absent, consumed, of another scope or of another head is a refusal by name.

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

/// Run the gate over one pull request. `dry` reads everything and merges nothing. `bootstrap` is the
/// office-relative path of one recorded row, or `None` for the ordinary gate.
pub fn run(pr: u32, ticket: &str, repo: &str, dry: bool, bootstrap: Option<&str>) -> Value {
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
    let head = view["headRefOid"].as_str().unwrap_or("").to_string();
    // Bootstrap-only: one recorded row, one context, one head. The skip is named in the result, and a
    // row that does not answer for this head skips nothing.
    let mut skip_context: Option<String> = None;
    let mut row_name: Option<String> = None;
    if let Some(row_path) = bootstrap {
        let row_read = crate::act::read(&format!("{office}/{row_path}"), ticket);
        if row_read["held"].as_bool() != Some(true) {
            return refused("gate-bootstrap-row-absent",
                &format!("{row_path} is not readable, so no context is skipped"));
        }
        let row_text = row_read["content"].as_str().unwrap_or("");
        let first = row_text.lines().find(|line| !line.trim().is_empty()).unwrap_or("");
        let row: Value = match serde_json::from_str(first) {
            Ok(value) => value,
            Err(error) => return refused("gate-bootstrap-row-absent",
                &format!("{row_path} is not one JSON row: {error}")),
        };
        if row["scope"].as_str() != Some("bootstrap-only") {
            return refused("gate-bootstrap-scope-refused",
                &format!("{row_path} carries scope {:?}, not bootstrap-only", row["scope"]));
        }
        if row["consumed"].as_bool() == Some(true) {
            return refused("gate-bootstrap-row-consumed",
                &format!("{row_path} was consumed by a merge and authorises no second one"));
        }
        if row["head"].as_str() != Some(head.as_str()) {
            return refused("gate-bootstrap-head-mismatch",
                &format!("{row_path} names head {} and the pull request head is {head}",
                    row["head"].as_str().unwrap_or("no head")));
        }
        skip_context = row["context"].as_str().map(str::to_string);
        row_name = Some(row_path.to_string());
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
        if state != "SUCCESS" && Some(&name) != skip_context.as_ref() {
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
    let digest = format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex());
    if dry {
        return json!({"held": true, "gate": "dry", "pr": pr, "head": head, "checks": seen,
            "prose_pin": PROSE_PIN, "report_digest": digest,
            "bootstrap_row": row_name, "bootstrap_context": skip_context, "bootstrap_head": head});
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
        "bootstrap_row": row_name, "bootstrap_context": skip_context, "bootstrap_head": head,
        "merge_stdout": merged["stdout"].as_str().unwrap_or("").trim(),
    })
}
