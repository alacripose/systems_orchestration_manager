//! The commons outbox: a local queue of commons notices that waits for the tunnel.
//!
//! Each writing door act queues one row with the actor, the act, the row id and the time. Queueing writes
//! the row and returns at once, so an act never waits on a send. `flush` sends each pending row as the
//! acting civilian's own signed Basement Chat request to the address kept in `orchestration-devkit/outbox-address.txt`.
//! A row that lands is removed from the queue and appended to the sent file, so the queue stays short and
//! the receipts stay readable. A row that fails stays pending with its attempt count and last refusal.
use ed25519_dalek::{Signer, SigningKey};
use rand::RngCore;
use serde_json::{json, Value};
use std::io::Write;
use std::path::{Path, PathBuf};

const ADDRESS_FILE: &str = "orchestration-devkit/outbox-address.txt";

fn state_path(root: &Path, override_path: &str) -> PathBuf {
    if override_path.trim().is_empty() {
        root.join("logs/records/commons-outbox.jsonl")
    } else if Path::new(override_path).is_absolute() {
        PathBuf::from(override_path)
    } else {
        root.join(override_path)
    }
}

fn sent_path(root: &Path, override_path: &str) -> PathBuf {
    let queue = state_path(root, override_path);
    let text = queue.to_string_lossy().to_string();
    let sent = if let Some(stem) = text.strip_suffix(".jsonl") {
        format!("{stem}.sent.jsonl")
    } else {
        format!("{text}.sent.jsonl")
    };
    PathBuf::from(sent)
}

fn lock_path(root: &Path, override_path: &str) -> PathBuf {
    PathBuf::from(format!("{}.lock", state_path(root, override_path).to_string_lossy()))
}

struct Lock(PathBuf);
impl Drop for Lock {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.0);
    }
}

fn read_rows(path: &Path) -> Result<Vec<Value>, String> {
    if !path.exists() {
        return Ok(Vec::new());
    }
    let text = std::fs::read_to_string(path).map_err(|error| error.to_string())?;
    let mut rows = Vec::new();
    for (index, line) in text.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let row: Value = serde_json::from_str(line).map_err(|error| format!("line {}: {}", index + 1, error))?;
        rows.push(row);
    }
    Ok(rows)
}

fn write_rows(path: &Path, rows: &[Value]) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    }
    let mut text = String::new();
    for row in rows {
        text.push_str(&serde_json::to_string(row).map_err(|error| error.to_string())?);
        text.push('\n');
    }
    let tmp = PathBuf::from(format!("{}.tmp", path.to_string_lossy()));
    {
        let mut file = std::fs::File::create(&tmp).map_err(|error| error.to_string())?;
        file.write_all(text.as_bytes()).map_err(|error| error.to_string())?;
        file.sync_all().ok();
    }
    std::fs::rename(&tmp, path).map_err(|error| error.to_string())
}

fn append_row(path: &Path, row: &Value) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    }
    let mut file = std::fs::OpenOptions::new().create(true).append(true).open(path).map_err(|error| error.to_string())?;
    writeln!(file, "{}", serde_json::to_string(row).map_err(|error| error.to_string())?).map_err(|error| error.to_string())
}

fn valid_row_id(row_id: &str) -> bool {
    !row_id.is_empty()
        && row_id
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_' || c == '.' || c == ':')
}

/// The Basement Chat turn id for a row. The server drops a repeat turn id and refuses a turn id that is
/// not 8 to 64 letters, digits, '-' or '_'. A row id that fits is the turn id itself; any other row id
/// maps to the same stable turn id every time, so a repeat is still dropped.
fn turn_for(row_id: &str) -> String {
    let fits = (8..=64).contains(&row_id.len())
        && row_id.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_');
    if fits {
        row_id.to_string()
    } else {
        format!("r-{}", &blake3::hash(row_id.as_bytes()).to_hex()[..24])
    }
}

/// A notice row id derived from what was done and the time, not from the caller.
pub fn notice_row_id(kind: &str, key: &str) -> String {
    let cleaned: String = key
        .chars()
        .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
        .collect::<String>();
    let cleaned = cleaned.trim_matches('-');
    let short: String = cleaned.chars().take(28).collect();
    let short = short.trim_end_matches('-');
    let secs = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_secs())
        .unwrap_or(0);
    format!("r-{kind}-{short}-{secs:x}")
}

/// One short line in the actor's own voice: who acted, what the act was, the row id and the time.
fn row_body(actor: &str, act: &str, row_id: &str, time: &str) -> String {
    let clean = |text: &str| text.split_whitespace().collect::<Vec<_>>().join(" ");
    format!(
        "I am {}. I did {}. Row {} at {}.",
        clean(actor),
        clean(act),
        clean(row_id),
        clean(time)
    )
}

pub fn new_row_id(verb: &str) -> String {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_nanos())
        .unwrap_or(0);
    let word: String = verb.chars().filter(|c| c.is_ascii_alphanumeric()).take(12).collect();
    format!("r-{word}-{nanos:x}")
}

