// The three verbs the door was missing, and the reason each exists.
//
// Ala, 2026-12-13: *"not putting in tickets or branches for things I say"*, and Buffy's ruling one hundred twenty:
// *"The door refused `run --program` on the PWA and you started it by shell. That is a bypass."* Both are the same
// fault: a route that works was reached around the door because the door had no route of its own. This file is that
// route, and the suite case `a-server-starts-only-through-the-door` holds it:
//
//   - `ticket` is the bootstrap write, named. It takes the ticket body on standard input and writes it through
//     `act::write_bytes_with_proof`, so the bytes still carry a proof and still leave a row.
//   - `issue` opens a GitHub issue from a signed claim, so a ticket that names an issue and an issue that names a
//     ticket are both made by the door rather than by a shell.
//   - `server` starts a declared family server by ticket, with its own proof envelope. A program that is not declared
//     in `orchestration-devkit/servers.json` is `server-not-declared`, and a start with no ticket is refused before
//     any process is created.
use serde_json::{json, Value};

/// The declared servers: name, program, arguments, port and health route. A server that is not here cannot be started
/// by this verb, which is the whole point: the list is the register, and a register entry is a claim a reader can check.
pub const SERVERS_FILE: &str = "orchestration-devkit/servers.json";

fn office_path(rel: &str) -> std::path::PathBuf {
    std::path::PathBuf::from(crate::act::office()).join(rel)
}

/// A declared program lives in the office or in one of its projects. The test is on the reported path, so a program
/// copied into a scratch folder is refused by name rather than started.
fn inside_office(path: &std::path::Path) -> bool {
    let text = path.to_string_lossy().replace('\\', "/").to_lowercase();
    text.contains("/systems_orchestration_manager/")
}

fn declared(name: &str) -> Option<Value> {
    let text = std::fs::read_to_string(office_path(SERVERS_FILE)).ok()?;
    let value: Value = serde_json::from_str(&text).ok()?;
    if value.get("schema").and_then(Value::as_str) != Some("popit.devkit-servers/1") {
        return None;
    }
    value
        .get("servers")
        .and_then(Value::as_array)?
        .iter()
        .find(|row| row.get("name").and_then(Value::as_str) == Some(name))
        .cloned()
}

fn names() -> Vec<String> {
    let mut out = Vec::new();
    if let Ok(text) = std::fs::read_to_string(office_path(SERVERS_FILE)) {
        if let Ok(value) = serde_json::from_str::<Value>(&text) {
            if let Some(rows) = value.get("servers").and_then(Value::as_array) {
                for row in rows {
                    if let Some(name) = row.get("name").and_then(Value::as_str) {
                        out.push(name.to_string());
                    }
                }
            }
        }
    }
    out.sort();
    out
}

/// A proof is judged on its own terms before anything is started: a start with no ticket is refused first, then a
/// start with no proof, then a proof that is malformed, unsigned, or signed over another act.
fn judge_proof(claim: &str, ticket: &str, proof: &str) -> Option<Value> {
    if ticket.trim().is_empty() {
        return Some(json!({ "held": false, "refusal": "act-not-ticketed: a start is an act and needs a ticket", "claim": claim }));
    }
    if proof.trim().is_empty() {
        return Some(json!({ "held": false, "refusal": "receipt-absent", "claim": claim }));
    }
    let envelope: crate::envelope::Envelope = match serde_json::from_str(proof) {
        Ok(envelope) => envelope,
        Err(error) => return Some(json!({ "held": false, "refusal": "envelope-malformed", "detail": error.to_string(), "claim": claim })),
    };
    if let Err(code) = crate::envelope::verify(&envelope) {
        return Some(json!({ "held": false, "refusal": code, "claim": claim }));
    }
    if envelope.claim != claim {
        return Some(json!({ "held": false, "refusal": "receipt-not-this-act", "claim": claim, "signed": envelope.claim }));
    }
    None
}

/// `ticket --write <path> --ticket <id> --proof <envelope>`: the bootstrap write, named, with the body on stdin.
pub fn ticket_write(path: &str, bytes: &[u8], ticket: &str, proof: &str) -> Value {
    if !path.starts_with("tickets/") || !path.ends_with(".md") {
        return json!({ "held": false, "refusal": "ticket-path-refused", "path": path,
                       "detail": "a ticket lives at tickets/<id>-<slug>.md" });
    }
    crate::act::write_bytes_with_proof(path, bytes, ticket, proof)
}

/// `issue --repo owner/name --title <line> --body <file> --ticket <id> --proof <envelope>`: one issue, from a signed
/// claim, so the ticket-to-issue pair is made by the door.
pub fn issue_create(repo: &str, title: &str, body_path: &str, ticket: &str, proof: &str) -> Value {
    let claim = format!("issue-create|{repo}|{title}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    if !repo.contains('/') || repo.split('/').count() != 2 {
        return json!({ "held": false, "refusal": "issue-repo-malformed", "repo": repo });
    }
    let token_path = office_path("secret/github.token");
    let token = match std::fs::read_to_string(&token_path) {
        Ok(token) => token.trim().to_string(),
        Err(error) => return json!({ "held": false, "refusal": "github-token-absent",
                                     "path": token_path.to_string_lossy(), "detail": error.to_string() }),
    };
    if token.is_empty() {
        return json!({ "held": false, "refusal": "github-token-absent", "path": token_path.to_string_lossy() });
    }
    let body = match std::fs::read_to_string(office_path(body_path)) {
        Ok(body) => body,
        Err(error) => return json!({ "held": false, "refusal": "issue-body-absent", "path": body_path, "detail": error.to_string() }),
    };
    let payload = json!({ "title": title, "body": body });
    let payload_path = office_path("probes/github/issue-payload.json");
    if let Some(parent) = payload_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    if let Err(error) = std::fs::write(&payload_path, payload.to_string()) {
        return json!({ "held": false, "refusal": "issue-payload-not-written", "detail": error.to_string() });
    }
    // The request goes to GitHub over TLS with the token in a header: no plain-http fallback, and no token in a URL.
    let output = std::process::Command::new("curl")
        .args(["-sS", "--max-time", "40", "-X", "POST",
               "-H", "Accept: application/vnd.github+json",
               "-H", &format!("Authorization: Bearer {token}"),
               "-H", "X-GitHub-Api-Version: 2022-11-28",
               "-H", "Content-Type: application/json",
               "--data-binary", &format!("@{}", payload_path.to_string_lossy()),
               &format!("https://api.github.com/repos/{repo}/issues")])
        .output();
    let output = match output {
        Ok(output) => output,
        Err(error) => return json!({ "held": false, "refusal": "github-request-failed", "detail": error.to_string() }),
    };
    let text = String::from_utf8_lossy(&output.stdout).to_string();
    let parsed: Value = serde_json::from_str(&text).unwrap_or(Value::Null);
    match parsed.get("number").and_then(Value::as_u64) {
        Some(number) => json!({ "held": true, "refusal": Value::Null, "repo": repo, "number": number,
                                "url": parsed.get("html_url").cloned().unwrap_or(Value::Null),
                                "ticket": ticket, "claim": claim }),
        None => json!({ "held": false, "refusal": "github-answer-not-an-issue", "repo": repo,
                        "answer": text.chars().take(400).collect::<String>() }),
    }
}

