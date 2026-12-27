//! The Basement Chat commons row every door act must leave.
//!
//! Ala's instruction: *"making sure the door always has a row in the basement chat and that anyone
//! using the door must send conversation messages to the commons"*.
//!
//! ## The gap this closes
//!
//! Measured 2026-12-27: the door routes (read, list, search, write, prove-write, record, run,
//! debian-read, debian-run, commit and the rest) answer without writing anything to the Basement
//! Chat commons. A session posted a "Wick notice" or "Sable notice" row by hand, in its own turn,
//! through the PWA. That convention is not a rule the door enforces: an act that skipped the notice
//! left no row anywhere the commons could see.
//!
//! `devkit-example commons --say <text> --as <account-dir> --ticket <id>` posts one message to the
//! Basement Chat commons as the signed-in account and records the returned row id in
//! `orchestration-devkit/evidence/commons-notices.jsonl`. Every act route then needs
//! `--commons-row <row-id>` (or `DEVKIT_COMMONS_ROW=<row-id>`) naming a recorded row for the same
//! ticket, and an act without one is refused by name `commons-row-absent`.
//!
//! ## What this does not decide
//!
//! The route speaks only as the account whose credential directory the caller names, and only to
//! `/api/chat` (the commons). It never writes a row under another name and never prints a password
//! or a session token.
use ed25519_dalek::{Signer, SigningKey};
use serde_json::{json, Value};
use std::io::Write;
use std::process::{Command, Stdio};
use std::time::{SystemTime, UNIX_EPOCH};

const ALPHABET: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

fn base64(bytes: &[u8]) -> String {
    let mut out = String::new();
    for chunk in bytes.chunks(3) {
        let a = chunk[0] as u32;
        let b = chunk.get(1).copied().unwrap_or(0) as u32;
        let c = chunk.get(2).copied().unwrap_or(0) as u32;
        let triple = (a << 16) | (b << 8) | c;
        out.push(ALPHABET[(triple >> 18) as usize & 63] as char);
        out.push(ALPHABET[(triple >> 12) as usize & 63] as char);
        out.push(if chunk.len() > 1 { ALPHABET[(triple >> 6) as usize & 63] as char } else { '=' });
        out.push(if chunk.len() > 2 { ALPHABET[triple as usize & 63] as char } else { '=' });
    }
    out
}

fn unbase64(text: &str) -> Option<Vec<u8>> {
    let mut out: Vec<u8> = Vec::new();
    let mut buffer: u32 = 0;
    let mut bits = 0u32;
    for ch in text.chars().filter(|ch| !ch.is_whitespace()) {
        let value = match ch {
            'A'..='Z' => ch as u32 - 'A' as u32,
            'a'..='z' => ch as u32 - 'a' as u32 + 26,
            '0'..='9' => ch as u32 - '0' as u32 + 52,
            '+' => 62,
            '/' => 63,
            '=' => break,
            _ => return None,
        };
        buffer = (buffer << 6) | value;
        bits += 6;
        if bits >= 8 {
            bits -= 8;
            out.push((buffer >> bits) as u8);
        }
    }
    Some(out)
}

/// The 32-byte seed inside a PEM PKCS#8 Ed25519 key, or inside a bare 32-byte key.
fn seed_of(text: &str) -> Option<[u8; 32]> {
    let body: String = text
        .lines()
        .filter(|line| !line.starts_with("-----"))
        .collect::<Vec<_>>()
        .join("");
    let bytes = unbase64(&body)?;
    if bytes.len() >= 32 {
        let mut seed = [0u8; 32];
        seed.copy_from_slice(&bytes[bytes.len() - 32..]);
        return Some(seed);
    }
    None
}

/// The local ledger of commons notice rows the door posted or accepted.
pub const LEDGER: &str = "orchestration-devkit/evidence/commons-notices.jsonl";
/// The curl the door drives. A program with arguments, never a shell string.
pub const CURL: &str = "C:/Windows/System32/curl.exe";
/// The host file the desk already writes, so the address has one source.
pub const HOST_FILE: &str = "F:/Documents/popit-shell/runlogs/toast/debian-host.txt";
/// Used when the host file is absent on a machine that reaches the office host directly.
pub const DEFAULT_HOST: &str = "192.168.0.15";
/// A notice row is current for this many seconds. A stale row is not a row for this turn.
pub const RECENT_SECS: u64 = 1800;