/// The acting civilian: `DEVKIT_ACTOR` when set, else the `Author` line of the ticket, else the life
/// named in the path or branch, else `unknown`.
pub fn resolve_actor(root: &Path, ticket: &str, hint: &str) -> String {
    if let Ok(name) = std::env::var("DEVKIT_ACTOR") {
        if !name.trim().is_empty() {
            return clean_actor(&name);
        }
    }
    let ticket_text = std::fs::read_to_string(
        root.join("tickets").join(format!("{}.md", crate::ratchet::ticket_id(ticket))),
    )
    .unwrap_or_default();
    for line in ticket_text.lines() {
        let trimmed = line.trim();
        if let Some(at) = trimmed.find("Author ") {
            let after = &trimmed[at + 7..];
            if let Some(word) = after.split_whitespace().next() {
                let name = word.trim_matches(|c: char| !c.is_alphabetic() && c != '-');
                if !name.is_empty() {
                    return name.to_string();
                }
            }
        }
    }
    let spelled = hint.replace('\\', "/");
    let name: String = if let Some(at) = spelled.find("/lives/") {
        spelled[at + 7..].split('/').next().unwrap_or("").to_string()
    } else {
        spelled.split('/').next().unwrap_or("").trim_end_matches(':').to_string()
    };
    if !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
        let mut chars = name.chars();
        if let Some(first) = chars.next() {
            return format!("{}{}", first.to_uppercase(), chars.as_str());
        }
    }
    "unknown".to_string()
}

fn clean_actor(name: &str) -> String {
    name.split_whitespace().next().unwrap_or("unknown").trim_matches(|c: char| !c.is_alphanumeric() && c != '-').to_string()
}

/// Queue one row for an act. Never sends and never fails the act: a queue fault is swallowed here and the
/// act carries on.
pub fn note(root: &Path, ticket: &str, verb: &str, detail: &str) {
    let override_path = std::env::var("DEVKIT_OUTBOX_STATE").unwrap_or_default();
    let actor = resolve_actor(root, ticket, detail);
    let row_id = new_row_id(verb);
    let act = if detail.trim().is_empty() { verb.to_string() } else { format!("{verb} {detail}") };
    let _ = enqueue(root, &actor, &act, &row_id, &override_path);
}

/// Queue one row. No send happens here, so the caller is never blocked by the tunnel.
pub fn enqueue(root: &Path, actor: &str, act: &str, row_id: &str, state_override: &str) -> Value {
    if actor.trim().is_empty() || act.trim().is_empty() || row_id.trim().is_empty() {
        return json!({ "held": false, "route": "outbox", "refusal": "outbox-field-absent",
            "detail": "a queued row names the actor, the act and the row id" });
    }
    if !valid_row_id(row_id) {
        return json!({ "held": false, "route": "outbox", "refusal": "outbox-row-id-invalid",
            "detail": "a row id holds letters, digits, '-', '_', '.' or ':' only", "row_id": row_id });
    }
    let path = state_path(root, state_override);
    let sent_file = sent_path(root, state_override);
    let mut rows = match read_rows(&path) {
        Ok(rows) => rows,
        Err(detail) => return json!({ "held": false, "route": "outbox", "refusal": "outbox-state-unreadable",
            "detail": detail, "state": path.display().to_string() }),
    };
    let sent_rows = read_rows(&sent_file).unwrap_or_default();
    let exists = rows.iter().chain(sent_rows.iter()).any(|row| row.get("row_id").and_then(Value::as_str) == Some(row_id));
    if exists {
        return json!({ "held": false, "route": "outbox", "refusal": "outbox-row-exists",
            "detail": "a row with this id is already queued or sent", "row_id": row_id,
            "state": path.display().to_string() });
    }
    let time = crate::utc_now_iso();
    let row = json!({
        "row_id": row_id,
        "actor": actor,
        "act": act,
        "time": time,
        "text": row_body(actor, act, row_id, &time),
        "state": "pending",
        "attempts": 0,
        "last_refusal": Value::Null,
    });
    rows.push(row.clone());
    if let Err(detail) = write_rows(&path, &rows) {
        return json!({ "held": false, "route": "outbox", "refusal": "outbox-state-unwritable",
            "detail": detail, "state": path.display().to_string() });
    }
    let waiting = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    json!({ "held": true, "route": "outbox", "action": "queue", "row": row, "waiting": waiting,
        "summary": format!("{waiting} row(s) waiting"), "state": path.display().to_string(),
        "refusal": Value::Null })
}

/// Why the account of a pending row cannot be used, or `None` when it can. A missing account is a
/// visible warning in `status`, never silent.
fn account_warning(root: &Path, actor: &str, account_override: &str) -> Option<String> {
    let file = account_path(root, actor, account_override);
    let text = match std::fs::read_to_string(&file) {
        Ok(text) => text,
        Err(_) => return Some(format!("account missing for {actor}: {}", file.display())),
    };
    let account: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(_) => return Some(format!("account unreadable for {actor}: {}", file.display())),
    };
    let username = account.get("username").and_then(Value::as_str).unwrap_or("").trim();
    if !username.is_empty() && !username.eq_ignore_ascii_case(actor.trim()) {
        return Some(format!("account for {actor} names another actor: {username}"));
    }
    let pem = account.get("private_key_pem").and_then(Value::as_str).unwrap_or("");
    let fingerprint = account.get("fingerprint").and_then(Value::as_str).unwrap_or("");
    let session = account.get("session").and_then(Value::as_str).unwrap_or("");
    if username.is_empty() || pem.is_empty() || fingerprint.is_empty() || session.is_empty() {
        return Some(format!("account incomplete for {actor}: {}", file.display()));
    }
    None
}