/// issue-comment --repo owner/name --issue number --body file --ticket id --proof envelope: one comment on an existing GitHub issue from a signed claim.
///
/// Idempotent by body digest: the store at probes/github/issue-comments.json keeps each accepted body digest beside its comment id, and a second call with the same repo, issue and body digest refuses issue-comment-duplicate before any network request.
///
/// Crash-safe: the route writes a pending row with claimed_at (UTC RFC 3339 with a Z) and claim_token before the HTTP POST. A successful post marks that row done, keeps claimed_at, and carries the same claim_token back.
fn comment_store_path() -> std::path::PathBuf {
    if let Ok(custom) = std::env::var("DEVKIT_ISSUE_COMMENT_STORE") {
        let trimmed = custom.trim();
        if !trimmed.is_empty() {
            if std::path::Path::new(trimmed).is_absolute() {
                return std::path::PathBuf::from(trimmed);
            }
            return office_path(trimmed);
        }
    }
    office_path("probes/github/issue-comments.json")
}

/// A throwaway store lives under the office probes folder and never replaces the real store.
fn allowed_throwaway_store(path: &std::path::Path, real: &std::path::Path) -> bool {
    let text = path.to_string_lossy().replace('\\', "/").to_lowercase();
    let real_text = real.to_string_lossy().replace('\\', "/").to_lowercase();
    let office = crate::act::office().replace('\\', "/").to_lowercase();
    let probes = format!("{office}/probes/");
    text.starts_with(&probes) && text.ends_with(".json") && text != real_text && !text.contains("..")
}

fn civil_from_days(days_since_epoch: i64) -> (i64, u32, u32) {
    let z = days_since_epoch + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let mut year = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    if month <= 2 {
        year += 1;
    }
    (year, month as u32, day as u32)
}

fn rfc3339_utc_now() -> String {
    let seconds = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_secs())
        .unwrap_or(0);
    let days = (seconds / 86_400) as i64;
    let rest = seconds % 86_400;
    let (year, month, day) = civil_from_days(days);
    format!("{year:04}-{month:02}-{day:02}T{:02}:{:02}:{:02}Z", rest / 3_600, (rest % 3_600) / 60, rest % 60)
}

fn rfc3339_utc_valid(text: &str) -> bool {
    let bytes = text.as_bytes();
    if bytes.len() != 20 {
        return false;
    }
    if bytes[4] != b'-' || bytes[7] != b'-' || bytes[10] != b'T' || bytes[13] != b':' || bytes[16] != b':' || bytes[19] != b'Z' {
        return false;
    }
    let number = |from: usize, to: usize| -> Option<u32> {
        if !bytes[from..to].iter().all(|byte| byte.is_ascii_digit()) {
            return None;
        }
        std::str::from_utf8(&bytes[from..to]).ok()?.parse::<u32>().ok()
    };
    let year = match number(0, 4) { Some(value) => value, None => return false };
    let month = match number(5, 7) { Some(value) => value, None => return false };
    let day = match number(8, 10) { Some(value) => value, None => return false };
    let hour = match number(11, 13) { Some(value) => value, None => return false };
    let minute = match number(14, 16) { Some(value) => value, None => return false };
    let second = match number(17, 19) { Some(value) => value, None => return false };
    if year < 1970 || !(1..=12).contains(&month) || hour > 23 || minute > 59 || second > 60 {
        return false;
    }
    let leap = (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
    let last_day = match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 => if leap { 29 } else { 28 },
        _ => return false,
    };
    day >= 1 && day <= last_day
}

fn new_claim_token(repo: &str, issue: &str, body_digest: &str, ticket: &str, claimed_at: &str) -> String {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_nanos())
        .unwrap_or(0);
    let seed = format!("claim|{repo}|{issue}|{body_digest}|{ticket}|{claimed_at}|{nanos}|{}", std::process::id());
    let hex = blake3::hash(seed.as_bytes()).to_hex().to_string();
    format!("claim-{}", &hex[..32])
}

fn find_duplicate_row<'a>(store: &'a Value, repo: &str, issue: &str, body_digest: &str) -> Option<&'a Value> {
    store.get("comments").and_then(Value::as_array).and_then(|rows| {
        rows.iter().find(|row| {
            row.get("repo").and_then(Value::as_str) == Some(repo)
                && row.get("issue").and_then(Value::as_str) == Some(issue)
                && row.get("body_digest").and_then(Value::as_str) == Some(body_digest)
        })
    })
}

fn duplicate_refusal(row: &Value, repo: &str, issue: &str, body_digest: &str, claim: &str) -> Value {
    json!({
        "held": false,
        "refusal": "issue-comment-duplicate",
        "repo": repo,
        "issue": issue,
        "body_digest": body_digest,
        "existing_comment_id": row.get("comment_id").cloned().unwrap_or(Value::Null),
        "existing_url": row.get("url").cloned().unwrap_or(Value::Null),
        "existing_status": row.get("status").cloned().unwrap_or(json!("done")),
        "existing_claimed_at": row.get("claimed_at").cloned().unwrap_or(Value::Null),
        "claim": claim,
    })
}

fn load_comment_store(store_path: &std::path::Path, claim: &str) -> Result<Value, Value> {
    let mut store = match std::fs::read_to_string(store_path) {
        Ok(text) => match serde_json::from_str::<Value>(&text) {
            Ok(value) => value,
            Err(error) => return Err(json!({ "held": false, "refusal": "issue-comment-store-unreadable", "path": store_path.to_string_lossy(), "detail": error.to_string(), "claim": claim })),
        },
        Err(_) => json!({ "schema": "popit.devkit-issue-comments/1", "comments": [] }),
    };
    if !store.get("comments").map(|value| value.is_array()).unwrap_or(false) {
        store["comments"] = json!([]);
    }
    Ok(store)
}

fn save_comment_store(store_path: &std::path::Path, store: &Value, claim: &str, extra: &Value) -> Option<Value> {
    if let Some(parent) = store_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    if let Err(error) = std::fs::write(store_path, serde_json::to_string_pretty(store).unwrap_or_default() + "\n") {
        let mut refusal = json!({ "held": false, "refusal": "issue-comment-store-not-written", "path": store_path.to_string_lossy(), "detail": error.to_string(), "claim": claim });
        if let (Some(target), Some(extra_map)) = (refusal.as_object_mut(), extra.as_object()) {
            for (key, value) in extra_map {
                target.insert(key.clone(), value.clone());
            }
        }
        return Some(refusal);
    }
    None
}