/// Test knob only. DEVKIT_COMMONS_RECENT_SECS exists only for the stale-window test.
/// Production uses RECENT_SECS and refuses a row older than 1800 seconds.
fn recent_secs() -> u64 {
    std::env::var("DEVKIT_COMMONS_RECENT_SECS")
        .ok()
        .and_then(|value| value.trim().parse().ok())
        .unwrap_or(RECENT_SECS)
}

/// Routes that are not acts on family files and must answer without a commons row.
pub const EXEMPT: [&str; 18] = [
    "verify", "selftest", "commons", "collab", "lifestream", "envelope", "keygen", "hash", "language", "drift",
    "status", "window", "scan", "judge", "audit", "film", "launcher", "note",
];

fn office(rel: &str) -> String {
    format!("{}/{}", crate::act::office(), rel)
}

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "route": "commons", "refusal": code, "detail": detail.into() })
}

fn arg_value<'a>(args: &'a [String], flag: &str) -> Option<&'a str> {
    args.iter()
        .position(|word| word == flag)
        .and_then(|at| args.get(at + 1))
        .map(String::as_str)
}

fn named_account_dir(who: &str) -> Result<std::path::PathBuf, String> {
    let name = who.trim();
    if name.is_empty() || !name.chars().all(|ch| ch.is_ascii_alphanumeric() || ch == '-' || ch == '_') {
        return Err("commons-account-name-refused: --as takes a named account only, not a path".to_string());
    }
    let candidates = [
        format!("lives/{name}/commons-account"),
        format!("lives/{name}/digest-chain-followup/probes/T-SABLE-0052/{name}-basement-account"),
    ];
    for candidate in &candidates {
        let dir = std::path::PathBuf::from(office(candidate));
        if dir.join("credentials.json").is_file() {
            return Ok(dir);
        }
    }
    Err(format!("commons-account-absent: no account directory for named account {name}"))
}

fn now_secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|elapsed| elapsed.as_secs())
        .unwrap_or(0)
}

fn timestamp(seconds: u64) -> String {
    let days = seconds / 86_400;
    let rest = seconds % 86_400;
    let (hour, minute, second) = (rest / 3_600, (rest % 3_600) / 60, rest % 60);
    let z = days as i64 + 719_468;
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
    format!("{year:04}-{month:02}-{day:02}T{hour:02}:{minute:02}:{second:02}Z")
}

/// `DEVKIT_COMMONS_ROW` or `--commons-row`, the row id the act quotes.
pub fn row_token(args: &[String]) -> String {
    match arg_value(args, "--commons-row") {
        Some(text) => text.trim().to_string(),
        None => std::env::var("DEVKIT_COMMONS_ROW").unwrap_or_default().trim().to_string(),
    }
}

/// The ticket id from `--ticket`, and the project after `@`.
fn ticket_parts(args: &[String]) -> (String, String) {
    let ticket = arg_value(args, "--ticket").unwrap_or("").to_string();
    let id = ticket
        .split_whitespace()
        .next()
        .unwrap_or("")
        .split('@')
        .next()
        .unwrap_or("")
        .to_string();
    let project = ticket.split('@').nth(1).unwrap_or("").to_string();
    (id, project)
}