/// Count what waits, and say it plainly.
pub fn status(root: &Path, state_override: &str, account_override: &str) -> Value {
    let path = state_path(root, state_override);
    let sent_file = sent_path(root, state_override);
    let rows = match read_rows(&path) {
        Ok(rows) => rows,
        Err(detail) => return json!({ "held": false, "route": "outbox", "refusal": "outbox-state-unreadable",
            "detail": detail, "state": path.display().to_string() }),
    };
    let sent_rows = read_rows(&sent_file).unwrap_or_default();
    let waiting = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let sent = sent_rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("sent")).count();
    let mut warnings: Vec<String> = Vec::new();
    let mut warned_actors: Vec<String> = Vec::new();
    for row in rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")) {
        let actor = row.get("actor").and_then(Value::as_str).unwrap_or("");
        if warned_actors.iter().any(|seen| seen == actor) {
            continue;
        }
        warned_actors.push(actor.to_string());
        if let Some(warning) = account_warning(root, actor, account_override) {
            warnings.push(warning);
        }
    }
    json!({ "held": true, "route": "outbox", "action": "status", "waiting": waiting, "sent": sent,
        "total": waiting + sent, "summary": format!("{waiting} row(s) waiting"), "rows": rows,
        "warnings": warnings,
        "state": path.display().to_string(), "sent_file": sent_file.display().to_string(),
        "refusal": Value::Null })
}

/// The commons address, read from one small file in the office. A missing file means no address:
/// the rows wait and nothing is sent.
fn address(root: &Path) -> String {
    std::fs::read_to_string(root.join(ADDRESS_FILE))
        .unwrap_or_default()
        .lines()
        .map(str::trim)
        .find(|line| !line.is_empty() && !line.starts_with('#'))
        .unwrap_or("")
        .to_string()
}

fn address_allowed(url: &str) -> bool {
    let lower = url.to_lowercase();
    lower.starts_with("https://") || lower.starts_with("http://127.0.0.1") || lower.starts_with("http://localhost")
}

fn base64_encode(bytes: &[u8]) -> String {
    const TABLE: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut out = String::new();
    for chunk in bytes.chunks(3) {
        let b = [chunk[0], *chunk.get(1).unwrap_or(&0), *chunk.get(2).unwrap_or(&0)];
        out.push(TABLE[(b[0] >> 2) as usize] as char);
        out.push(TABLE[(((b[0] & 0x03) << 4) | (b[1] >> 4)) as usize] as char);
        if chunk.len() > 1 {
            out.push(TABLE[(((b[1] & 0x0f) << 2) | (b[2] >> 6)) as usize] as char);
        } else {
            out.push('=');
        }
        if chunk.len() > 2 {
            out.push(TABLE[(b[2] & 0x3f) as usize] as char);
        } else {
            out.push('=');
        }
    }
    out
}

fn base64_decode(text: &str) -> Option<Vec<u8>> {
    let mut out = Vec::new();
    let mut buf = 0u32;
    let mut bits = 0u32;
    for c in text.chars() {
        if c.is_whitespace() || c == '=' {
            continue;
        }
        let val = match c {
            'A'..='Z' => c as u32 - 'A' as u32,
            'a'..='z' => c as u32 - 'a' as u32 + 26,
            '0'..='9' => c as u32 - '0' as u32 + 52,
            '+' => 62,
            '/' => 63,
            _ => return None,
        };
        buf = (buf << 6) | val;
        bits += 6;
        if bits >= 8 {
            bits -= 8;
            out.push(((buf >> bits) & 0xff) as u8);
        }
    }
    Some(out)
}

/// The 32-byte seed inside a PKCS#8 Ed25519 PEM private key.
fn pkcs8_seed(pem: &str) -> Option<Vec<u8>> {
    let body: String = pem
        .lines()
        .filter(|line| !line.starts_with("-----"))
        .collect::<Vec<_>>()
        .join("");
    let der = base64_decode(&body)?;
    if der.len() >= 48 {
        for at in 0..der.len().saturating_sub(35) {
            if der[at] == 0x04 && der[at + 1] == 0x22 && der[at + 2] == 0x04 && der[at + 3] == 0x20 {
                return Some(der[at + 4..at + 36].to_vec());
            }
        }
        return Some(der[der.len() - 32..].to_vec());
    }
    None
}

fn account_path(root: &Path, actor: &str, override_path: &str) -> PathBuf {
    if !override_path.trim().is_empty() {
        return PathBuf::from(override_path);
    }
    let name = actor.trim().to_lowercase().replace(' ', "-");
    root.join("private/commons").join(format!("{name}.json"))
}

/// The exact body sent for one row. The row id travels as the turn id, so the server drops a repeat.
fn request_for(row_id: &str, text: &str) -> String {
    json!({ "text": text, "turn": turn_for(row_id) }).to_string()
}

fn nonce_hex() -> String {
    let mut nonce_bytes = [0u8; 16];
    rand::thread_rng().fill_bytes(&mut nonce_bytes);
    nonce_bytes.iter().map(|b| format!("{b:02x}")).collect::<String>()
}

fn unix_now() -> String {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_secs())
        .unwrap_or(0)
        .to_string()
}