/// First half of the route: refuse a duplicate row, then write a pending claim row and stop.
fn claim_pending(store_path: &std::path::Path, repo: &str, issue: &str, body_digest: &str, ticket: &str, claim: &str) -> Value {
    let mut store = match load_comment_store(store_path, claim) {
        Ok(store) => store,
        Err(refusal) => return refusal,
    };
    if let Some(row) = find_duplicate_row(&store, repo, issue, body_digest) {
        return duplicate_refusal(row, repo, issue, body_digest, claim);
    }
    let claimed_at = rfc3339_utc_now();
    let claim_token = new_claim_token(repo, issue, body_digest, ticket, &claimed_at);
    let pending = json!({
        "repo": repo,
        "issue": issue,
        "body_digest": body_digest,
        "status": "pending",
        "claimed_at": claimed_at,
        "claim_token": claim_token,
        "ticket": ticket,
    });
    if let Some(rows) = store.get_mut("comments").and_then(Value::as_array_mut) {
        rows.push(pending);
    }
    store["schema"] = json!("popit.devkit-issue-comments/1");
    if let Some(refusal) = save_comment_store(store_path, &store, claim, &json!({ "body_digest": body_digest, "claimed_at": claimed_at, "claim_token": claim_token })) {
        return refusal;
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "status": "pending",
        "repo": repo,
        "issue": issue,
        "body_digest": body_digest,
        "claimed_at": claimed_at,
        "claim_token": claim_token,
        "ticket": ticket,
        "claim": claim,
        "store": store_path.to_string_lossy(),
    })
}

/// Second half: mark the pending row with this claim token done and keep claimed_at.
fn mark_done(store_path: &std::path::Path, repo: &str, issue: &str, body_digest: &str, claim_token: &str, comment_id: u64, url: &Value, ticket: &str, claim: &str) -> Value {
    let mut store = match load_comment_store(store_path, claim) {
        Ok(store) => store,
        Err(refusal) => return refusal,
    };
    let mut marked = false;
    let mut claimed_at_preserved = false;
    let mut claimed_at_seen = Value::Null;
    let mut token_seen = false;
    if let Some(rows) = store.get_mut("comments").and_then(Value::as_array_mut) {
        if let Some(row) = rows.iter_mut().rev().find(|row| {
            row.get("repo").and_then(Value::as_str) == Some(repo)
                && row.get("issue").and_then(Value::as_str) == Some(issue)
                && row.get("body_digest").and_then(Value::as_str) == Some(body_digest)
                && row.get("claim_token").and_then(Value::as_str) == Some(claim_token)
                && row.get("status").and_then(Value::as_str).unwrap_or("done") == "pending"
        }) {
            let before = row.get("claimed_at").cloned().unwrap_or(Value::Null);
            let token_before = row.get("claim_token").cloned().unwrap_or(Value::Null);
            row["comment_id"] = json!(comment_id);
            row["url"] = url.clone();
            row["status"] = json!("done");
            claimed_at_seen = row.get("claimed_at").cloned().unwrap_or(Value::Null);
            claimed_at_preserved = !before.is_null() && claimed_at_seen == before;
            token_seen = token_before.as_str() == Some(claim_token) && row.get("claim_token").cloned().unwrap_or(Value::Null) == token_before;
            marked = true;
        }
    }
    if !marked {
        return json!({ "held": false, "refusal": "issue-comment-claim-absent", "repo": repo, "issue": issue, "body_digest": body_digest, "claim_token": claim_token, "comment_id": comment_id, "url": url, "ticket": ticket, "claim": claim });
    }
    if !rfc3339_utc_valid(claimed_at_seen.as_str().unwrap_or("")) || !claimed_at_preserved || !token_seen {
        return json!({ "held": false, "refusal": "issue-comment-claim-invalid", "repo": repo, "issue": issue, "body_digest": body_digest, "claim_token": claim_token, "claimed_at": claimed_at_seen, "claimed_at_preserved": claimed_at_preserved, "token_matches": token_seen, "ticket": ticket, "claim": claim });
    }
    store["schema"] = json!("popit.devkit-issue-comments/1");
    if let Some(refusal) = save_comment_store(store_path, &store, claim, &json!({ "comment_id": comment_id, "body_digest": body_digest })) {
        return refusal;
    }
    json!({
        "held": true,
        "refusal": Value::Null,
        "status": "done",
        "repo": repo,
        "issue": issue,
        "comment_id": comment_id,
        "url": url,
        "body_digest": body_digest,
        "claimed_at": claimed_at_seen,
        "claim_token": claim_token,
        "token_matches": token_seen,
        "claimed_at_preserved": claimed_at_preserved,
        "ticket": ticket,
        "claim": claim,
        "store": store_path.to_string_lossy(),
    })
}

