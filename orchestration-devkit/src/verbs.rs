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
    let target_text = target_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let pending_text = format!("{target_text}.pending");
    let previous_text = format!("{target_text}.previous");
    let pending_path = std::path::PathBuf::from(&pending_text);
    let previous_path = std::path::PathBuf::from(&previous_text);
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
    if previous_path.is_file() {
        let _ = std::fs::remove_file(&previous_path);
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
            "marker_digest": Value::Null,
            "restore_available": false,
            "detail": format!("the live door was left unchanged: {error}"),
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
            "marker_digest": Value::Null,
            "restore_available": previous_path.is_file(),
            "detail": format!("the live door was {}: {error}", if restored { "restored and left unchanged" } else { "not restored" }),
        });
    }
    let installed_bytes = std::fs::read(&target_path).unwrap_or_default();
    let installed_digest = install_digest(&installed_bytes);
    let marker_path = target_path.ancestors().skip(1).find(|part| part.file_name().map(|name| name == "orchestration-devkit").unwrap_or(false)).map(|part| part.join("devkit-marker.json")).unwrap_or_else(|| office_path("orchestration-devkit/devkit-marker.json"));
    let marker_text = marker_path.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let marker_digest = std::fs::read(&marker_path)
        .map(|bytes| install_digest(&bytes))
        .unwrap_or_else(|_| "absent".to_string());
    let manifest = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
    let parent_now = crate::drift::repo_root(manifest)
        .and_then(|root| crate::drift::head_commit(&root).ok())
        .unwrap_or_default();
    let source_now = crate::drift::source_digest(&manifest.join("src")).unwrap_or_default();
    let fallback = crate::drift::check(&marker_text, &parent_now, &installed_digest, &source_now);
    let drift_answer = if !ticket.trim().is_empty() && target_path.exists() {
        match std::process::Command::new(&target_path)
            .args(["drift", "--check", "--path", &marker_text, "--ticket", ticket])
            .env_remove("DEVKIT_MARKER")
            .output() {
            Ok(output) => serde_json::from_slice::<Value>(&output.stdout).unwrap_or(fallback),
            Err(_) => fallback,
        }
    } else {
        fallback
    };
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
        "drift": drift_answer,
        "detail": "installed byte-exact; previous file retained for restore",
    })
}

fn install_core(source: &str, target: &str, expect_digest: &str, simulate_copy_mismatch: bool) -> Value {
    install_core_for(source, target, expect_digest, simulate_copy_mismatch, "")
}