/// The signed POST for one row. The row id stays the request id in the body, so a repeat after a
/// timeout is the same turn and the server drops it. Returns `(landed, timed_out, detail)`.
fn post_row_once(url: &str, body: &str, key: &SigningKey, fingerprint: &str, session: &str, timeout_from_flag: u64) -> (bool, bool, String) {
    let canonical = format!("POST\n/api/chat\n\n{body}");
    let signature = base64_encode(&key.sign(canonical.as_bytes()).to_bytes());
    let timeout = timeout_from_flag.clamp(1, 60);
    let output = std::process::Command::new("curl")
        .args(["-sSk", "--connect-timeout", "2", "--max-time", &timeout.to_string(), "-X", "POST"])
        .arg("-H").arg("Content-Type: application/json")
        .arg("-H").arg(format!("X-Basement-Signature: {signature}"))
        .arg("-H").arg(format!("X-Basement-Time: {}", unix_now()))
        .arg("-H").arg(format!("X-Basement-Nonce: {}", nonce_hex()))
        .arg("-H").arg(format!("X-Basement-Key: {fingerprint}"))
        .arg("-H").arg(format!("Cookie: {session}"))
        .arg("--data-binary").arg(body)
        .arg(url)
        .arg("-w").arg("\n%{http_code}")
        .output();
    match output {
        Ok(done) => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let stderr = String::from_utf8_lossy(&done.stderr).to_string();
            let code = stdout.lines().last().map(|line| line.trim().to_string()).unwrap_or_default();
            if done.status.success() && code.starts_with('2') {
                (true, false, String::new())
            } else if done.status.success() && !code.trim().is_empty() {
                (false, false, format!("http-{code}"))
            } else {
                let timed_out = done.status.code() == Some(28) || stderr.to_lowercase().contains("timed out");
                let why = if stderr.trim().is_empty() { format!("curl-exit-{:?}", done.status.code()) } else { stderr.trim().chars().take(160).collect() };
                (false, timed_out, why)
            }
        }
        Err(error) => (false, false, format!("curl-not-runnable: {error}")),
    }
}

fn turn_check_url(url: &str, turn_id: &str) -> String {
    let base = url.trim_end_matches('/');
    match base.strip_suffix("/api/chat") {
        Some(prefix) => format!("{prefix}/api/turn/{turn_id}"),
        None => format!("{base}/api/turn/{turn_id}"),
    }
}

/// Check whether the row already landed under its request id after a POST timeout. A 200 means the
/// turn exists; a 404 means it does not. Any other answer is unknown and does not authorize a retry.
fn turn_landed(url: &str, turn_id: &str, key: &SigningKey, fingerprint: &str, session: &str, timeout_from_flag: u64) -> Result<bool, String> {
    let check_url = turn_check_url(url, turn_id);
    let path = format!("/api/turn/{turn_id}");
    let canonical = format!("GET\n{path}\n\n");
    let signature = base64_encode(&key.sign(canonical.as_bytes()).to_bytes());
    let timeout = timeout_from_flag.clamp(1, 60);
    let output = std::process::Command::new("curl")
        .args(["-sSk", "--connect-timeout", "2", "--max-time", &timeout.to_string(), "-X", "GET"])
        .arg("-H").arg(format!("X-Basement-Signature: {signature}"))
        .arg("-H").arg(format!("X-Basement-Time: {}", unix_now()))
        .arg("-H").arg(format!("X-Basement-Nonce: {}", nonce_hex()))
        .arg("-H").arg(format!("X-Basement-Key: {fingerprint}"))
        .arg("-H").arg(format!("Cookie: {session}"))
        .arg("-H").arg("Accept: application/json")
        .arg(&check_url)
        .arg("-w").arg("\n%{http_code}")
        .output();
    match output {
        Ok(done) => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let stderr = String::from_utf8_lossy(&done.stderr).to_string();
            let code = stdout.lines().last().map(|line| line.trim().to_string()).unwrap_or_default();
            if done.status.success() && code == "200" {
                Ok(true)
            } else if done.status.success() && code == "404" {
                Ok(false)
            } else if done.status.success() && !code.is_empty() {
                Err(format!("http-{code}"))
            } else {
                let why = if stderr.trim().is_empty() { format!("curl-exit-{:?}", done.status.code()) } else { stderr.trim().chars().take(160).collect() };
                Err(why)
            }
        }
        Err(error) => Err(format!("curl-not-runnable: {error}")),
    }
}

/// The signed request for one row: the acting civilian's own account signs the canonical request and
/// carries its own cookie. An account whose username is not this actor is refused, never borrowed.
/// A timeout on the POST checks the request id first and retries only when the turn is absent.
fn send_row(url: &str, row: &Value, account: &Value, actor: &str, timeout_from_flag: u64) -> Result<(bool, String), String> {
    let username = account.get("username").and_then(Value::as_str).unwrap_or("").trim();
    if username.is_empty() {
        return Err("outbox-account-incomplete".to_string());
    }
    if !username.eq_ignore_ascii_case(actor.trim()) {
        return Err("outbox-account-mismatch".to_string());
    }
    let pem = account.get("private_key_pem").and_then(Value::as_str).unwrap_or("");
    let fingerprint = account.get("fingerprint").and_then(Value::as_str).unwrap_or("");
    let session = account.get("session").and_then(Value::as_str).unwrap_or("");
    if pem.is_empty() || fingerprint.is_empty() || session.is_empty() {
        return Err("outbox-account-incomplete".to_string());
    }
    let seed = pkcs8_seed(pem).ok_or_else(|| "outbox-account-key-invalid".to_string())?;
    let secret: [u8; 32] = seed.try_into().map_err(|_| "outbox-account-key-invalid".to_string())?;
    let key = SigningKey::from_bytes(&secret);
    let text = row.get("text").and_then(Value::as_str).unwrap_or("").to_string();
    let row_id = row.get("row_id").and_then(Value::as_str).unwrap_or("");
    let turn_id = turn_for(row_id);
    // The server keys a repeated request by its turn id, so the row id is the turn id.
    let body = request_for(row_id, &text);
    for attempt in 0..=1 {
        let (landed, timed_out, detail) = post_row_once(url, &body, &key, fingerprint, session, timeout_from_flag);
        if landed {
            return Ok((true, String::new()));
        }
        if !timed_out {
            return Ok((false, detail));
        }
        match turn_landed(url, &turn_id, &key, fingerprint, session, timeout_from_flag) {
            Ok(true) => return Ok((true, String::new())),
            Ok(false) if attempt == 0 => continue,
            Ok(false) => return Ok((false, format!("{detail}; retried once; turn still absent"))),
            Err(why) => return Ok((false, format!("outbox-landed-check-failed: {why}"))),
        }
    }
    Ok((false, "outbox-send-failed".to_string()))
}