pub fn issue_comment(repo: &str, issue: &str, body_path: &str, ticket: &str, proof: &str) -> Value {
    let body = match std::fs::read_to_string(office_path(body_path)) {
        Ok(body) => body,
        Err(error) => return json!({ "held": false, "refusal": "issue-body-absent", "path": body_path, "detail": error.to_string() }),
    };
    let body_digest = format!("blake3:{}", blake3::hash(body.as_bytes()).to_hex());
    let claim = format!("issue-comment|{repo}|{issue}|{body_digest}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    if !repo.contains('/') || repo.split('/').count() != 2 {
        return json!({ "held": false, "refusal": "issue-repo-malformed", "repo": repo, "claim": claim });
    }
    if issue.is_empty() || !issue.chars().all(|c| c.is_ascii_digit()) {
        return json!({ "held": false, "refusal": "issue-number-malformed", "issue": issue, "claim": claim });
    }
    let token_path = office_path("secret/github.token");
    let token = match std::fs::read_to_string(&token_path) {
        Ok(token) => token.trim().to_string(),
        Err(error) => return json!({ "held": false, "refusal": "github-token-absent", "path": token_path.to_string_lossy(), "detail": error.to_string() }),
    };
    if token.is_empty() {
        return json!({ "held": false, "refusal": "github-token-absent", "path": token_path.to_string_lossy() });
    }
    let real_store = office_path("probes/github/issue-comments.json");
    let store_path = comment_store_path();
    if std::env::var("DEVKIT_ISSUE_COMMENT_STORE").map(|value| !value.trim().is_empty()).unwrap_or(false)
        && !allowed_throwaway_store(&store_path, &real_store)
    {
        return json!({ "held": false, "refusal": "issue-comment-store-refused", "path": store_path.to_string_lossy(), "claim": claim });
    }
    let claimed = claim_pending(&store_path, repo, issue, &body_digest, ticket, &claim);
    if claimed["held"].as_bool() != Some(true) {
        return claimed;
    }
    let claim_token = claimed["claim_token"].as_str().unwrap_or("").to_string();
    let claimed_at = claimed["claimed_at"].as_str().unwrap_or("").to_string();
    let payload = json!({ "body": body });
    let payload_path = office_path("probes/github/issue-comment-payload.json");
    if let Some(parent) = payload_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    if let Err(error) = std::fs::write(&payload_path, payload.to_string()) {
        return json!({ "held": false, "refusal": "issue-comment-payload-not-written", "detail": error.to_string(), "claim": claim, "claim_token": claim_token, "claimed_at": claimed_at });
    }
    let output = std::process::Command::new("curl")
        .args(["-sS", "--max-time", "40", "-X", "POST",
               "-H", "Accept: application/vnd.github+json",
               "-H", &format!("Authorization: Bearer {token}"),
               "-H", "X-GitHub-Api-Version: 2022-11-28",
               "-H", "Content-Type: application/json",
               "--data-binary", &format!("@{}", payload_path.to_string_lossy()),
               &format!("https://api.github.com/repos/{repo}/issues/{issue}/comments")])
        .output();
    let output = match output {
        Ok(output) => output,
        Err(error) => return json!({ "held": false, "refusal": "github-request-failed", "claim": claim, "detail": error.to_string(), "claim_token": claim_token, "claimed_at": claimed_at }),
    };
    let text = String::from_utf8_lossy(&output.stdout).to_string();
    let parsed: Value = serde_json::from_str(&text).unwrap_or(Value::Null);
    let comment_id = match parsed.get("id").and_then(Value::as_u64) {
        Some(id) => id,
        None => return json!({ "held": false, "refusal": "github-answer-not-a-comment", "repo": repo, "issue": issue, "body_digest": body_digest, "claim": claim, "claim_token": claim_token, "claimed_at": claimed_at, "answer": text.chars().take(400).collect::<String>() }),
    };
    let url = parsed.get("html_url").cloned().unwrap_or(Value::Null);
    let marked = mark_done(&store_path, repo, issue, &body_digest, &claim_token, comment_id, &url, ticket, &claim);
    if marked["held"].as_bool() != Some(true) {
        return marked;
    }
    json!({ "held": true, "refusal": Value::Null, "repo": repo, "issue": issue, "comment_id": comment_id, "url": url, "body_digest": body_digest, "status": "done", "claimed_at": claimed_at, "claim_token": claim_token, "ticket": ticket, "claim": claim, "store": store_path.to_string_lossy() })
}

/// issue-comment-check --store <throwaway.json> --repo owner/name --issue number --body file --ticket id [--step claim|verify|complete|all]:
/// the route self-check against a throwaway store under the office probes folder.
///
/// `claim` writes the pending row and stops. `verify` reads the pending row back and proves the row is pending, claimed_at parses as RFC 3339, and a repeat refuses by name while the claim stays pending. `complete` marks the claim done and proves the done row carries the same claim_token. `all` runs the whole sequence in one process.
pub fn issue_comment_check(store: &str, repo: &str, issue: &str, body_path: &str, ticket: &str, step: &str, claim_token: &str, comment_id: u64, url: &str) -> Value {
    if ticket.trim().is_empty() {
        return json!({ "held": false, "refusal": "act-not-ticketed: a self-check is an act and needs a ticket" });
    }
    if repo.is_empty() || !repo.contains('/') || repo.split('/').count() != 2 {
        return json!({ "held": false, "refusal": "issue-repo-malformed", "repo": repo });
    }
    if issue.is_empty() || !issue.chars().all(|c| c.is_ascii_digit()) {
        return json!({ "held": false, "refusal": "issue-number-malformed", "issue": issue });
    }
    let real_store = office_path("probes/github/issue-comments.json");
    let store_path = if std::path::Path::new(store).is_absolute() {
        std::path::PathBuf::from(store)
    } else {
        office_path(store)
    };
    if !allowed_throwaway_store(&store_path, &real_store) {
        return json!({ "held": false, "refusal": "issue-comment-check-store-refused", "store": store_path.to_string_lossy(), "detail": "the self-check writes only to a throwaway store under the office probes folder, never the real store" });
    }
    let body = match std::fs::read_to_string(office_path(body_path)) {
        Ok(body) => body,
        Err(error) => return json!({ "held": false, "refusal": "issue-body-absent", "path": body_path, "detail": error.to_string() }),
    };
    let body_digest = format!("blake3:{}", blake3::hash(body.as_bytes()).to_hex());
    let claim = format!("issue-comment-check|{repo}|{issue}|{body_digest}|{ticket}");
    match step {
        "claim" => claim_pending(&store_path, repo, issue, &body_digest, ticket, &claim),
        "complete" | "done" => {
            if claim_token.trim().is_empty() {
                return json!({ "held": false, "refusal": "issue-comment-check-token-absent", "detail": "--claim-token is required to complete the claim" });
            }
            let target_url = if url.is_empty() {
                json!(format!("selftest://issue-comment/{issue}#{claim_token}"))
            } else {
                json!(url)
            };
            mark_done(&store_path, repo, issue, &body_digest, claim_token, comment_id.max(1), &target_url, ticket, &claim)
        }
        "verify" => {
            let store_value = match load_comment_store(&store_path, &claim) {
                Ok(store) => store,
                Err(refusal) => return refusal,
            };
            let row = store_value.get("comments").and_then(Value::as_array).and_then(|rows| {
                rows.iter().rev().find(|row| {
                    row.get("repo").and_then(Value::as_str) == Some(repo)
                        && row.get("issue").and_then(Value::as_str) == Some(issue)
                        && row.get("body_digest").and_then(Value::as_str) == Some(body_digest.as_str())
                })
            });
            let row = match row {
                Some(row) => row,
                None => return json!({ "held": false, "refusal": "issue-comment-check-row-absent", "store": store_path.to_string_lossy() }),
            };
            let status = row.get("status").and_then(Value::as_str).unwrap_or("done").to_string();
            let claimed_at = row.get("claimed_at").and_then(Value::as_str).unwrap_or("").to_string();
            let pending = status == "pending";
            let rfc = rfc3339_utc_valid(&claimed_at);
            let duplicate = find_duplicate_row(&store_value, repo, issue, &body_digest).map(|found| duplicate_refusal(found, repo, issue, &body_digest, &claim));
            let duplicate_name = duplicate.as_ref().and_then(|value| value.get("refusal")).and_then(Value::as_str).unwrap_or("").to_string();
            let duplicate_status = duplicate.as_ref().and_then(|value| value.get("existing_status")).and_then(Value::as_str).unwrap_or("").to_string();
            let refused_pending = duplicate_name == "issue-comment-duplicate" && duplicate_status == "pending";
            let all_held = pending && rfc && refused_pending;
            json!({ "held": all_held, "refusal": if all_held { Value::Null } else { json!("issue-comment-check-refused") }, "step": "verify", "store": store_path.to_string_lossy(), "status": status, "row_pending": pending, "claimed_at": claimed_at, "claimed_at_rfc3339": rfc, "claim_token": row.get("claim_token").cloned().unwrap_or(Value::Null), "duplicate_refusal": duplicate_name, "duplicate_existing_status": duplicate_status, "duplicate_refused_by_name": refused_pending, "ticket": ticket, "claim": claim })
        }
        _ => {
            let claimed = claim_pending(&store_path, repo, issue, &body_digest, ticket, &claim);
            if claimed["held"].as_bool() != Some(true) {
                return claimed;
            }
            let token = claimed["claim_token"].as_str().unwrap_or("").to_string();
            let claimed_at = claimed["claimed_at"].as_str().unwrap_or("").to_string();
            let store_value = match load_comment_store(&store_path, &claim) {
                Ok(store) => store,
                Err(refusal) => return refusal,
            };
            let row = store_value.get("comments").and_then(Value::as_array).and_then(|rows| {
                rows.iter().rev().find(|row| row.get("claim_token").and_then(Value::as_str) == Some(token.as_str()))
            });
            let (row_pending, readback_claimed_at, rfc) = match row {
                Some(row) => {
                    let value = row.get("claimed_at").and_then(Value::as_str).unwrap_or("").to_string();
                    { let rfc_ok = rfc3339_utc_valid(&value); (row.get("status").and_then(Value::as_str) == Some("pending"), value, rfc_ok) }
                }
                None => (false, String::new(), false),
            };
            let duplicate = find_duplicate_row(&store_value, repo, issue, &body_digest).map(|found| duplicate_refusal(found, repo, issue, &body_digest, &claim));
            let duplicate_name = duplicate.as_ref().and_then(|value| value.get("refusal")).and_then(Value::as_str).unwrap_or("").to_string();
            let duplicate_status = duplicate.as_ref().and_then(|value| value.get("existing_status")).and_then(Value::as_str).unwrap_or("").to_string();
            let duplicate_pending = duplicate_name == "issue-comment-duplicate" && duplicate_status == "pending";
            let selftest_url = json!(format!("selftest://issue-comment/{issue}#{token}"));
            let done = mark_done(&store_path, repo, issue, &body_digest, &token, comment_id.max(1), &selftest_url, ticket, &claim);
            let done_held = done["held"].as_bool() == Some(true);
            let done_status = done.get("status").and_then(Value::as_str) == Some("done");
            let token_carried = done.get("claim_token").and_then(Value::as_str) == Some(token.as_str());
            let claimed_at_preserved = done.get("claimed_at_preserved").and_then(Value::as_bool) == Some(true);
            let claimed_at_same = done.get("claimed_at").and_then(Value::as_str) == Some(claimed_at.as_str());
            let all_held = row_pending && rfc && duplicate_pending && done_held && done_status && token_carried && claimed_at_preserved && claimed_at_same;
            json!({ "held": all_held, "refusal": if all_held { Value::Null } else { json!("issue-comment-check-refused") }, "step": "all", "store": store_path.to_string_lossy(), "repo": repo, "issue": issue, "body_digest": body_digest, "claim_token": token, "claimed_at": claimed_at, "row_pending": row_pending, "readback_claimed_at": readback_claimed_at, "claimed_at_rfc3339": rfc, "duplicate_refusal": duplicate_name, "duplicate_existing_status": duplicate_status, "duplicate_refused_by_name": duplicate_pending, "done_status": done.get("status").cloned().unwrap_or(Value::Null), "done_claim_token": done.get("claim_token").cloned().unwrap_or(Value::Null), "done_token_matches": token_carried, "claimed_at_preserved": claimed_at_preserved, "done_claimed_at": done.get("claimed_at").cloned().unwrap_or(Value::Null), "comment_id": done.get("comment_id").cloned().unwrap_or(Value::Null), "url": done.get("url").cloned().unwrap_or(Value::Null), "ticket": ticket, "claim": claim })
        }
    }
}