pub fn install_selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let base = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("target")
        .join("release")
        .join(format!("selftest-install-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&base);
    let _ = std::fs::create_dir_all(&base);
    let source = base.join("selftest-source.bin");
    let target = base.join("selftest-target.exe");
    let source_text = source.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let target_text = target.to_string_lossy().replace(std::path::MAIN_SEPARATOR, "/");
    let source_bytes: Vec<u8> = vec![0, 1, 2, 255, 254, 10, 13, 128, 129, 65, 66, 67, 0];
    let old_bytes: Vec<u8> = vec![9, 8, 7, 255, 0, 1];
    let reset = |bytes: &[u8]| {
        let _ = std::fs::write(&source, &source_bytes);
        let _ = std::fs::write(&target, bytes);
        let _ = std::fs::remove_file(format!("{target_text}.pending"));
        let _ = std::fs::remove_file(format!("{target_text}.previous"));
        let _ = std::fs::remove_dir_all(format!("{target_text}.previous"));
    };
    reset(&old_bytes);

    let outside = install_core(&source_text, "probes/outside-install.exe", "", false);
    rows.push((outside["refusal"].as_str() == Some("install-target-refused"),
        "install-target-refused",
        format!("outside target answered {:?}", outside["refusal"])));

    let wrong = install_core(&source_text, &target_text, "blake3:0000", false);
    let untouched = std::fs::read(&target).unwrap_or_default() == old_bytes;
    rows.push((wrong["refusal"].as_str() == Some("install-source-digest-mismatch") && untouched,
        "install-source-digest-mismatch",
        format!("wrong expect digest answered {:?}, target untouched {untouched}", wrong["refusal"])));

    let mismatch = install_core(&source_text, &target_text, "", true);
    let pending_gone = !std::path::Path::new(&format!("{target_text}.pending")).exists();
    let target_unchanged = std::fs::read(&target).unwrap_or_default() == old_bytes;
    rows.push((mismatch["refusal"].as_str() == Some("install-copy-mismatch") && pending_gone && target_unchanged,
        "install-copy-mismatch",
        format!("copy mismatch answered {:?}, pending absent {pending_gone}, target unchanged {target_unchanged}", mismatch["refusal"])));

    reset(&old_bytes);
    let blocker = std::path::PathBuf::from(format!("{target_text}.previous"));
    let _ = std::fs::create_dir_all(&blocker);
    let _ = std::fs::write(blocker.join("blocker"), b"x");
    let refused = install_core(&source_text, &target_text, "", false);
    let refusal_detail = refused["detail"].as_str().unwrap_or("").to_string();
    let still_old = std::fs::read(&target).unwrap_or_default() == old_bytes;
    rows.push((refused["refusal"].as_str() == Some("install-rename-refused")
            && refusal_detail.contains("live door was left unchanged") && still_old,
        "install-rename-refused",
        format!("rename refusal answered {:?}, live door unchanged {still_old}, detail {refusal_detail}", refused["refusal"])));
    let _ = std::fs::remove_dir_all(&blocker);

    reset(&old_bytes);
    let happy = install_core(&source_text, &target_text, "", false);
    let installed = std::fs::read(&target).unwrap_or_default();
    let previous = std::fs::read(format!("{target_text}.previous")).unwrap_or_default();
    let happy_ok = happy["held"].as_bool() == Some(true)
        && installed == source_bytes
        && previous == old_bytes
        && happy["source_digest"] == happy["installed_digest"]
        && happy["restore_available"].as_bool() == Some(true)
        && !happy["marker_digest"].as_str().unwrap_or("").is_empty();
    rows.push((happy_ok,
        "install-happy-path",
        format!("held {:?}, source {} installed {} previous {}, restore {:?}, marker {}",
            happy["held"], happy["source_digest"], happy["installed_digest"],
            happy["previous_path"], happy["restore_available"], happy["marker_digest"])));

    let current = match std::env::current_exe() {
        Ok(path) => path,
        Err(_) => std::path::PathBuf::new(),
    };
    let running = base.join("selftest-running-aside.exe");
    let running_old = base.join("selftest-running-aside.previous.exe");
    let copied = std::fs::copy(&current, &running).is_ok();
    let mut aside_ok = false;
    let mut story = String::from("copy failed");
    if copied {
        let child = std::process::Command::new(&running)
            .env("DEVKIT_SELFTEST_HOLD_MS", "2000")
            .stdin(std::process::Stdio::null())
            .stdout(std::process::Stdio::null())
            .stderr(std::process::Stdio::null())
            .spawn();
        if let Ok(mut child) = child {
            std::thread::sleep(std::time::Duration::from_millis(250));
            let renamed = std::fs::rename(&running, &running_old).is_ok();
            let replaced = std::fs::copy(&current, &running).is_ok();
            let exited = child.wait().map(|status| status.success()).unwrap_or(false);
            aside_ok = renamed && replaced && exited;
            story = format!("renamed aside {renamed}, new target {replaced}, running child exited cleanly {exited}");
        } else {
            story = "child did not start".to_string();
        }
    }
    rows.push((aside_ok, "install-rename-aside-leaves-running-door-working", story));

    let binary = [0u8, 255, 254, 1, 2, 10, 13, 128];
    let refused_read = crate::act::read_answer(&binary, "probe.bin", "T", "utf8");
    let refused_detail = refused_read["detail"].as_str().unwrap_or("").to_string();
    rows.push((refused_read["refusal"].as_str() == Some("read-binary-refused")
            && refused_detail.contains("--encoding base64"),
        "read-binary-refused",
        format!("binary raw read answered {:?}, detail {refused_detail}", refused_read["refusal"])));

    let base64_answer = crate::act::read_answer(&binary, "probe.bin", "T", "base64");
    let encoded = base64_answer["content"].as_str().unwrap_or("").to_string();
    let decoded = crate::decode_base64(&encoded).unwrap_or_default();
    let expected_digest = install_digest(&binary);
    let base64_ok = base64_answer["held"].as_bool() == Some(true)
        && decoded == binary
        && base64_answer["decoded_digest"].as_str() == Some(expected_digest.as_str());
    rows.push((base64_ok,
        "read-base64-round-trip",
        format!("base64 digest {} decoded digest {} round trip {base64_ok}",
            base64_answer["decoded_digest"], encoded)));

    let _ = std::fs::remove_dir_all(&base);
    rows
}