/// Try to send each pending row once. A row that lands moves from the queue to the sent file and is
/// never sent again by this outbox. The row id travels in the request, so the receiver can also drop
/// a repeat after a crash between the answer and the move.
pub fn flush(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, one: bool) -> Value {
    flush_at(root, timeout_from_flag, state_override, account_override, None, one, None)
}

/// Flush one queued row by id and leave every other pending row untouched.
pub fn flush_row(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, row_id: &str) -> Value {
    flush_at(root, timeout_from_flag, state_override, account_override, None, false, Some(row_id))
}

fn flush_at(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, address_override: Option<&str>, one: bool, only_row: Option<&str>) -> Value {
    let path = state_path(root, state_override);
    let sent_file = sent_path(root, state_override);
    let lock = lock_path(root, state_override);
    if let Some(parent) = lock.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let lock_file = match std::fs::OpenOptions::new().write(true).create_new(true).open(&lock) {
        Ok(file) => file,
        Err(_) => {
            return json!({ "held": false, "route": "outbox", "refusal": "outbox-busy",
                "detail": "another flush holds the outbox lock", "lock": lock.display().to_string() });
        }
    };
    drop(lock_file);
    let _guard = Lock(lock);
    let mut rows = match read_rows(&path) {
        Ok(rows) => rows,
        Err(detail) => return json!({ "held": false, "route": "outbox", "refusal": "outbox-state-unreadable",
            "detail": detail, "state": path.display().to_string() }),
    };
    let mut rest_after_one: Vec<Value> = Vec::new();
    if one {
        if let Some(at) = rows.iter().position(|row| row.get("state").and_then(Value::as_str) == Some("pending")) {
            rest_after_one = rows.split_off(at + 1);
        }
    }
    for row in rows.iter_mut() {
        if row.get("text").and_then(Value::as_str).map(|t| t.trim().is_empty()).unwrap_or(true) {
            let actor = row.get("actor").and_then(Value::as_str).unwrap_or("");
            let act = row.get("act").and_then(Value::as_str).unwrap_or("");
            let row_id = row.get("row_id").and_then(Value::as_str).unwrap_or("");
            let time = row.get("time").and_then(Value::as_str).unwrap_or("");
            row["text"] = json!(row_body(actor, act, row_id, time));
        }
    }
    let waiting = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let url = match address_override {
        Some(url) => url.to_string(),
        None => address(root),
    };
    if waiting == 0 {
        return json!({ "held": true, "route": "outbox", "action": "flush", "sent": 0, "waiting": 0,
            "summary": "0 row(s) waiting", "state": path.display().to_string(), "sent_file": sent_file.display().to_string(),
            "refusal": Value::Null });
    }
    if url.is_empty() {
        return json!({ "held": false, "route": "outbox", "action": "flush", "sent": 0, "waiting": waiting,
            "summary": format!("{waiting} row(s) waiting"), "refusal": "outbox-address-absent",
            "detail": format!("no address in {ADDRESS_FILE}; the rows stay queued"),
            "state": path.display().to_string() });
    }
    if !address_allowed(&url) {
        return json!({ "held": false, "route": "outbox", "action": "flush", "sent": 0, "waiting": waiting,
            "refusal": "outbox-url-insecure", "detail": "only https addresses, or a loopback stand-in, are allowed",
            "state": path.display().to_string() });
    }
    let mut sent_now = 0u64;
    let mut failures = 0u64;
    let mut last_refusal_code = String::new();
    let mut keep: Vec<Value> = Vec::new();
    let mut sent_rows = read_rows(&sent_file).unwrap_or_default();
    let sent_ids: Vec<String> = sent_rows
        .iter()
        .filter_map(|row| row.get("row_id").and_then(Value::as_str).map(str::to_string))
        .collect();
    for mut row in rows.into_iter() {
        if row.get("state").and_then(Value::as_str) != Some("pending") {
            keep.push(row);
            continue;
        }
        let actor = row.get("actor").and_then(Value::as_str).unwrap_or("").to_string();
        let row_id = row.get("row_id").and_then(Value::as_str).unwrap_or("").to_string();
        if let Some(only) = only_row {
            if row_id != only {
                keep.push(row);
                continue;
            }
        }
        if sent_rows.iter().any(|sent| sent.get("row_id").and_then(Value::as_str) == Some(row_id.as_str())) || sent_ids.iter().any(|id| id == &row_id) {
            // The sent file already holds this row id: drop the queue copy, never send it again.
            sent_now += 1;
            continue;
        }
        let account_file = account_path(root, &actor, account_override);
        let account: Value = match std::fs::read_to_string(&account_file)
            .ok()
            .and_then(|text| serde_json::from_str(&text).ok())
        {
            Some(value) => value,
            None => {
                failures += 1;
                last_refusal_code = "outbox-account-absent".to_string();
                row["attempts"] = json!(row.get("attempts").and_then(Value::as_u64).unwrap_or(0) + 1);
                row["last_refusal"] = json!(format!("outbox-account-absent: {}", account_file.display()));
                keep.push(row);
                continue;
            }
        };
        row["attempts"] = json!(row.get("attempts").and_then(Value::as_u64).unwrap_or(0) + 1);
        match send_row(&url, &row, &account, &actor, timeout_from_flag) {
            Ok((true, _)) => {
                let mut receipt = row.clone();
                receipt["state"] = json!("sent");
                receipt["sent_at"] = json!(crate::utc_now_iso());
                receipt["last_refusal"] = Value::Null;
                // Append the receipt first, then drop the queue copy: a crash between them can only
                // resend, and the row id lets the receiver drop the repeat.
                if let Err(detail) = append_row(&sent_file, &receipt) {
                    failures += 1;
                    last_refusal_code = "outbox-state-unwritable".to_string();
                    row["last_refusal"] = json!(format!("outbox-state-unwritable: {detail}"));
                    keep.push(row);
                    continue;
                }
                sent_rows.push(receipt);
                sent_now += 1;
            }
            Ok((false, detail)) => {
                failures += 1;
                last_refusal_code = "outbox-send-failed".to_string();
                row["last_refusal"] = json!(detail);
                keep.push(row);
            }
            Err(code) => {
                failures += 1;
                last_refusal_code = code.clone();
                row["last_refusal"] = json!(code);
                keep.push(row);
            }
        }
    }
    keep.extend(rest_after_one);
    if let Err(detail) = write_rows(&path, &keep) {
        return json!({ "held": false, "route": "outbox", "action": "flush", "refusal": "outbox-state-unwritable",
            "detail": detail, "state": path.display().to_string() });
    }
    let waiting_now = keep.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let refusal = if failures == 0 { Value::Null } else { json!(if last_refusal_code.is_empty() { "outbox-send-failed".to_string() } else { last_refusal_code }) };
    json!({ "held": failures == 0, "route": "outbox", "action": "flush", "sent": sent_now, "failed": failures,
        "waiting": waiting_now, "summary": format!("{waiting_now} row(s) waiting"),
        "refusal": refusal, "url": url, "state": path.display().to_string(),
        "sent_file": sent_file.display().to_string() })
}

