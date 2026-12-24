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
        return Some(json!({ "held": false, "refusal": "act-not-ticketed: a server act is an act and needs a ticket", "claim": claim }));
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

#[derive(Debug, PartialEq)]
enum IssueClosePlan {
    Close,
    AlreadyClosed,
    ReasonUnchanged(String),
}

fn digest_bytes(bytes: &[u8]) -> String {
    format!("blake3:{}", blake3::hash(bytes).to_hex())
}

fn issue_close_plan(state: &str, current_reason: Option<&str>, asked_reason: &str) -> IssueClosePlan {
    if state == "closed" {
        let current = current_reason.unwrap_or("none");
        if current == asked_reason {
            IssueClosePlan::AlreadyClosed
        } else {
            IssueClosePlan::ReasonUnchanged(current.to_string())
        }
    } else {
        IssueClosePlan::Close
    }
}

fn issue_close_readback_ok(asked_reason: &str, observed_state: &str, observed_reason: Option<&str>) -> bool {
    observed_state == "closed" && observed_reason == Some(asked_reason)
}

fn issue_close_duplicate_match(rows: &[Value], database_id: u64) -> Option<Value> {
    rows.iter()
        .find(|row| row.get("pull_request").is_none()
            && row.get("id").and_then(Value::as_u64) == Some(database_id))
        .cloned()
}

fn issue_close_comment_bytes(comment: Option<&str>, comment_file: Option<&str>) -> Result<Option<Vec<u8>>, Value> {
    if comment.is_some() && comment_file.is_some() {
        return Err(json!({ "held": false, "refusal": "issue-close-comment-ambiguous",
                           "detail": "give one of --comment or --comment-file" }));
    }
    if let Some(text) = comment {
        if text.trim().is_empty() {
            return Err(json!({ "held": false, "refusal": "issue-close-comment-empty",
                               "detail": "--comment is empty" }));
        }
        return Ok(Some(text.as_bytes().to_vec()));
    }
    if let Some(path_text) = comment_file {
        if path_text.trim().is_empty() {
            return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                               "path": path_text, "detail": "comment file path is empty" }));
        }
        let office = std::path::PathBuf::from(crate::act::office());
        let candidate = std::path::Path::new(path_text);
        let full = if candidate.is_absolute() { candidate.to_path_buf() } else { office.join(candidate) };
        let extension = full.extension().and_then(|value| value.to_str()).unwrap_or("");
        if extension != "md" && extension != "log" {
            return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                               "path": path_text, "detail": "comment file must be .md or .log" }));
        }
        let canonical = match full.canonicalize() {
            Ok(value) => value,
            Err(error) => return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                                             "path": path_text, "detail": error.to_string() })),
        };
        let office_canonical = match office.canonicalize() {
            Ok(value) => value,
            Err(error) => return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                                             "path": path_text, "detail": error.to_string() })),
        };
        if !canonical.starts_with(&office_canonical) {
            return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                               "path": path_text, "detail": "comment file is outside the office" }));
        }
        let bytes = match std::fs::read(&canonical) {
            Ok(value) => value,
            Err(error) => return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                                             "path": path_text, "detail": error.to_string() })),
        };
        let text = match String::from_utf8(bytes.clone()) {
            Ok(value) => value,
            Err(error) => return Err(json!({ "held": false, "refusal": "issue-close-comment-file-invalid",
                                             "path": path_text, "detail": error.to_string() })),
        };
        if text.trim().is_empty() {
            return Err(json!({ "held": false, "refusal": "issue-close-comment-empty",
                               "path": path_text, "detail": "comment file is empty" }));
        }
        return Ok(Some(bytes));
    }
    Ok(None)
}