/// `server --start <name> --ticket <id> --proof <envelope>`: one declared family server, started by the door.
pub fn server_start(name: &str, ticket: &str, proof: &str) -> Value {
    let claim = format!("server-start|{name}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    let row = match declared(name) {
        Some(row) => row,
        None => return json!({ "held": false, "refusal": "server-not-declared", "name": name, "declared": names() }),
    };
    let program = row.get("program").and_then(Value::as_str).unwrap_or("").to_string();
    let path = std::path::Path::new(&program);
    if !path.is_file() {
        return json!({ "held": false, "refusal": "server-program-absent", "program": program });
    }
    if !inside_office(path) {
        return json!({ "held": false, "refusal": "server-program-outside-office", "program": program });
    }
    let mut args: Vec<String> = Vec::new();
    if let Some(rows) = row.get("args").and_then(Value::as_array) {
        for item in rows {
            if let Some(word) = item.as_str() {
                args.push(word.to_string());
            }
        }
    }
    // The server's own streams are redirected to a file under logs/servers, because a child that keeps the door's
    // stdout open makes the door look like it never returned: measured 2026-12-13, the first start hung the caller.
    let log_dir = office_path("logs/servers");
    let _ = std::fs::create_dir_all(&log_dir);
    let log_path = log_dir.join(format!("{name}.log"));
    let mut command = std::process::Command::new(&program);
    command.args(&args).stdin(std::process::Stdio::null());
    match std::fs::File::create(&log_path) {
        Ok(file) => {
            if let Ok(out) = file.try_clone() {
                command.stdout(std::process::Stdio::from(out));
            }
            if let Ok(err) = file.try_clone() {
                command.stderr(std::process::Stdio::from(err));
            }
        }
        Err(_) => {
            command.stdout(std::process::Stdio::null());
            command.stderr(std::process::Stdio::null());
        }
    }
    let child = command.spawn();
    match child {
        Ok(child) => {
            let pid = child.id();
            // The child is kept running by the operating system; this verb does not wait, because a server that
            // the door waits on is a server nobody can call.
            std::mem::forget(child);
            json!({ "held": true, "refusal": Value::Null, "name": name, "program": program, "args": args,
                    "pid": pid, "port": row.get("port").cloned().unwrap_or(Value::Null),
                    "health": row.get("health").cloned().unwrap_or(Value::Null), "log": log_path.to_string_lossy(), "ticket": ticket,
                    "started_by": "devkit-example server --start", "claim": claim })
        }
        Err(error) => json!({ "held": false, "refusal": "server-start-failed", "program": program, "detail": error.to_string() }),
    }
}