struct ChildGuard(std::process::Child);
impl Drop for ChildGuard {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

/// Repeat the outbox proof from the door. This starts the LOCAL stand-in on loopback, makes a throwaway
/// test account in the office, and runs five checks: a queued row is accepted, a repeated row id is
/// dropped, a bad signature is refused, a request outside the 300-second window is refused, and a
/// repeated nonce is refused. It sends nothing outside this machine and is not the live commons.
pub fn probe(root: &Path, ticket: &str) -> Value {
    let notice = "LOCAL STAND-IN ONLY: this route starts a loopback copy of the Basement Chat /api/chat check on 127.0.0.1 and sends nothing to the live commons.";
    let fail = |step: &str, detail: String| -> Value {
        json!({ "held": false, "route": "outbox-probe", "local_standin": true, "notice": notice,
            "ticket": ticket, "refusal": "outbox-probe-failed", "step": step, "detail": detail })
    };
    let run_dir = root.join("probes/T-BUFFY-0045/outbox/probe-route");
    let _ = std::fs::remove_dir_all(&run_dir);
    if let Err(error) = std::fs::create_dir_all(&run_dir) {
        return fail("run-dir", error.to_string());
    }
    let account_file = run_dir.join("account.json");
    let account_text = account_file.to_string_lossy().to_string();
    let made = std::process::Command::new("node")
        .args(["probes/T-BUFFY-0045/outbox-test-account.mjs", &account_text])
        .current_dir(root)
        .output();
    match made {
        Ok(done) if done.status.success() => {}
        Ok(done) => return fail("test-account", String::from_utf8_lossy(&done.stderr).chars().take(300).collect()),
        Err(error) => return fail("test-account", format!("node not runnable: {error}")),
    }
    let listener = match std::net::TcpListener::bind("127.0.0.1:0") {
        Ok(listener) => listener,
        Err(error) => return fail("loopback-port", error.to_string()),
    };
    let port = match listener.local_addr() {
        Ok(addr) => addr.port(),
        Err(error) => return fail("loopback-port", error.to_string()),
    };
    drop(listener);
    let received_file = run_dir.join("received.jsonl");
    let attempts_file = run_dir.join("attempts.jsonl");
    let received_text = received_file.to_string_lossy().to_string();
    let attempts_text = attempts_file.to_string_lossy().to_string();
    let child = std::process::Command::new("node")
        .args([
            "probes/T-BUFFY-0045/outbox-standin.mjs",
            &port.to_string(),
            &received_text,
            &attempts_text,
            &account_text,
        ])
        .current_dir(root)
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn();
    let child = match child {
        Ok(child) => child,
        Err(error) => return fail("standin-start", format!("node not runnable: {error}")),
    };
    let _guard = ChildGuard(child);
    let mut listening = false;
    for _ in 0..100 {
        if std::net::TcpStream::connect_timeout(
            &std::net::SocketAddr::from(([127, 0, 0, 1], port)),
            std::time::Duration::from_millis(100),
        )
        .is_ok()
        {
            listening = true;
            break;
        }
        std::thread::sleep(std::time::Duration::from_millis(50));
    }
    if !listening {
        return fail("standin-start", format!("stand-in did not listen on 127.0.0.1:{port}"));
    }
    let url = format!("http://127.0.0.1:{port}/api/chat");
    let mut steps: Vec<String> = Vec::new();
    steps.push(format!("test account written to probes/T-BUFFY-0045/outbox/probe-route/account.json (throwaway key, not a real account)"));
    steps.push(format!("local stand-in listening on 127.0.0.1:{port}/api/chat only"));

    let accept_id = "r-probe-accept-0001";
    let accept_state = run_dir.join("state-accept.jsonl").to_string_lossy().to_string();
    let queued = enqueue(root, "Wick", "posted a probe row through the local signed stand-in", accept_id, &accept_state);
    if queued["held"].as_bool() != Some(true) {
        return fail("queue-accept", queued.to_string());
    }
    let flushed = flush_at(root, 5, &accept_state, &account_text, Some(&url), true, None);
    let received_rows = read_rows(&received_file).unwrap_or_default();
    let accepted = flushed["held"].as_bool() == Some(true)
        && flushed["sent"].as_u64() == Some(1)
        && received_rows.len() == 1
        && received_rows[0]["turn"].as_str() == Some(accept_id);
    steps.push(format!("row {accept_id} flushed once: sent={} waiting={}; stand-in received {} row(s) with turn={}", flushed["sent"], flushed["waiting"], received_rows.len(), received_rows.first().and_then(|row| row["turn"].as_str()).unwrap_or("")));

    let dup_state = run_dir.join("state-dup.jsonl").to_string_lossy().to_string();
    let dup_queued = enqueue(root, "Wick", "posted a probe row through the local signed stand-in", accept_id, &dup_state);
    let dup_flushed = if dup_queued["held"].as_bool() == Some(true) {
        flush_at(root, 5, &dup_state, &account_text, Some(&url), true, None)
    } else {
        dup_queued
    };
    let attempts_after_dup = read_rows(&attempts_file).unwrap_or_default();
    let last_after_dup = attempts_after_dup.last().cloned().unwrap_or(Value::Null);
    let received_after_dup = read_rows(&received_file).unwrap_or_default();
    let duplicate_dropped = dup_flushed["held"].as_bool() == Some(true)
        && dup_flushed["sent"].as_u64() == Some(1)
        && last_after_dup["outcome"].as_str() == Some("duplicate")
        && last_after_dup["duplicate"].as_bool() == Some(true)
        && received_after_dup.len() == 1;
    steps.push(format!("same row id {accept_id} sent again: stand-in outcome={} duplicate={}; received count stayed {}", last_after_dup["outcome"], last_after_dup["duplicate"], received_after_dup.len()));

    let bad_body = request_for("r-probe-bad-0001", "I am Wick. I did test a bad signature. Row r-probe-bad-0001 at 2026-12-28T00:00:00Z.");
    let bad = std::process::Command::new("node")
        .args(["probes/T-BUFFY-0045/outbox-bad-signature.mjs", &url, &account_text, &bad_body])
        .current_dir(root)
        .output();
    let (bad_status, bad_body_text) = match bad {
        Ok(done) if done.status.success() => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let parsed: Value = serde_json::from_str(stdout.trim()).unwrap_or(Value::Null);
            (parsed["status"].as_u64().unwrap_or(0), parsed["body"].as_str().unwrap_or("").to_string())
        }
        Ok(done) => return fail("bad-signature", String::from_utf8_lossy(&done.stderr).chars().take(300).collect()),
        Err(error) => return fail("bad-signature", format!("node not runnable: {error}")),
    };
    let attempts_final = read_rows(&attempts_file).unwrap_or_default();
    let last_attempt = attempts_final.last().cloned().unwrap_or(Value::Null);
    let bad_signature_refused = bad_status == 401
        && bad_body_text.contains("signature-invalid")
        && last_attempt["outcome"].as_str() == Some("refused")
        && last_attempt["code"].as_str() == Some("signature-invalid");
    steps.push(format!("tampered signature request: status={bad_status}; stand-in outcome={} code={}", last_attempt["outcome"], last_attempt["code"]));