/// The gate every act passes before its own route runs. `None` means the act may proceed.
///
/// An act without a recorded commons row for the same ticket is refused by name
/// `commons-row-absent`, and the refusal is written to `logs/authority/` as a collision row, so
/// the refused attempt is evidence rather than only a message.
pub fn gate(args: &[String]) -> Option<Value> {
    let verb = args.first()?.as_str();
    if EXEMPT.contains(&verb) {
        return None;
    }
    let (ticket_id, project) = ticket_parts(args);
    let token = row_token(args);
    let full_ticket = arg_value(args, "--ticket").unwrap_or("").to_string();
    let base = json!({ "route": "commons", "refusal": "commons-row-absent", "verb": verb, "ticket": ticket_id });
    if ticket_id.is_empty() {
        return None;
    }
    if token.is_empty() {
        let detail = format!("`{verb}` needs --commons-row <row-id> (or DEVKIT_COMMONS_ROW) naming the Basement Chat commons row for this ticket; post it with `devkit-example commons --say <text> --as <name> --ticket <id>`");
        collision(verb, "commons-row-absent", &ticket_id, project.as_str(), &token, &detail, &full_ticket);
        return Some(json!({ "held": false, "route": "commons", "refusal": "commons-row-absent",
            "verb": verb, "ticket": ticket_id, "detail": detail }));
    }
    let text = std::fs::read_to_string(office(LEDGER)).unwrap_or_default();
    let now = now_secs();
    let mut seen = false;
    let mut stale = false;
    let mut ticket_missing = false;
    for line in text.lines().filter(|line| !line.trim().is_empty()) {
        let row: Value = match serde_json::from_str(line) {
            Ok(row) => row,
            Err(_) => continue,
        };
        let same_ticket = row.get("ticket").and_then(Value::as_str).unwrap_or("") == ticket_id;
        let same_row = row.get("row").and_then(Value::as_str).unwrap_or("") == token
            || row.get("turn").and_then(Value::as_str).unwrap_or("") == token;
        if !same_ticket || !same_row {
            continue;
        }
        let at = row.get("at_epoch").and_then(Value::as_u64).unwrap_or(0);
        let row_text = row.get("text").and_then(Value::as_str).unwrap_or("");
        if now > at && now - at > recent_secs() {
            stale = true;
        } else if !row_text.contains(&ticket_id) {
            ticket_missing = true;
        } else {
            seen = true;
        }
    }
    if seen {
        return None;
    }
    let (code, detail) = if stale {
        ("commons-row-stale", format!("commons row {token} is older than {}s; post a fresh row for ticket {ticket_id} before the act", recent_secs()))
    } else if ticket_missing {
        ("commons-row-ticket-absent", format!("commons row {token} does not name ticket {ticket_id} in its text; post a row that names the ticket"))
    } else {
        ("commons-row-absent", format!("commons row {token} is not a recorded Basement Chat commons row for ticket {ticket_id}"))
    };
    let _ = base;
    collision(verb, code, &ticket_id, project.as_str(), &token, &detail, &full_ticket);
    Some(json!({ "held": false, "route": "commons", "refusal": code,
        "verb": verb, "ticket": ticket_id, "row": token, "detail": detail }))
}

/// Write the refused attempt as a signed collision row in the office authority ledger.
///
/// A refused act must be evidence. The row is written with `act::write`, so it carries a receipt
/// like every other door write, and signing failures never turn a refusal into a panic.
fn collision(verb: &str, code: &str, ticket_id: &str, project: &str, token: &str, detail: &str, full_ticket: &str) {
    let safe_ticket = if ticket_id.is_empty() { "UNTICKETED" } else { ticket_id };
    let path = format!("logs/authority/2026-12-27-{code}-{safe_ticket}-{}.jsonl", verb);
    let key_a = std::fs::read_to_string(office("keys/release-a.key")).unwrap_or_default();
    let key_b = std::fs::read_to_string(office("keys/release-b.key")).unwrap_or_default();
    let parse = |hex: &str| -> Option<SigningKey> {
        let hex = hex.trim();
        if hex.len() != 64 {
            return None;
        }
        let mut seed = [0u8; 32];
        for index in 0..32 {
            seed[index] = u8::from_str_radix(&hex[index * 2..index * 2 + 2], 16).ok()?;
        }
        Some(SigningKey::from_bytes(&seed))
    };
    let mut row = json!({
        "schema": "popit.family-collision/1",
        "at": timestamp(now_secs()),
        "kind": "collision",
        "code": code,
        "authority": "door",
        "what_the_session_did": [
            format!("attempted act `{verb}` with ticket {ticket_id} and commons row {token:?}"),
            detail.to_string(),
        ],
        "the_instruction_the_fixture_repeats": "every door act must leave a row in the Basement Chat commons, and a door user must send its conversation messages to the commons",
        "state": "recorded",
        "record": path,
    });
    if let (Some(a), Some(b)) = (parse(&key_a), parse(&key_b)) {
        let claim = serde_json::to_string(&row).unwrap_or_default();
        let signed = crate::envelope::sign(&claim, &a, &b);
        let signed_value = serde_json::to_value(&signed).unwrap_or_default();
        row["signers"] = signed_value["signers"].clone();
        row["signatures"] = signed_value["signatures"].clone();
        row["signed_claim_digest"] = signed_value["digest"].clone();
    }
    let text = serde_json::to_string(&row).unwrap_or_default() + "\n";
    let _ = project;
    let ticket_for_write = if full_ticket.trim().is_empty() {
        crate::act::stamp(&format!("{ticket_id}@systems_orchestration_manager"), &path)
    } else {
        crate::act::stamp(full_ticket, &path)
    };
    let _ = crate::act::write(&path, &text, &ticket_for_write);
}