fn github_call(method: &str, url: &str, token: &str, body: Option<&Value>) -> Result<(u16, Value, String), String> {
    let auth = format!("Authorization: Bearer {token}");
    let mut command = std::process::Command::new("curl");
    command.args(["-sS", "--max-time", "40", "-X", method,
        "-H", "Accept: application/vnd.github+json",
        "-H", auth.as_str(),
        "-H", "X-GitHub-Api-Version: 2022-11-28",
        "-H", "Content-Type: application/json",
        "-w", "\n%{http_code}"]);
    let payload = body.map(|value| value.to_string());
    if let Some(text) = payload.as_deref() {
        command.args(["--data-binary", text]);
    }
    command.arg(url);
    let output = command.output().map_err(|error| error.to_string())?;
    let raw = String::from_utf8_lossy(&output.stdout).to_string();
    let (json_text, code_text) = match raw.rsplit_once("\n") {
        Some((left, right)) => (left.to_string(), right.to_string()),
        None => (String::new(), raw.clone()),
    };
    let status = code_text.trim().parse::<u16>().unwrap_or(0);
    if status == 0 {
        return Err(format!("curl failed: {} {}", output.status, String::from_utf8_lossy(&output.stderr)));
    }
    let parsed = serde_json::from_str::<Value>(&json_text).unwrap_or(Value::Null);
    Ok((status, parsed, json_text))
}

fn github_actor(token: &str) -> Result<String, Value> {
    match github_call("GET", "https://api.github.com/user", token, None) {
        Ok((200, value, _)) => match value.get("login").and_then(Value::as_str) {
            Some(login) if !login.is_empty() => Ok(login.to_string()),
            _ => Err(json!({ "held": false, "refusal": "issue-close-actor-unresolved",
                             "detail": "GitHub user answer carried no login" })),
        },
        Ok((status, _, raw)) => Err(json!({ "held": false, "refusal": "issue-close-actor-unresolved",
                                            "status": status,
                                            "answer": raw.chars().take(400).collect::<String>() })),
        Err(error) => Err(json!({ "held": false, "refusal": "issue-close-actor-unresolved",
                                  "detail": error })),
    }
}

fn find_duplicate_issue(repo: &str, token: &str, database_id: u64) -> Result<Option<Value>, String> {
    let mut page: u64 = 1;
    while page <= 20 {
        let url = format!("https://api.github.com/repos/{repo}/issues?state=all&per_page=100&page={page}");
        let (status, value, raw) = github_call("GET", &url, token, None)?;
        if status != 200 {
            return Err(format!("HTTP {status}: {}", raw.chars().take(300).collect::<String>()));
        }
        let rows = match value.as_array() {
            Some(rows) => rows,
            None => break,
        };
        if rows.is_empty() {
            break;
        }
        if let Some(found) = issue_close_duplicate_match(rows, database_id) {
            return Ok(Some(found));
        }
        if rows.len() < 100 {
            break;
        }
        page += 1;
    }
    Ok(None)
}

