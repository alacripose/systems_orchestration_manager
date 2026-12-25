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

/// issue-comment --repo owner/name --issue number --body file --ticket id --proof envelope: one comment on an existing GitHub issue from a signed claim.
///
/// Idempotent by body digest: the store at probes/github/issue-comments.json keeps each accepted body digest beside its comment id, and a second call with the same repo, issue and body digest refuses issue-comment-duplicate before any network request.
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
    let store_path = office_path("probes/github/issue-comments.json");
    let mut store = match std::fs::read_to_string(&store_path) {
        Ok(text) => match serde_json::from_str::<Value>(&text) {
            Ok(value) => value,
            Err(error) => return json!({ "held": false, "refusal": "issue-comment-store-unreadable", "path": store_path.to_string_lossy(), "detail": error.to_string(), "claim": claim }),
        },
        Err(_) => json!({ "schema": "popit.devkit-issue-comments/1", "comments": [] }),
    };
    if !store.get("comments").map(|value| value.is_array()).unwrap_or(false) {
        store["comments"] = json!([]);
    }
    if let Some(rows) = store.get("comments").and_then(Value::as_array) {
        for row in rows {
            let same = row.get("repo").and_then(Value::as_str) == Some(repo)
                && row.get("issue").and_then(Value::as_str) == Some(issue)
                && row.get("body_digest").and_then(Value::as_str) == Some(body_digest.as_str());
            if same {
                return json!({
                    "held": false,
                    "refusal": "issue-comment-duplicate",
                    "repo": repo,
                    "issue": issue,
                    "body_digest": body_digest,
                    "existing_comment_id": row.get("comment_id").cloned().unwrap_or(Value::Null),
                    "existing_url": row.get("url").cloned().unwrap_or(Value::Null),
                    "existing_status": row.get("status").cloned().unwrap_or(json!("done")),
                    "claim": claim,
                });
            }
        }
    }
    let pending = json!({ "repo": repo, "issue": issue, "body_digest": body_digest, "status": "pending", "ticket": ticket });
    if let Some(rows) = store.get_mut("comments").and_then(Value::as_array_mut) {
        rows.push(pending);
    }
    store["schema"] = json!("popit.devkit-issue-comments/1");
    if let Some(parent) = store_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    if let Err(error) = std::fs::write(&store_path, serde_json::to_string_pretty(&store).unwrap_or_default() + "
") {
        return json!({ "held": false, "refusal": "issue-comment-store-not-written", "path": store_path.to_string_lossy(), "detail": error.to_string(), "body_digest": body_digest, "claim": claim });
    }
    let payload = json!({ "body": body });
    let payload_path = office_path("probes/github/issue-comment-payload.json");
    if let Some(parent) = payload_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    if let Err(error) = std::fs::write(&payload_path, payload.to_string()) {
        return json!({ "held": false, "refusal": "issue-comment-payload-not-written", "detail": error.to_string(), "claim": claim });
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
        Err(error) => return json!({ "held": false, "refusal": "github-request-failed", "claim": claim, "detail": error.to_string() }),
    };
    let text = String::from_utf8_lossy(&output.stdout).to_string();
    let parsed: Value = serde_json::from_str(&text).unwrap_or(Value::Null);
    let comment_id = match parsed.get("id").and_then(Value::as_u64) {
        Some(id) => id,
        None => return json!({ "held": false, "refusal": "github-answer-not-a-comment", "repo": repo, "issue": issue, "body_digest": body_digest, "claim": claim, "answer": text.chars().take(400).collect::<String>() }),
    };
    let url = parsed.get("html_url").cloned().unwrap_or(Value::Null);
    let mut marked = false;
    if let Some(rows) = store.get_mut("comments").and_then(Value::as_array_mut) {
        if let Some(row) = rows.iter_mut().rev().find(|row| {
            row.get("repo").and_then(Value::as_str) == Some(repo)
                && row.get("issue").and_then(Value::as_str) == Some(issue)
                && row.get("body_digest").and_then(Value::as_str) == Some(body_digest.as_str())
                && row.get("comment_id").map(Value::is_null).unwrap_or(true)
        }) {
            row["comment_id"] = json!(comment_id);
            row["url"] = url.clone();
            row["status"] = json!("done");
            marked = true;
        }
        if !marked {
            rows.push(json!({ "repo": repo, "issue": issue, "body_digest": body_digest, "comment_id": comment_id, "url": url.clone(), "status": "done", "ticket": ticket }));
        }
    }
    store["schema"] = json!("popit.devkit-issue-comments/1");
    if let Some(parent) = store_path.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    if let Err(error) = std::fs::write(&store_path, serde_json::to_string_pretty(&store).unwrap_or_default() + "
") {
        return json!({ "held": false, "refusal": "issue-comment-store-not-written", "path": store_path.to_string_lossy(), "detail": error.to_string(), "comment_id": comment_id, "url": url, "body_digest": body_digest, "claim": claim });
    }
    json!({ "held": true, "refusal": Value::Null, "repo": repo, "issue": issue, "comment_id": comment_id, "url": url, "body_digest": body_digest, "status": "done", "ticket": ticket, "claim": claim, "store": store_path.to_string_lossy() })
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
    vec![case, stop_case]
}