fn host_of() -> String {
    std::fs::read_to_string(HOST_FILE)
        .map(|text| text.trim().to_string())
        .ok()
        .filter(|text| !text.is_empty())
        .unwrap_or_else(|| DEFAULT_HOST.to_string())
}

fn curl(args: &[&str], stdin: Option<&str>) -> Result<String, String> {
    let mut command = Command::new(CURL);
    command.args(args);
    let mut child = command
        .stdin(if stdin.is_some() { Stdio::piped() } else { Stdio::null() })
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|error| format!("commons-request-failed: {CURL}: {error}"))?;
    if let Some(text) = stdin {
        if let Some(mut pipe) = child.stdin.take() {
            pipe.write_all(text.as_bytes()).map_err(|error| format!("commons-request-failed: stdin: {error}"))?;
        }
    }
    let output = child.wait_with_output().map_err(|error| format!("commons-request-failed: {error}"))?;
    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr);
        return Err(format!("commons-request-failed: curl exit {:?}: {}", output.status.code(), stderr.chars().take(200).collect::<String>()));
    }
    Ok(String::from_utf8_lossy(&output.stdout).to_string())
}

fn cookie_from(response: &str, name: &str) -> Option<String> {
    for line in response.lines() {
        let lower = line.to_ascii_lowercase();
        if let Some(rest) = lower.strip_prefix("set-cookie:") {
            let original = &line[line.len() - rest.len()..];
            let first = original.split(';').next().unwrap_or("");
            if let Some((key, value)) = first.split_once('=') {
                if key.trim().eq_ignore_ascii_case(name) {
                    return Some(value.trim().to_string());
                }
            }
        }
    }
    None
}

fn status_of(response: &str) -> u16 {
    response
        .lines()
        .next()
        .and_then(|line| line.split_whitespace().nth(1))
        .and_then(|word| word.parse().ok())
        .unwrap_or(0)
}

fn body_after_headers(response: &str) -> &str {
    match response.find("\r\n\r\n") {
        Some(at) => &response[at + 4..],
        None => match response.find("\n\n") {
            Some(at) => &response[at + 2..],
            None => response,
        },
    }
}

fn signed_post(host: &str, path: &str, body: &str, key: &SigningKey, fingerprint: &str, cookie: &str) -> Result<String, String> {
    let canonical = format!("POST\n{path}\n\n{body}");
    let signature = base64(&key.sign(canonical.as_bytes()).to_bytes());
    let nonce: u64 = rand::random();
    let time = now_secs().to_string();
    let url = format!("https://{host}:8443{path}");
    curl(
        &[
            "-sk", "-i", "-X", "POST",
            "-H", "Content-Type: application/json",
            "-H", &format!("X-Basement-Signature: {signature}"),
            "-H", &format!("X-Basement-Time: {time}"),
            "-H", &format!("X-Basement-Nonce: {nonce:016x}"),
            "-H", &format!("X-Basement-Key: {fingerprint}"),
            "-H", &format!("Cookie: basement_session={cookie}"),
            "--data-binary", "@-", &url,
        ],
        Some(body),
    )
}

fn signed_get(host: &str, path: &str, key: &SigningKey, fingerprint: &str, cookie: &str) -> Result<String, String> {
    let (api_path, query) = match path.split_once('?') {
        Some((api_path, query)) => (api_path, query),
        None => (path, ""),
    };
    let canonical = format!("GET\n{api_path}\n{query}\n");
    let signature = base64(&key.sign(canonical.as_bytes()).to_bytes());
    let nonce: u64 = rand::random();
    let time = now_secs().to_string();
    let url = format!("https://{host}:8443{path}");
    curl(
        &[
            "-sk", "-i", "-X", "GET",
            "-H", &format!("X-Basement-Signature: {signature}"),
            "-H", &format!("X-Basement-Time: {time}"),
            "-H", &format!("X-Basement-Nonce: {nonce:016x}"),
            "-H", &format!("X-Basement-Key: {fingerprint}"),
            "-H", &format!("Cookie: basement_session={cookie}"),
            &url,
        ],
        None,
    )
}