/// `issue close --repo owner/name --number n --reason completed|not_planned|duplicate --ticket id --proof envelope`
/// plus `--comment text` or `--comment-file path`, and `--duplicate-of database-id` for duplicate.
/// Closes one issue, reports already-closed honestly, never drops a requested comment, and reads the issue back.
pub fn issue_close(repo: &str, number: &str, reason: &str, duplicate_of: &str,
                   comment: Option<&str>, comment_file: Option<&str>,
                   ticket: &str, proof: &str) -> Value {
    let repo_parts: Vec<&str> = repo.split("/").collect();
    let repo_ok = repo_parts.len() == 2
        && !repo_parts[0].is_empty()
        && !repo_parts[1].is_empty()
        && repo_parts.iter().all(|part| part.chars().all(|ch| {
            ch.is_ascii_alphanumeric() || ch == char::from(45) || ch == char::from(95) || ch == char::from(46)
        }));
    if !repo_ok {
        return json!({ "held": false, "refusal": "issue-close-repo-invalid", "repo": repo,
                       "detail": "repo must be owner/name" });
    }
    let number_trimmed = number.trim();
    let number_value = match number_trimmed.parse::<u64>() {
        Ok(value) if value > 0 && number_trimmed.chars().all(|ch| ch.is_ascii_digit()) => value,
        _ => return json!({ "held": false, "refusal": "issue-close-number-invalid", "number": number,
                            "detail": "number must be a positive integer" }),
    };
    let number_text = number_value.to_string();
    if reason != "completed" && reason != "not_planned" && reason != "duplicate" {
        return json!({ "held": false, "refusal": "issue-close-reason-invalid", "reason": reason,
                       "detail": "reason must be completed, not_planned or duplicate" });
    }
    let duplicate_number: Option<u64> = if reason == "duplicate" {
        let trimmed = duplicate_of.trim();
        let parsed = if !trimmed.is_empty() && trimmed.chars().all(|ch| ch.is_ascii_digit()) {
            trimmed.parse::<u64>().ok()
        } else {
            None
        };
        match parsed {
            Some(value) if value > 0 => Some(value),
            _ => return json!({ "held": false, "refusal": "issue-close-duplicate-id-invalid",
                                "repo": repo, "duplicate_of": duplicate_of,
                                "detail": "duplicate_of must be the numeric database id from REST" }),
        }
    } else {
        None
    };
    let comment_bytes = match issue_close_comment_bytes(comment, comment_file) {
        Ok(value) => value,
        Err(answer) => return answer,
    };
    let comment_text = match comment_bytes.as_ref() {
        Some(bytes) => String::from_utf8_lossy(bytes).to_string(),
        None => String::new(),
    };
    let duplicate_part = duplicate_number.map(|value| value.to_string()).unwrap_or_else(|| "none".to_string());
    let comment_part = comment_bytes.as_ref().map(|bytes| digest_bytes(bytes)).unwrap_or_else(|| "none".to_string());
    let claim = format!("issue-close|{}|{}|{}|{}|{}|{}", repo, number_text, reason, duplicate_part, comment_part, ticket);
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    let token_path = office_path("secret/github.token");
    let token = match std::fs::read_to_string(&token_path) {
        Ok(value) => value.trim().to_string(),
        Err(error) => return json!({ "held": false, "refusal": "issue-close-token-absent",
                                     "path": token_path.to_string_lossy(), "detail": error.to_string() }),
    };
    if token.is_empty() {
        return json!({ "held": false, "refusal": "issue-close-token-absent",
                       "path": token_path.to_string_lossy() });
    }
    let actor = match github_actor(&token) {
        Ok(value) => value,
        Err(answer) => return answer,
    };
    let issue_url = format!("https://api.github.com/repos/{repo}/issues/{number_text}");
    let (issue_status, existing, issue_raw) = match github_call("GET", &issue_url, &token, None) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "issue-close-issue-read-failed",
                                     "repo": repo, "number": number_value, "detail": error }),
    };
    if issue_status != 200 {
        return json!({ "held": false, "refusal": "issue-close-issue-read-failed",
                       "repo": repo, "number": number_value, "status": issue_status,
                       "answer": issue_raw.chars().take(400).collect::<String>() });
    }
    let existing_state = existing.get("state").and_then(Value::as_str).unwrap_or("").to_string();
    let existing_reason = existing.get("state_reason").and_then(Value::as_str).map(|value| value.to_string());
    let mut duplicate_row: Option<Value> = None;
    if let Some(database_id) = duplicate_number {
        match find_duplicate_issue(repo, &token, database_id) {
            Ok(Some(row)) => duplicate_row = Some(row),
            Ok(None) => return json!({ "held": false, "refusal": "issue-close-duplicate-id-invalid",
                                       "repo": repo, "duplicate_of": database_id,
                                       "detail": "no issue in this repo carries that database id" }),
            Err(detail) => return json!({ "held": false, "refusal": "issue-close-duplicate-lookup-failed",
                                          "repo": repo, "duplicate_of": database_id, "detail": detail }),
        }
    }
    let mut already_closed = false;
    match issue_close_plan(&existing_state, existing_reason.as_deref(), reason) {
        IssueClosePlan::ReasonUnchanged(current) => {
            return json!({ "held": false, "refusal": "issue-close-reason-unchanged",
                           "repo": repo, "number": number_value, "state": existing_state,
                           "state_reason": existing_reason, "current_reason": current,
                           "requested_reason": reason, "claim": claim, "ticket": ticket,
                           "detail": format!("issue is closed with reason {current}; GitHub ignores state_reason unless state changes") });
        }
        IssueClosePlan::AlreadyClosed => {
            already_closed = true;
        }
        IssueClosePlan::Close => {
            let mut payload = json!({ "state": "closed", "state_reason": reason });
            if let Some(database_id) = duplicate_number {
                payload["duplicate_issue_id"] = json!(database_id);
            }
            let (status, _value, raw) = match github_call("PATCH", &issue_url, &token, Some(&payload)) {
                Ok(value) => value,
                Err(error) => return json!({ "held": false, "refusal": "issue-close-write-failed",
                                             "repo": repo, "number": number_value, "detail": error }),
            };
            if status != 200 {
                return json!({ "held": false, "refusal": "issue-close-write-failed",
                               "repo": repo, "number": number_value, "status": status,
                               "answer": raw.chars().take(400).collect::<String>() });
            }
        }
    }
    let mut comment_posted = false;
    let mut comment_url: Option<String> = None;
    let mut comment_id: Option<u64> = None;
    if comment_bytes.is_some() {
        let comments_url = format!("https://api.github.com/repos/{repo}/issues/{number_text}/comments");
        let payload = json!({ "body": comment_text });
        let (status, value, raw) = match github_call("POST", &comments_url, &token, Some(&payload)) {
            Ok(value) => value,
            Err(error) => return json!({ "held": false, "refusal": "issue-close-comment-failed",
                                         "repo": repo, "number": number_value, "state": "closed",
                                         "already_closed": already_closed, "comment_requested": true,
                                         "comment_posted": false, "detail": error }),
        };
        if status != 201 && status != 200 {
            return json!({ "held": false, "refusal": "issue-close-comment-failed",
                           "repo": repo, "number": number_value, "status": status, "state": "closed",
                           "already_closed": already_closed, "comment_requested": true,
                           "comment_posted": false, "answer": raw.chars().take(400).collect::<String>() });
        }
        comment_id = value.get("id").and_then(Value::as_u64);
        comment_url = value.get("html_url").and_then(Value::as_str).map(|text| text.to_string());
        if comment_id.is_none() || comment_url.is_none() {
            return json!({ "held": false, "refusal": "issue-close-comment-failed",
                           "repo": repo, "number": number_value, "state": "closed",
                           "already_closed": already_closed, "comment_requested": true,
                           "comment_posted": false, "detail": "comment answer carried no id or html_url" });
        }
        comment_posted = true;
    }
    let (readback_status, readback, readback_raw) = match github_call("GET", &issue_url, &token, None) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "issue-close-readback-mismatch",
                                     "repo": repo, "number": number_value, "detail": error,
                                     "comment_posted": comment_posted, "comment_url": comment_url, "comment_id": comment_id }),
    };
    if readback_status != 200 {
        return json!({ "held": false, "refusal": "issue-close-readback-mismatch",
                       "repo": repo, "number": number_value, "status": readback_status,
                       "answer": readback_raw.chars().take(400).collect::<String>(),
                       "comment_posted": comment_posted, "comment_url": comment_url, "comment_id": comment_id });
    }
    let final_state = readback.get("state").and_then(Value::as_str).unwrap_or("").to_string();
    let final_reason = readback.get("state_reason").and_then(Value::as_str).map(|value| value.to_string());
    if !issue_close_readback_ok(reason, &final_state, final_reason.as_deref()) {
        return json!({ "held": false, "refusal": "issue-close-readback-mismatch",
                       "repo": repo, "number": number_value, "expected_state": "closed",
                       "expected_reason": reason, "state": final_state, "state_reason": final_reason,
                       "already_closed": already_closed, "comment_posted": comment_posted,
                       "comment_url": comment_url, "comment_id": comment_id,
                       "actor": actor, "claim": claim });
    }
    let mut answer = json!({ "held": true, "refusal": Value::Null, "repo": repo,
                             "number": number_value, "state": final_state, "state_reason": final_reason,
                             "already_closed": already_closed, "comment_requested": comment_bytes.is_some(),
                             "comment_posted": comment_posted, "comment_url": comment_url,
                             "comment_id": comment_id, "actor": actor, "claim": claim,
                             "ticket": ticket, "duplicate_of": duplicate_number });
    if let Some(row) = duplicate_row {
        answer["duplicate_issue_number"] = row.get("number").cloned().unwrap_or(Value::Null);
        answer["duplicate_issue_id"] = row.get("id").cloned().unwrap_or(Value::Null);
    }
    answer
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
        Ok(mut child) => {
            let pid = child.id();
            // The state file carries the PID so the next stop is a door act, never a shell taskkill.
            let state_path = office_path("logs/servers").join(format!("{name}.state.json"));
            let state = json!({
                "schema": "popit.devkit-server-state/1",
                "name": name,
                "program": program,
                "args": args,
                "pid": pid,
                "port": row.get("port").cloned().unwrap_or(Value::Null),
                "log": log_path.to_string_lossy(),
                "ticket": ticket,
                "started_by": "devkit-example server --start",
            });
            if let Err(error) = std::fs::write(&state_path, serde_json::to_string(&state).unwrap_or_default()) {
                let _ = child.kill();
                return json!({ "held": false, "refusal": "server-state-not-written", "name": name,
                               "program": program, "pid": pid, "state_file": state_path.to_string_lossy(),
                               "detail": error.to_string() });
            }
            // The child is kept running by the operating system; this verb does not wait, because a server that
            // the door waits on is a server nobody can call.
            std::mem::forget(child);
            json!({ "held": true, "refusal": Value::Null, "name": name, "program": program, "args": args,
                    "pid": pid, "port": row.get("port").cloned().unwrap_or(Value::Null),
                    "health": row.get("health").cloned().unwrap_or(Value::Null), "log": log_path.to_string_lossy(), "ticket": ticket,
                    "state_file": state_path.to_string_lossy(),
                    "started_by": "devkit-example server --start", "claim": claim })
        }
        Err(error) => json!({ "held": false, "refusal": "server-start-failed", "program": program, "detail": error.to_string() }),
    }
}