/// The suite case that holds this route: a start with no ticket and a start with no proof are both refused, the
/// register reads, and every declared program is a file that exists.
pub fn guards() -> Vec<(bool, &'static str, String)> {
    let no_ticket = server_start("basement-chat", "", "");
    let no_proof = server_start("basement-chat", "GATE-0000 x@y", "");
    let unknown = declared("no-such-family-server");
    let rows = names();
    let mut absent: Vec<String> = Vec::new();
    for name in &rows {
        if let Some(row) = declared(name) {
            let program = row.get("program").and_then(Value::as_str).unwrap_or("");
            if !std::path::Path::new(program).is_file() {
                absent.push(name.clone());
            }
        }
    }
    let case = (
        no_ticket.get("refusal").and_then(Value::as_str).map(|code| code.starts_with("act-not-ticketed")).unwrap_or(false)
            && no_proof.get("refusal").and_then(Value::as_str) == Some("receipt-absent")
            && unknown.is_none()
            && absent.is_empty(),
        "a-server-starts-only-through-the-door",
        format!("no ticket answered {:?}, no proof answered {:?}, {} declared server(s), programs absent {:?}",
                no_ticket.get("refusal"), no_proof.get("refusal"), rows.len(), absent),
    );
    vec![case]
}

fn install_digest(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

fn install_target_allowed(target: &str) -> bool {
    let path = if std::path::Path::new(target).is_absolute() {
        std::path::PathBuf::from(target)
    } else {
        office_path(target)
    };
    if path.components().any(|part| matches!(part, std::path::Component::ParentDir)) {
        return false;
    }
    let text = path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/").to_lowercase();
    text.contains("/orchestration-devkit/target/release/")
}

pub fn install(source: &str, target: &str, ticket: &str, proof: &str, expect_digest: &str) -> Value {
    let claim = format!("install|{source}|{target}|{expect_digest}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    install_core_for(source, target, expect_digest, false, ticket)
}

fn install_core_for(source: &str, target: &str, expect_digest: &str, simulate_copy_mismatch: bool, ticket: &str) -> Value {
    if !install_target_allowed(target) {
        return json!({
            "held": false,
            "refusal": "install-target-refused",
            "target": target,
            "detail": "a target must live under orchestration-devkit/target/release/",
        });
    }
    let source_path = if std::path::Path::new(source).is_absolute() {
        std::path::PathBuf::from(source)
    } else {
        office_path(source)
    };
    let target_path = if std::path::Path::new(target).is_absolute() {
        std::path::PathBuf::from(target)
    } else {
        office_path(target)
    };
    let target_text = target_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let pending_text = format!("{target_text}.pending");
    let previous_text = format!("{target_text}.previous");
    let pending_path = std::path::PathBuf::from(&pending_text);
    let previous_path = std::path::PathBuf::from(&previous_text);
    if previous_path.exists() {
        let previous_digest = std::fs::read(&previous_path)
            .map(|bytes| install_digest(&bytes))
            .unwrap_or_else(|_| "unreadable".to_string());
        return json!({
            "held": false,
            "refusal": "install-stale-backup",
            "target": target_text,
            "stale_backup": previous_text,
            "previous_path": previous_text,
            "previous_digest": previous_digest,
            "detail": "a stale backup exists beside the target; the swap did not start and the backup stayed untouched",
        });
    }

    let source_bytes = match std::fs::read(&source_path) {
        Ok(bytes) => bytes,
        Err(error) => return json!({
            "held": false,
            "refusal": "install-source-absent",
            "source": source,
            "detail": error.to_string(),
        }),
    };
    let source_digest = install_digest(&source_bytes);
    if !expect_digest.is_empty() && expect_digest != source_digest {
        return json!({
            "held": false,
            "refusal": "install-source-digest-mismatch",
            "source": source,
            "source_digest": source_digest,
            "expect_digest": expect_digest,
            "target": target,
            "detail": "the expected digest differs; the target was not touched",
        });
    }
    if let Err(error) = std::fs::write(&pending_path, &source_bytes) {
        return json!({
            "held": false,
            "refusal": "install-copy-failed",
            "pending": pending_text,
            "detail": error.to_string(),
        });
    }
    if simulate_copy_mismatch {
        let mut broken = source_bytes.clone();
        if let Some(first) = broken.first_mut() {
            *first ^= 0xff;
        }
        let _ = std::fs::write(&pending_path, &broken);
    }
    let pending_bytes = match std::fs::read(&pending_path) {
        Ok(bytes) => bytes,
        Err(error) => {
            let _ = std::fs::remove_file(&pending_path);
            return json!({
                "held": false,
                "refusal": "install-copy-mismatch",
                "source_digest": source_digest,
                "pending": pending_text,
                "detail": format!("the pending file could not be read back: {error}"),
            });
        }
    };
    let pending_digest = install_digest(&pending_bytes);
    if pending_digest != source_digest {
        let _ = std::fs::remove_file(&pending_path);
        return json!({
            "held": false,
            "refusal": "install-copy-mismatch",
            "source_digest": source_digest,
            "pending_digest": pending_digest,
            "pending": pending_text,
            "target": target_text,
            "detail": "the pending copy did not match the source; pending removed and target unchanged",
        });
    }
    if let Err(error) = std::fs::rename(&target_path, &previous_path) {
        let _ = std::fs::remove_file(&pending_path);
        return json!({
            "held": false,
            "refusal": "install-rename-refused",
            "stage": "target-to-previous",
            "live_door": "unchanged",
            "source_digest": source_digest,
            "installed_digest": Value::Null,
            "previous_path": previous_text,
            "restore_available": false,
            "detail": format!("the target was left unchanged: {error}"),
        });
    }
    if let Err(error) = std::fs::rename(&pending_path, &target_path) {
        let restored = std::fs::rename(&previous_path, &target_path).is_ok();
        let _ = std::fs::remove_file(&pending_path);
        return json!({
            "held": false,
            "refusal": "install-rename-refused",
            "stage": "pending-to-target",
            "live_door": if restored { "unchanged" } else { "restore-failed" },
            "source_digest": source_digest,
            "installed_digest": Value::Null,
            "previous_path": previous_text,
            "restore_available": previous_path.is_file(),
            "detail": format!("the target was {}: {error}", if restored { "restored and left unchanged" } else { "not restored" }),
        });
    }

    let installed_bytes = std::fs::read(&target_path).unwrap_or_default();
    let installed_digest = install_digest(&installed_bytes);
    let marker_path = target_path.ancestors().skip(1).find(|part| part.file_name().map(|name| name == "orchestration-devkit").unwrap_or(false)).map(|part| part.join("devkit-marker.json")).unwrap_or_else(|| office_path("orchestration-devkit/devkit-marker.json"));
    let marker_text = marker_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let marker_digest = std::fs::read(&marker_path)
        .map(|bytes| install_digest(&bytes))
        .unwrap_or_else(|_| "absent".to_string());
    json!({
        "held": true,
        "refusal": Value::Null,
        "source": source,
        "target": target_text,
        "source_digest": source_digest,
        "installed_digest": installed_digest,
        "previous_path": previous_text,
        "marker_path": marker_text,
        "marker_digest": marker_digest,
        "restore_available": previous_path.is_file(),
        "detail": "installed byte-exact; previous file retained as a stale backup",
        "ticket": ticket,
    })
}

fn recover_target_allowed(target: &str) -> bool {
    let path = if std::path::Path::new(target).is_absolute() {
        std::path::PathBuf::from(target)
    } else {
        office_path(target)
    };
    if path.components().any(|part| matches!(part, std::path::Component::ParentDir)) {
        return false;
    }
    let text = path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/").to_lowercase();
    text.contains("/systems_orchestration_manager/")
}

pub fn recover(target: &str, ticket: &str, proof: &str) -> Value {
    let claim = format!("recover|{target}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    recover_core(target)
}

fn recover_core(target: &str) -> Value {
    recover_core_for(target, true)
}

fn recover_core_for(target: &str, apply: bool) -> Value {
    if !recover_target_allowed(target) {
        return json!({
            "held": false,
            "refusal": "recover-target-refused",
            "target": target,
            "detail": "a recovery target must live under the office root",
        });
    }
    let target_path = if std::path::Path::new(target).is_absolute() {
        std::path::PathBuf::from(target)
    } else {
        office_path(target)
    };
    let target_text = target_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let backup_text = format!("{target_text}.previous");
    let backup_path = std::path::PathBuf::from(&backup_text);
    let target_exists = target_path.exists();
    let backup_exists = backup_path.exists();
    if target_exists && !target_path.is_file() {
        return json!({
            "held": false,
            "refusal": "recover-target-not-file",
            "target": target_text,
            "detail": "the target path exists but is not a file",
        });
    }
    if backup_exists && !backup_path.is_file() {
        return json!({
            "held": false,
            "refusal": "recover-backup-not-file",
            "target": target_text,
            "backup_path": backup_text,
            "detail": "the deterministic backup path exists but is not a file",
        });
    }

    if !target_exists && !backup_exists {
        return json!({
            "held": false,
            "refusal": "recover-source-absent",
            "target": target_text,
            "backup_path": backup_text,
            "detail": "the target and its deterministic backup are both absent",
        });
    }
    if target_exists && backup_exists {
        let target_digest = std::fs::read(&target_path).map(|bytes| install_digest(&bytes)).unwrap_or_else(|_| "unreadable".to_string());
        let backup_digest = std::fs::read(&backup_path).map(|bytes| install_digest(&bytes)).unwrap_or_else(|_| "unreadable".to_string());
        return json!({
            "held": true,
            "refusal": Value::Null,
            "action": "stale-backup-left",
            "recovered": false,
            "target": target_text,
            "target_digest": target_digest,
            "backup_path": backup_text,
            "stale_backup": backup_text,
            "stale_digest": backup_digest,
            "detail": "the target is present and the backup is stale; the target stayed untouched",
        });
    }
    if target_exists && !backup_exists {
        let target_digest = std::fs::read(&target_path).map(|bytes| install_digest(&bytes)).unwrap_or_else(|_| "unreadable".to_string());
        return json!({
            "held": true,
            "refusal": Value::Null,
            "action": "clean-noop",
            "recovered": false,
            "target": target_text,
            "target_digest": target_digest,
            "backup_path": backup_text,
            "backup_present": false,
            "detail": "clean state; target present and no backup; nothing to do",
        });
    }
    let backup_bytes = match std::fs::read(&backup_path) {
        Ok(bytes) => bytes,
        Err(error) => return json!({
            "held": false,
            "refusal": "recover-backup-unreadable",
            "target": target_text,
            "backup_path": backup_text,
            "detail": error.to_string(),
        }),
    };
    let backup_digest = install_digest(&backup_bytes);
    if !apply {
        return json!({
            "held": true,
            "refusal": Value::Null,
            "action": "restored-from-backup",
            "recovered": false,
            "target": target_text,
            "target_digest": "absent",
            "backup_path": backup_text,
            "backup_digest": backup_digest,
            "backup_present": true,
            "detail": "dry read: the backup would be renamed to the target",
        });
    }
    if let Err(error) = std::fs::rename(&backup_path, &target_path) {
        return json!({
            "held": false,
            "refusal": "recover-rename-refused",
            "target": target_text,
            "backup_path": backup_text,
            "backup_digest": backup_digest,
            "detail": format!("the backup stayed untouched: {error}"),
        });
    }
    let target_digest = std::fs::read(&target_path).map(|bytes| install_digest(&bytes)).unwrap_or_else(|_| "unreadable".to_string());
    json!({
        "held": true,
        "refusal": Value::Null,
        "action": "restored-from-backup",
        "recovered": true,
        "target": target_text,
        "target_digest": target_digest,
        "backup_path": backup_text,
        "backup_digest": backup_digest,
        "backup_present": false,
        "detail": "restored the target from the deterministic backup",
    })
}

pub fn swap(source: &str, target: &str, candidate: &str, ticket: &str, proof: &str) -> Value {
    let source = if source.trim().is_empty() { "F:/agent_god_build/targets/office/release/devkit-example.exe" } else { source };
    let target = if target.trim().is_empty() { "orchestration-devkit/target/release/devkit-example.exe" } else { target };
    let claim = format!("swap|{source}|{target}|{candidate}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    if candidate.trim().is_empty() || !candidate.starts_with("blake3:") {
        return json!({ "held": false, "refusal": "swap-candidate-required", "route": "swap", "detail": "swap needs --candidate blake3:<digest>" });
    }
    let install_result = install_core_for(source, target, candidate, false, ticket);
    if install_result["held"].as_bool() != Some(true) {
        let mut out = install_result;
        out["route"] = json!("swap");
        out["phase"] = json!("install");
        return out;
    }
    let target_path = if std::path::Path::new(target).is_absolute() {
        std::path::PathBuf::from(target)
    } else {
        office_path(target)
    };
    let target_text = target_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let installed_digest = install_result.get("installed_digest").and_then(Value::as_str).unwrap_or("").to_string();
    let marker_path = target_path.ancestors().skip(1)
        .find(|part| part.file_name().map(|name| name == "orchestration-devkit").unwrap_or(false))
        .map(|part| part.join("devkit-marker.json"))
        .unwrap_or_else(|| office_path("orchestration-devkit/devkit-marker.json"));
    let marker_text = marker_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let drift = match std::process::Command::new(&target_path)
        .arg("drift").arg("--check").arg("--path").arg(&marker_text).arg("--ticket").arg(ticket)
        .env("GIT_TERMINAL_PROMPT", "0")
        .output()
    {
        Ok(done) => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            match serde_json::from_str::<Value>(&stdout) {
                Ok(value) => value,
                Err(error) => json!({ "held": false, "refusal": "swap-drift-unreadable", "detail": format!("installed binary drift answer was not JSON: {error}; stderr {}", String::from_utf8_lossy(&done.stderr).trim()) }),
            }
        }
        Err(error) => json!({ "held": false, "refusal": "swap-drift-unreadable", "detail": format!("installed binary could not be run for drift check: {error}") }),
    };
    if drift["held"].as_bool() == Some(true) {
        return json!({
            "held": true,
            "refusal": Value::Null,
            "route": "swap",
            "candidate_digest": candidate,
            "source": source,
            "target": target_text,
            "installed_digest": installed_digest,
            "drift": drift,
            "drift_held": true,
            "rolled_back": false,
            "final_digest": installed_digest,
            "detail": "candidate installed and the drift check held",
        });
    }
    let previous_text = format!("{target_text}.previous");
    let previous_path = std::path::PathBuf::from(&previous_text);
    let previous_bytes = match std::fs::read(&previous_path) {
        Ok(bytes) => bytes,
        Err(error) => return json!({
            "held": false, "refusal": "swap-rollback-source-absent", "route": "swap",
            "candidate_digest": candidate, "installed_digest": installed_digest, "drift": drift, "rolled_back": false,
            "detail": format!("drift refused and the previous file could not be read: {error}"),
        }),
    };
    let previous_digest = install_digest(&previous_bytes);
    let pending_rollback_text = format!("{target_text}.rollback");
    let pending_rollback_path = std::path::PathBuf::from(&pending_rollback_text);
    if let Err(error) = std::fs::write(&pending_rollback_path, &previous_bytes) {
        return json!({ "held": false, "refusal": "swap-rollback-failed", "route": "swap", "candidate_digest": candidate, "installed_digest": installed_digest, "drift": drift, "rolled_back": false, "detail": format!("the rollback copy could not be written: {error}") });
    }
    let pending_bytes = std::fs::read(&pending_rollback_path).unwrap_or_default();
    if install_digest(&pending_bytes) != previous_digest {
        let _ = std::fs::remove_file(&pending_rollback_path);
        return json!({ "held": false, "refusal": "swap-rollback-failed", "route": "swap", "candidate_digest": candidate, "installed_digest": installed_digest, "drift": drift, "rolled_back": false, "detail": "the rollback copy did not match the previous bytes" });
    }
    if let Err(error) = std::fs::remove_file(&target_path) {
        let _ = std::fs::remove_file(&pending_rollback_path);
        return json!({ "held": false, "refusal": "swap-rollback-failed", "route": "swap", "candidate_digest": candidate, "installed_digest": installed_digest, "drift": drift, "rolled_back": false, "detail": format!("the candidate could not be removed for rollback: {error}") });
    }
    if let Err(error) = std::fs::rename(&pending_rollback_path, &target_path) {
        return json!({ "held": false, "refusal": "swap-rollback-failed", "route": "swap", "candidate_digest": candidate, "installed_digest": installed_digest, "drift": drift, "rolled_back": false, "detail": format!("the rollback rename failed: {error}") });
    }
    let final_digest = std::fs::read(&target_path).map(|bytes| install_digest(&bytes)).unwrap_or_else(|_| "unreadable".to_string());
    let _ = std::fs::remove_file(&previous_path);
    json!({
        "held": false,
        "refusal": "swap-drift-rolled-back",
        "route": "swap",
        "candidate_digest": candidate,
        "source": source,
        "target": target_text,
        "installed_digest": installed_digest,
        "drift": drift,
        "drift_held": false,
        "rolled_back": true,
        "rollback": {
            "held": final_digest == previous_digest,
            "target_digest": final_digest,
            "previous_digest": previous_digest,
            "backup_present": false,
            "detail": "drift refused; the previous bytes are back at the target and no backup remains",
        },
        "final_digest": final_digest,
        "detail": "drift check refused; the candidate was rolled back to the previous bytes",
    })
}

pub fn doctor(target: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() {
        return json!({
            "held": false,
            "refusal": "doctor-ticket-missing",
            "subject": "ticket",
            "reason": "a doctor call is a read and needs a ticket",
        });
    }
    if !recover_target_allowed(target) {
        return json!({
            "held": false,
            "refusal": "doctor-target-out-of-scope",
            "subject": target,
            "reason": "a doctor target must live under the office root with no parent traversal",
            "target": target,
        });
    }
    let target_path = if std::path::Path::new(target).is_absolute() {
        std::path::PathBuf::from(target)
    } else {
        office_path(target)
    };
    let target_text = target_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let backup_text = format!("{target_text}.previous");
    let backup_path = std::path::PathBuf::from(&backup_text);
    let target_exists = target_path.exists();
    let backup_exists = backup_path.exists();
    if target_exists && !target_path.is_file() {
        return json!({
            "held": false,
            "refusal": "doctor-path-unreachable",
            "subject": target_text,
            "reason": "the target path exists but is not a file",
            "target": target_text,
            "backup_path": backup_text,
        });
    }
    if backup_exists && !backup_path.is_file() {
        return json!({
            "held": false,
            "refusal": "doctor-path-unreachable",
            "subject": backup_text,
            "reason": "the backup path exists but is not a file",
            "target": target_text,
            "backup_path": backup_text,
        });
    }
    let target_digest: Option<String> = if target_exists {
        match std::fs::read(&target_path) {
            Ok(bytes) => Some(install_digest(&bytes)),
            Err(error) => return json!({
                "held": false,
                "refusal": "doctor-path-unreachable",
                "subject": target_text,
                "reason": format!("the target cannot be read: {error}"),
                "target": target_text,
                "backup_path": backup_text,
            }),
        }
    } else {
        None
    };
    let backup_digest: Option<String> = if backup_exists {
        match std::fs::read(&backup_path) {
            Ok(bytes) => Some(install_digest(&bytes)),
            Err(error) => return json!({
                "held": false,
                "refusal": "doctor-path-unreachable",
                "subject": backup_text,
                "reason": format!("the backup cannot be read: {error}"),
                "target": target_text,
                "backup_path": backup_text,
            }),
        }
    } else {
        None
    };
    let preview = recover_core_for(target, false);
    let action = preview.get("action").and_then(Value::as_str).unwrap_or("recover-source-absent").to_string();
    let recover_would_return = action.clone();
    let live_door_path = office_path("orchestration-devkit/target/release/devkit-example.exe");
    let live_door_digest = match std::fs::read(&live_door_path) {
        Ok(bytes) => install_digest(&bytes),
        Err(error) => format!("unreadable: {error}"),
    };
    json!({
        "held": true,
        "refusal": Value::Null,
        "route": "doctor",
        "action": action,
        "recover_would_return": recover_would_return,
        "recover_held": preview.get("held").cloned().unwrap_or(Value::Bool(false)),
        "target": target_text,
        "target_present": target_exists,
        "target_digest": target_digest,
        "backup_path": backup_text,
        "backup_present": backup_exists,
        "backup_digest": backup_digest,
        "live_door_digest": live_door_digest,
        "read_only": true,
        "changed": false,
        "detail": preview.get("detail").cloned().unwrap_or(Value::Null),
    })
}