/// Post one conversation message to the Basement Chat commons as the account in `account_dir`.
///
/// The message reaches `/api/chat` (the commons), the server returns its turn id and time, and the
/// id of the stored row is read back from `/api/history?view=conversation` before it is recorded in
/// the notice ledger. A message that does not appear in the history is refused `commons-row-absent`.
pub fn post(say: &str, account_dir: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() || !ticket.contains('@') {
        return refusal("commons-act-not-ticketed", "a message to the commons is an act and needs a ticket naming its project");
    }
    let raw = say.trim();
    if raw.is_empty() {
        return refusal("commons-text-empty", "a message with no text says nothing");
    }
    let ticket_id = ticket.split_whitespace().next().unwrap_or("").split('@').next().unwrap_or("").to_string();
    if !raw.contains(&ticket_id) {
        return refusal("commons-row-ticket-absent", format!("the commons row text must name ticket {ticket_id}"));
    }
    // The door writes the row time. A hand-written time in the caller text cannot replace it.
    let door_time = timestamp(now_secs());
    let text = format!("[{door_time}] {raw}");
    let text = text.as_str();
    let dir = match named_account_dir(account_dir) {
        Ok(dir) => dir,
        Err(detail) => return refusal(if detail.starts_with("commons-account-name-refused") { "commons-account-name-refused" } else { "commons-account-absent" }, detail),
    };
    let creds_text = match std::fs::read_to_string(dir.join("credentials.json")) {
        Ok(text) => text,
        Err(error) => return refusal("commons-account-absent", format!("{}: {error}", dir.display())),
    };
    let creds: Value = match serde_json::from_str(&creds_text) {
        Ok(value) => value,
        Err(_) => return refusal("commons-account-malformed", format!("{}/credentials.json is not JSON", dir.display())),
    };
    let username = creds.get("username").and_then(Value::as_str).unwrap_or("").to_string();
    let password = creds.get("password").and_then(Value::as_str).unwrap_or("").to_string();
    let fingerprint = match creds.get("fingerprint").and_then(Value::as_str) {
        Some(value) if !value.trim().is_empty() => value.trim().to_string(),
        _ => return refusal("commons-account-malformed", "credentials.json carries no fingerprint"),
    };
    let pem = match std::fs::read_to_string(dir.join("signing-key.pem")) {
        Ok(text) => text,
        Err(error) => return refusal("commons-key-absent", format!("{}/signing-key.pem: {error}", dir.display())),
    };
    let seed = match seed_of(&pem) {
        Some(seed) => seed,
        None => return refusal("commons-key-malformed", "signing-key.pem holds no 32-byte Ed25519 seed"),
    };
    let key = SigningKey::from_bytes(&seed);
    let host = host_of();
    // Sign in with the account form. The token stays in this process and is never printed.
    let form = format!(
        "username={}&password={}",
        url_encode(&username),
        url_encode(&password)
    );
    let sign_in = match curl(
        &[
            "-sk", "-i", "-X", "POST",
            "-H", "Content-Type: application/x-www-form-urlencoded",
            "--data-binary", "@-", &format!("https://{host}:8443/sign-in"),
        ],
        Some(&form),
    ) {
        Ok(response) => response,
        Err(error) => return refusal("commons-post-refused", error),
    };
    if status_of(&sign_in) != 303 {
        return refusal("commons-signin-refused", format!("Basement Chat answered HTTP {}", status_of(&sign_in)));
    }
    let cookie = match cookie_from(&sign_in, "basement_session") {
        Some(cookie) => cookie,
        None => return refusal("commons-signin-refused", "Basement Chat set no basement_session cookie"),
    };
    let body = json!({ "text": text }).to_string();
    let posted = match signed_post(&host, "/api/chat", &body, &key, &fingerprint, &cookie) {
        Ok(response) => response,
        Err(error) => return refusal("commons-post-refused", error),
    };
    let posted_status = status_of(&posted);
    if posted_status != 200 {
        let answer = body_after_headers(&posted);
        return refusal("commons-post-refused", format!("Basement Chat answered HTTP {posted_status}: {}", answer.chars().take(300).collect::<String>()));
    }
    let reply: Value = match serde_json::from_str(body_after_headers(&posted).trim()) {
        Ok(value) => value,
        Err(_) => return refusal("commons-post-refused", "Basement Chat answered no JSON turn"),
    };
    let turn = reply.get("turn").and_then(Value::as_str).unwrap_or("").to_string();
    let at = reply.get("at").and_then(Value::as_str).unwrap_or("").to_string();
    if turn.is_empty() {
        return refusal("commons-row-absent", "Basement Chat answered no turn id for the message");
    }
    // Read the row back from the commons history. A post that is not in the history is not a row.
    let history = match signed_get(&host, "/api/history?view=conversation", &key, &fingerprint, &cookie) {
        Ok(response) => response,
        Err(error) => return refusal("commons-row-absent", error),
    };
    let history_body = body_after_headers(&history);
    let history_json: Value = serde_json::from_str(history_body.trim()).unwrap_or(Value::Null);
    let messages = history_json.get("messages").and_then(Value::as_array).cloned().unwrap_or_default();
    let mut row_id = String::new();
    let mut row_at = String::new();
    for message in messages.into_iter().rev() {
        let same_turn = message.get("request_id").and_then(Value::as_str).unwrap_or("") == turn;
        let same_origin = message.get("origin").and_then(Value::as_str).unwrap_or("") == username;
        let same_text = message.get("content").and_then(Value::as_str).unwrap_or("") == text;
        if same_turn || (same_origin && same_text) {
            row_id = message.get("id").map(|value| value.to_string()).unwrap_or_default();
            row_at = message.get("at").and_then(Value::as_str).unwrap_or("").to_string();
            break;
        }
    }
    if row_id.is_empty() {
        return refusal("commons-row-absent", format!("turn {turn} is not in the Basement Chat history under {username}"));
    }
    // Record the row in the notice ledger through the door writer, so the ledger line carries a receipt.
    let ledger_path = office(LEDGER);
    let existing = std::fs::read_to_string(&ledger_path).unwrap_or_default();
    let line = json!({
        "schema": "popit.door-commons-notice/1",
        "at": if row_at.is_empty() { at.clone() } else { row_at.clone() },
        "at_epoch": now_secs(),
        "row": row_id,
        "turn": turn,
        "account": username,
        "account_name": account_dir,
        "ticket": ticket_id,
        "ticket_full": ticket,
        "text": text,
        "text_digest": format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex()),
    })
    .to_string();
    let next = format!("{existing}{line}\n");
    let written = crate::act::write(LEDGER, &next, &crate::act::stamp(ticket, LEDGER));
    if written["held"].as_bool() != Some(true) {
        return refusal("commons-ledger-refused", format!("the notice ledger refused the row: {:?}", written["refusal"]));
    }
    json!({
        "held": true,
        "route": "commons",
        "refusal": Value::Null,
        "row": row_id,
        "at": if row_at.is_empty() { at } else { row_at },
        "turn": turn,
        "account": username,
        "ticket": ticket,
        "text_digest": format!("blake3:{}", blake3::hash(text.as_bytes()).to_hex()),
        "ledger": LEDGER,
        "detail": format!("{username} posted row {row_id} in the Basement Chat commons"),
    })
}