/// `server --stop <name> --ticket <id> --proof <envelope>`: stop the declared server by its recorded PID through the door.
pub fn server_stop(name: &str, ticket: &str, proof: &str) -> Value {
    let claim = format!("server-stop|{name}|{ticket}");
    if let Some(refusal) = judge_proof(&claim, ticket, proof) {
        return refusal;
    }
    if declared(name).is_none() {
        return json!({ "held": false, "refusal": "server-not-declared", "name": name, "declared": names() });
    }
    let state_path = office_path("logs/servers").join(format!("{name}.state.json"));
    let text = match std::fs::read_to_string(&state_path) {
        Ok(text) => text,
        Err(error) => return json!({ "held": false, "refusal": "server-not-running", "name": name,
                                     "state_file": state_path.to_string_lossy(), "detail": error.to_string() }),
    };
    let state: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(error) => return json!({ "held": false, "refusal": "server-state-malformed", "name": name,
                                     "state_file": state_path.to_string_lossy(), "detail": error.to_string() }),
    };
    let pid = state.get("pid").and_then(Value::as_u64).unwrap_or(0);
    if pid == 0 {
        return json!({ "held": false, "refusal": "server-state-malformed", "name": name,
                       "state_file": state_path.to_string_lossy(), "detail": "state carries no pid" });
    }
    let pid_word = pid.to_string();
    let stopped = if cfg!(windows) {
        std::process::Command::new("taskkill").args(["/PID", &pid_word, "/F"]).output()
    } else {
        std::process::Command::new("kill").args(["-TERM", &pid_word]).output()
    };
    match stopped {
        Ok(output) if output.status.success() => {
            let _ = std::fs::remove_file(&state_path);
            json!({ "held": true, "refusal": Value::Null, "name": name, "pid": pid,
                    "state_file": state_path.to_string_lossy(),
                    "stdout": String::from_utf8_lossy(&output.stdout).to_string(),
                    "stderr": String::from_utf8_lossy(&output.stderr).to_string(),
                    "stopped_by": "devkit-example server --stop", "claim": claim, "ticket": ticket })
        }
        Ok(output) => json!({ "held": false, "refusal": "server-stop-failed", "name": name, "pid": pid,
                              "exit": output.status.code(),
                              "stdout": String::from_utf8_lossy(&output.stdout).to_string(),
                              "stderr": String::from_utf8_lossy(&output.stderr).to_string(),
                              "claim": claim }),
        Err(error) => json!({ "held": false, "refusal": "server-stop-failed", "name": name, "pid": pid,
                              "detail": error.to_string(), "claim": claim }),
    }
}