    let stale_body = request_for("r-probe-stale-0001", "I am Wick. I did test a stale time. Row r-probe-stale-0001 at 2026-12-28T00:00:00Z.");
    let stale = std::process::Command::new("node")
        .args(["probes/T-BUFFY-0045/outbox-bad-signature.mjs", &url, &account_text, &stale_body, "stale-time"])
        .current_dir(root)
        .output();
    let (stale_status, stale_body_text) = match stale {
        Ok(done) if done.status.success() => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let parsed: Value = serde_json::from_str(stdout.trim()).unwrap_or(Value::Null);
            (parsed["status"].as_u64().unwrap_or(0), parsed["body"].as_str().unwrap_or("").to_string())
        }
        Ok(done) => return fail("stale-time", String::from_utf8_lossy(&done.stderr).chars().take(300).collect()),
        Err(error) => return fail("stale-time", format!("node not runnable: {error}")),
    };
    let attempts_after_stale = read_rows(&attempts_file).unwrap_or_default();
    let last_after_stale = attempts_after_stale.last().cloned().unwrap_or(Value::Null);
    let stale_time_refused = stale_status == 401
        && stale_body_text.contains("signature-stale")
        && last_after_stale["outcome"].as_str() == Some("refused")
        && last_after_stale["code"].as_str() == Some("signature-stale");
    steps.push(format!("request outside the 300-second window: status={stale_status}; stand-in outcome={} code={}", last_after_stale["outcome"], last_after_stale["code"]));

    let replay_body = request_for("r-probe-replay-0001", "I am Wick. I did test a repeated nonce. Row r-probe-replay-0001 at 2026-12-28T00:00:00Z.");
    let replay = std::process::Command::new("node")
        .args(["probes/T-BUFFY-0045/outbox-bad-signature.mjs", &url, &account_text, &replay_body, "replay"])
        .current_dir(root)
        .output();
    let (replay_status, replay_body_text, replay_first_status) = match replay {
        Ok(done) if done.status.success() => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let parsed: Value = serde_json::from_str(stdout.trim()).unwrap_or(Value::Null);
            (parsed["status"].as_u64().unwrap_or(0), parsed["body"].as_str().unwrap_or("").to_string(), parsed["first_status"].as_u64().unwrap_or(0))
        }
        Ok(done) => return fail("nonce-replay", String::from_utf8_lossy(&done.stderr).chars().take(300).collect()),
        Err(error) => return fail("nonce-replay", format!("node not runnable: {error}")),
    };
    let attempts_after_replay = read_rows(&attempts_file).unwrap_or_default();
    let last_after_replay = attempts_after_replay.last().cloned().unwrap_or(Value::Null);
    let nonce_replay_refused = replay_first_status == 200
        && replay_status == 401
        && replay_body_text.contains("signature-replay")
        && last_after_replay["outcome"].as_str() == Some("refused")
        && last_after_replay["code"].as_str() == Some("signature-replay");
    steps.push(format!("same nonce sent twice: first status={replay_first_status}; second status={replay_status}; stand-in outcome={} code={}", last_after_replay["outcome"], last_after_replay["code"]));

    let held = accepted && duplicate_dropped && bad_signature_refused && stale_time_refused && nonce_replay_refused;
    let received_final = read_rows(&received_file).unwrap_or_default();
    let evidence_file = root.join("probes/T-BUFFY-0045/evidence/outbox-probe-route.json");
    let evidence = json!({
        "held": held,
        "route": "outbox-probe",
        "local_standin": true,
        "notice": notice,
        "ticket": ticket,
        "at": crate::utc_now_iso(),
        "port": port,
        "url": url,
        "steps": steps,
        "checks": {
            "queued_row_accepted": accepted,
            "repeated_row_id_dropped": duplicate_dropped,
            "bad_signature_refused": bad_signature_refused,
            "stale_time_refused": stale_time_refused,
            "nonce_replay_refused": nonce_replay_refused,
        },
        "received": received_final.len(),
        "received_after_duplicate": received_after_dup.len(),
        "attempts": attempts_after_replay,
        "refusal": if held { Value::Null } else { json!("outbox-probe-failed") },
        "evidence_file": evidence_file.display().to_string(),
    });
    if let Some(parent) = evidence_file.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let _ = std::fs::write(&evidence_file, crate::answer_shape::pretty(&evidence));
    evidence
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_row_lands_once_and_moves_to_the_sent_file() {
        let dir = std::env::temp_dir().join(format!("outbox-test-{}", std::process::id()));
        let state = dir.join("outbox.jsonl");
        let root = PathBuf::from("");
        let override_path = state.to_string_lossy().to_string();
        let queued = enqueue(&root, "Wick", "check-in", "r-1", &override_path);
        assert_eq!(queued["held"], true);
        assert_eq!(queued["waiting"], 1);
        assert!(queued["row"]["text"].as_str().unwrap_or("").contains("I am Wick"));
        let again = enqueue(&root, "Wick", "check-in", "r-1", &override_path);
        assert_eq!(again["refusal"], "outbox-row-exists");
        let shown = status(&root, &override_path, "");
        assert_eq!(shown["waiting"], 1);
        let missing = flush(&root, 2, &override_path, "", false);
        assert_eq!(missing["refusal"], "outbox-address-absent");
        assert_eq!(missing["waiting"], 1);
        let _ = std::fs::remove_dir_all(dir);
    }

    #[test]
    fn a_notice_row_id_comes_from_key_and_time() {
        let id = notice_row_id("read", "alacripose/systems_orchestration_manager");
        assert!(id.starts_with("r-read-alacripose-systems-orche"));
        assert!((8..=64).contains(&id.len()));
        assert_eq!(turn_for(&id), id);
        let fetch = notice_row_id("fetch", "https://example.invalid/repo.git-main");
        assert!(fetch.starts_with("r-fetch-https-"));
        assert!((8..=64).contains(&fetch.len()));
        assert_eq!(turn_for("r-checkin-1"), "r-checkin-1");
        assert_eq!(turn_for("a.b"), turn_for("a.b"));
        assert!(turn_for("a.b").starts_with("r-"));
    }

    #[test]
    fn the_request_body_carries_the_row_id_as_turn() {
        let body = request_for("r-checkin-1", "I am Wick. I did test. Row r-checkin-1 at t.");
        let parsed: Value = serde_json::from_str(&body).expect("body is JSON");
        assert_eq!(parsed["turn"], "r-checkin-1");
        assert!(parsed["text"].as_str().unwrap_or("").starts_with("I am Wick"));
        let canonical = format!("POST\n/api/chat\n\n{body}");
        assert!(canonical.contains("\"turn\":\"r-checkin-1\""));
    }

    #[test]
    fn a_fake_pkcs8_key_gives_a_32_byte_seed() {
        const FAKE_TEST_SEED: [u8; 32] = [
            1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
            17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32,
        ];
        let mut der = vec![
            0x30, 0x2e, 0x02, 0x01, 0x00, 0x30, 0x05, 0x06, 0x03, 0x2b, 0x65, 0x70, 0x04, 0x22,
            0x04, 0x20,
        ];
        der.extend_from_slice(&FAKE_TEST_SEED);
        let body = base64_encode(&der);
        let seed = pkcs8_seed(&body).expect("seed");
        assert_eq!(seed, FAKE_TEST_SEED.to_vec());
    }
}