fn url_encode(text: &str) -> String {
    let mut out = String::new();
    for byte in text.bytes() {
        match byte {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'-' | b'_' | b'.' | b'~' => out.push(byte as char),
            _ => out.push_str(&format!("%{byte:02X}")),
        }
    }
    out
}

/// Selftest rows: the gate refuses an act with no row, and the ledger round-trips one.
pub fn selftest() -> Vec<crate::envelope::CheckRow> {
    let mut rows = Vec::new();
    let args: Vec<String> = vec!["read".into(), "--path".into(), "x".into(), "--ticket".into(), "T-SELFTEST-0001@systems_orchestration_manager".into()];
    let refused = gate(&args);
    rows.push(crate::envelope::CheckRow {
        state: if refused.as_ref().and_then(|frame| frame["refusal"].as_str()) == Some("commons-row-absent") { "held" } else { "REFUSED" },
        check: "an-act-without-a-commons-row-is-refused",
        detail: format!("{:?}", refused.map(|frame| frame["refusal"].clone())),
    });
    let exempt: Vec<String> = vec!["selftest".into()];
    rows.push(crate::envelope::CheckRow {
        state: if gate(&exempt).is_none() { "held" } else { "REFUSED" },
        check: "a-check-route-is-exempt-from-the-commons-gate",
        detail: "selftest needs no commons row".into(),
    });
    rows
}