/// The suite case that holds this route: a start with no ticket and a start with no proof are both refused, the
/// register reads, and every declared program is a file that exists.
pub fn guards() -> Vec<(bool, &'static str, String)> {
    let no_ticket = server_start("basement-chat", "", "");
    let no_proof = server_start("basement-chat", "GATE-0000 x@y", "");
    let stop_no_ticket = server_stop("desk-stream", "", "");
    let stop_no_proof = server_stop("desk-stream", "GATE-0000 x@y", "");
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
    let stop_case = (
        stop_no_ticket.get("refusal").and_then(Value::as_str).map(|code| code.starts_with("act-not-ticketed")).unwrap_or(false)
            && stop_no_proof.get("refusal").and_then(Value::as_str) == Some("receipt-absent"),
        "a-server-stops-only-through-the-door",
        format!("stop no ticket answered {:?}, stop no proof answered {:?}",
                stop_no_ticket.get("refusal"), stop_no_proof.get("refusal")),
    );
    let mut out = vec![case, stop_case];
    let open_plan = issue_close_plan("open", None, "completed");
    out.push((open_plan == IssueClosePlan::Close, "issue-close-open-close",
        "the shared plan predicate maps an open issue asked completed to Close".to_string()));
    let already_plan = issue_close_plan("closed", Some("completed"), "completed");
    out.push((already_plan == IssueClosePlan::AlreadyClosed, "issue-close-already-closed",
        "the shared plan predicate maps a closed completed issue asked completed to AlreadyClosed".to_string()));
    let changed_plan = issue_close_plan("closed", Some("completed"), "not_planned");
    out.push((changed_plan == IssueClosePlan::ReasonUnchanged("completed".to_string()), "issue-close-reason-unchanged",
        "the shared plan predicate maps a closed completed issue asked not_planned to ReasonUnchanged naming completed".to_string()));
    let duplicate_rows = vec![json!({"id": 9001u64, "number": 42u64}),
                              json!({"id": 9002u64, "number": 43u64, "pull_request": {"url": "synthetic"}})];
    let duplicate_found = issue_close_duplicate_match(&duplicate_rows, 9001u64).is_some();
    out.push((duplicate_found, "issue-close-duplicate-by-id",
        "the shared duplicate predicate finds database id 9001 in a synthetic REST list and skips the pull request row".to_string()));
    let duplicate_missing = issue_close_duplicate_match(&duplicate_rows, 9003u64).is_none();
    let invalid_number_answer = issue_close("alacripose/systems_orchestration_manager", "153", "duplicate", "abc", None, None, "T-RUAN-0048 selftest", "");
    let route_invalid = invalid_number_answer.get("refusal").and_then(Value::as_str) == Some("issue-close-duplicate-id-invalid");
    out.push((duplicate_missing && route_invalid, "issue-close-duplicate-id-invalid",
        "the shared predicate rejects missing database id 9003 and the route refuses non-numeric duplicate_of as issue-close-duplicate-id-invalid before proof".to_string()));
    let empty_answer = issue_close("alacripose/systems_orchestration_manager", "153", "completed", "", Some("   "), None, "T-RUAN-0048 selftest", "");
    let empty_refused = empty_answer.get("refusal").and_then(Value::as_str) == Some("issue-close-comment-empty");
    out.push((empty_refused, "issue-close-comment-empty",
        "the route refuses a whitespace-only --comment as issue-close-comment-empty before proof".to_string()));
    let readback_good = issue_close_readback_ok("completed", "closed", Some("completed"));
    let readback_bad_open = issue_close_readback_ok("completed", "open", None);
    let readback_bad_reason = issue_close_readback_ok("completed", "closed", Some("not_planned"));
    out.push((readback_good && !readback_bad_open && !readback_bad_reason, "issue-close-readback-mismatch",
        "the shared readback predicate accepts closed completed and refuses state open or reason not_planned after requested completed".to_string()));
    let unsigned = issue_close("alacripose/systems_orchestration_manager", "153", "completed", "", None, None, "T-RUAN-0048 selftest", "");
    let unsigned_refused = unsigned.get("refusal").and_then(Value::as_str) == Some("receipt-absent");
    out.push((unsigned_refused, "issue-close-unsigned-refused",
        "the route refuses a valid close request with an empty proof as receipt-absent".to_string()));
    out
}
