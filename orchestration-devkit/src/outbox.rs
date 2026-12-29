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

fn parked_path(root: &Path, override_path: &str) -> PathBuf {
    let queue = state_path(root, override_path);
    let text = queue.to_string_lossy().to_string();
    let parked = if let Some(stem) = text.strip_suffix(".jsonl") {
        format!("{stem}.unattributed.jsonl")
    } else {
        format!("{text}.unattributed.jsonl")
    };
    PathBuf::from(parked)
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

const LOAD_GATE_IO_LIMIT: f64 = 40.0;
const LOAD_GATE_IO_GAP_SECS: u64 = 30;
const LOAD_GATE_HEALTH_LIMIT_SECS: f64 = 2.0;
const LOAD_GATE_FINISHED_WINDOW_MINUTES: i64 = 15;
const LOAD_GATE_FINISHED_SQL: &str = "select count(*) from turns where state in ('done','failed') and updated_at >= strftime('%Y-%m-%dT%H:%M:%SZ','now','-15 minutes');";

fn outbox_base_url(url: &str) -> String {
    let trimmed = url.trim().trim_end_matches('/');
    if let Some(base) = trimmed.strip_suffix("/api/chat") {
        base.to_string()
    } else {
        trimmed.to_string()
    }
}

fn outbox_is_loopback(url: &str) -> bool {
    let lower = url.trim().to_ascii_lowercase();
    ["http://127.0.0.1", "https://127.0.0.1", "http://localhost", "https://localhost"]
        .iter()
        .any(|prefix| lower.starts_with(prefix))
}

fn shell_quote(word: &str) -> String {
    let one = char::from(39u8);
    let back = char::from(92u8);
    let escaped = word.replace(one, &format!("{one}{back}{one}{one}"));
    format!("{one}{escaped}{one}")
}

fn debian_gate_output(program: &str, args: &[String]) -> Result<std::process::Output, String> {
    let host = std::fs::read_to_string(crate::debian::HOST_FILE)
        .map_err(|error| format!("{}: {error}", crate::debian::HOST_FILE))?
        .trim()
        .to_string();
    if host.is_empty() || !host.chars().all(|ch| ch.is_ascii_digit() || ch == '.') {
        return Err(format!("{} holds {host:?}", crate::debian::HOST_FILE));
    }
    let mut argv = vec![program.to_string()];
    argv.extend(args.iter().cloned());
    let remote = argv.iter().map(|word| shell_quote(word)).collect::<Vec<_>>().join(" ");
    std::process::Command::new("wsl.exe")
        .args(["-d", crate::debian::DISTRO, "-u", "root", "--", "/usr/bin/ssh",
            "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=10",
            "-i", crate::debian::KEY])
        .arg(format!("root@{host}"))
        .arg(remote)
        .output()
        .map_err(|error| format!("wsl.exe: {error}"))
}

fn debian_gate_text(program: &str, args: &[String]) -> Result<String, String> {
    let output = debian_gate_output(program, args)?;
    if !output.status.success() {
        let said = String::from_utf8_lossy(&output.stderr).trim().to_string();
        return Err(format!("exit {:?}: {said}", output.status.code()));
    }
    Ok(String::from_utf8_lossy(&output.stdout).to_string())
}

fn local_curl_text(url: &str) -> Result<String, String> {
    let output = std::process::Command::new("curl")
        .args(["-sSk", "--max-time", "3", url])
        .output()
        .map_err(|error| format!("curl: {error}"))?;
    if !output.status.success() {
        let said = String::from_utf8_lossy(&output.stderr).trim().to_string();
        return Err(format!("curl exit {:?}: {said}", output.status.code()));
    }
    Ok(String::from_utf8_lossy(&output.stdout).to_string())
}

fn parse_io_some_avg10(text: &str) -> Result<f64, String> {
    for line in text.lines() {
        let trimmed = line.trim();
        if let Some(rest) = trimmed.strip_prefix("some ") {
            for part in rest.split_whitespace() {
                if let Some(value) = part.strip_prefix("avg10=") {
                    return value.parse::<f64>().map_err(|error| format!("io avg10 parse: {error}"));
                }
            }
        }
    }
    Err("io some avg10 absent".to_string())
}

fn io_reading(base: &str, loopback: bool) -> Result<f64, String> {
    let text = if loopback {
        local_curl_text(&format!("{base}/gate/io"))?
    } else {
        debian_gate_text("/bin/cat", &["/proc/pressure/io".to_string()])?
    };
    parse_io_some_avg10(&text)
}

struct HealthRead {
    code: String,
    seconds: Option<f64>,
    ok: bool,
    error: Option<String>,
}

fn health_from_output(result: Result<std::process::Output, String>) -> HealthRead {
    let output = match result {
        Ok(output) => output,
        Err(error) => return HealthRead { code: "000".to_string(), seconds: None, ok: false, error: Some(error) },
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
    let line = stdout.lines().map(str::trim).filter(|line| !line.is_empty()).last().unwrap_or("");
    let parts: Vec<&str> = line.split_whitespace().collect();
    let code = parts.first().copied().unwrap_or("000").to_string();
    let seconds = parts.get(1).and_then(|value| value.parse::<f64>().ok());
    let ok = output.status.success()
        && code == "200"
        && seconds.map(|value| value < LOAD_GATE_HEALTH_LIMIT_SECS).unwrap_or(false);
    let error = if ok {
        None
    } else if !stderr.is_empty() {
        Some(stderr)
    } else {
        Some(format!("curl exit {:?}", output.status.code()))
    };
    HealthRead { code, seconds, ok, error }
}

fn health_reading(base: &str, loopback: bool) -> HealthRead {
    if loopback {
        let result = std::process::Command::new("curl")
            .args(["-sSk", "--connect-timeout", "2", "--max-time", "3", "-o", "NUL", "-w", "%{http_code} %{time_total}", &format!("{base}/health")])
            .output()
            .map_err(|error| format!("curl: {error}"));
        health_from_output(result)
    } else {
        let args = vec![
            "-sSk".to_string(), "--max-time".to_string(), "3".to_string(),
            "-o".to_string(), "/dev/null".to_string(),
            "-w".to_string(), "%{http_code} %{time_total}".to_string(),
            "https://127.0.0.1:8443/health".to_string(),
        ];
        health_from_output(debian_gate_output("/usr/bin/curl", &args))
    }
}

fn finished_turns_last_15m(base: &str, loopback: bool) -> Result<i64, String> {
    if loopback {
        let text = local_curl_text(&format!("{base}/gate/finished15"))?;
        return text.trim().parse::<i64>().map_err(|error| format!("finished count parse: {error}"));
    }
    let args = vec![
        "-readonly".to_string(), "-cmd".to_string(), ".timeout 15000".to_string(),
        "/srv/basement-chat/data/chat.db".to_string(), LOAD_GATE_FINISHED_SQL.to_string(),
    ];
    let text = debian_gate_text("/usr/bin/sqlite3", &args)?;
    text.lines()
        .map(str::trim)
        .filter(|line| !line.is_empty())
        .last()
        .and_then(|line| line.parse::<i64>().ok())
        .ok_or_else(|| format!("finished count unreadable: {}", text.trim()))
}

/// The three-part load gate for a batch: IO pressure on two readings 30 seconds apart, `/health`
/// 200 under 2 seconds, and at least one finished turn in the last 15 minutes. Live readings use the
/// Debian box; a loopback target is the stand-in and serves gate fixtures over HTTP.
fn run_load_gate(url: &str) -> Value {
    let loopback = outbox_is_loopback(url);
    let base = outbox_base_url(url);
    let io1 = io_reading(&base, loopback);
    std::thread::sleep(std::time::Duration::from_secs(LOAD_GATE_IO_GAP_SECS));
    let io2 = io_reading(&base, loopback);
    let health = health_reading(&base, loopback);
    let finished = finished_turns_last_15m(&base, loopback);
    let io_ok = matches!((&io1, &io2), (Ok(one), Ok(two)) if *one <= LOAD_GATE_IO_LIMIT && *two <= LOAD_GATE_IO_LIMIT);
    let health_ok = health.ok;
    let finished_ok = matches!(finished, Ok(count) if count >= 1);
    let passed = io_ok && health_ok && finished_ok;
    let io_text = |reading: &Result<f64, String>| match reading {
        Ok(value) => format!("{value:.2}"),
        Err(error) => format!("unavailable ({error})"),
    };
    let health_seconds_text = health.seconds.map(|value| format!("{value:.6}s")).unwrap_or_else(|| "unavailable".to_string());
    let finished_text = match &finished {
        Ok(count) => count.to_string(),
        Err(error) => format!("unavailable ({error})"),
    };
    let detail = format!(
        "load gate {}: io some avg10 reading 1 {} and reading 2 {} (limit 40 on two readings 30 seconds apart); /health {} in {} (need 200 under 2 seconds); finished turns last 15m {} (need at least 1)",
        if passed { "passed" } else { "refused" }, io_text(&io1), io_text(&io2), health.code, health_seconds_text, finished_text
    );
    let mut failed_checks: Vec<&str> = Vec::new();
    if !io_ok { failed_checks.push("io_some_avg10"); }
    if !health_ok { failed_checks.push("health"); }
    if !finished_ok { failed_checks.push("finished_turns_15m"); }
    json!({
        "skipped": false,
        "passed": passed,
        "detail": detail,
        "readings": {
            "io_some_avg10_reading_1": match &io1 { Ok(value) => json!(value), Err(_) => Value::Null },
            "io_some_avg10_reading_2": match &io2 { Ok(value) => json!(value), Err(_) => Value::Null },
            "io_reading_1_error": match &io1 { Ok(_) => Value::Null, Err(error) => json!(error) },
            "io_reading_2_error": match &io2 { Ok(_) => Value::Null, Err(error) => json!(error) },
            "io_limit": LOAD_GATE_IO_LIMIT,
            "io_gap_seconds": LOAD_GATE_IO_GAP_SECS,
            "health_http_code": health.code,
            "health_seconds": health.seconds,
            "health_limit_seconds": LOAD_GATE_HEALTH_LIMIT_SECS,
            "health_error": health.error,
            "finished_turns_last_15m": match &finished { Ok(count) => json!(count), Err(_) => Value::Null },
            "finished_error": match &finished { Ok(_) => Value::Null, Err(error) => json!(error) },
            "finished_window_minutes": LOAD_GATE_FINISHED_WINDOW_MINUTES,
            "finished_minimum": 1,
        },
        "checks": { "io": io_ok, "health": health_ok, "finished": finished_ok },
        "failed_checks": failed_checks,
    })
}

/// Try to send each pending row once. A row that lands moves from the queue to the sent file and is
/// never sent again by this outbox. The row id travels in the request, so the receiver can also drop
/// a repeat after a crash between the answer and the move. The load gate runs once before the first
/// row of the batch; `skip_load_gate` bypasses it only when the caller asks by name.
pub fn flush(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, one: bool, skip_load_gate: bool) -> Value {
    flush_at(root, timeout_from_flag, state_override, account_override, None, one, None, skip_load_gate, None, false)
}

/// Flush one queued row by id and leave every other pending row untouched. The gate always runs.
pub fn flush_row(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, row_id: &str) -> Value {
    flush_at(root, timeout_from_flag, state_override, account_override, None, false, Some(row_id), false, None, false)
}

fn flush_at(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, address_override: Option<&str>, one: bool, only_row: Option<&str>, skip_load_gate: bool, batch_limit: Option<usize>, atomic_batch: bool) -> Value {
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
    let waiting_before_batch = waiting;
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
    let load_gate = if skip_load_gate {
        json!({ "skipped": true, "passed": Value::Null, "detail": "load gate skipped by --skip-load-gate" })
    } else {
        let gate = run_load_gate(&url);
        if gate["passed"].as_bool() != Some(true) {
            let detail = gate["detail"].as_str().unwrap_or("load gate refused").to_string();
            return json!({ "held": false, "route": "outbox", "action": "flush", "sent": 0, "waiting": waiting,
                "summary": format!("{waiting} row(s) waiting; load gate refused"),
                "refusal": "outbox-load-gate-refused", "detail": detail, "load_gate": gate,
                "url": url, "state": path.display().to_string(), "sent_file": sent_file.display().to_string() });
        }
        gate
    };
    let mut sent_now = 0u64;
    let mut sent_row_ids: Vec<String> = Vec::new();
    let mut processed_pending = 0usize;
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
        if batch_limit.is_some() && is_drain_notice(&row) {
            keep.push(row);
            continue;
        }
        if let Some(only) = only_row {
            if row_id != only {
                keep.push(row);
                continue;
            }
        }
        if let Some(limit) = batch_limit {
            if processed_pending >= limit {
                keep.push(row);
                continue;
            }
        }
        processed_pending += 1;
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
                sent_row_ids.push(row_id.clone());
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
    if atomic_batch && failures > 0 {
        let refusal = json!(if last_refusal_code.is_empty() { "outbox-send-failed".to_string() } else { last_refusal_code });
        return json!({ "held": false, "route": "outbox", "action": "flush", "sent": sent_now, "failed": failures,
            "sent_row_ids": sent_row_ids, "waiting": waiting_before_batch,
            "summary": format!("{waiting_before_batch} row(s) waiting; batch refused; queue unchanged"),
            "queue_unchanged": true, "refusal": refusal, "load_gate": load_gate, "url": url,
            "state": path.display().to_string(), "sent_file": sent_file.display().to_string() });
    }
    if let Err(detail) = write_rows(&path, &keep) {
        return json!({ "held": false, "route": "outbox", "action": "flush", "refusal": "outbox-state-unwritable",
            "detail": detail, "state": path.display().to_string() });
    }
    let waiting_now = keep.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let refusal = if failures == 0 { Value::Null } else { json!(if last_refusal_code.is_empty() { "outbox-send-failed".to_string() } else { last_refusal_code }) };
    json!({ "held": failures == 0, "route": "outbox", "action": "flush", "sent": sent_now, "failed": failures,
        "sent_row_ids": sent_row_ids, "waiting": waiting_now, "summary": format!("{waiting_now} row(s) waiting"),
        "refusal": refusal, "load_gate": load_gate, "url": url, "state": path.display().to_string(),
        "sent_file": sent_file.display().to_string() })
}

const DRAIN_BATCH_LIMIT: usize = 20;
const DRAIN_MAX_BATCHES: u64 = 3;
const DRAIN_MIN_BATCHES: u64 = 1;
const DRAIN_DEFAULT_DEADLINE_SECS: u64 = 90 * 60;
const DRAIN_DEFAULT_WAIT_SECS: u64 = 30;
const DRAIN_QUIET_SECS: u64 = 6 * 60 * 60;
const DRAIN_NOTICE_PREFIX: &str = "outbox drain-when-quiet ";

fn drain_env_secs(name: &str, default: u64) -> u64 {
    std::env::var(name)
        .ok()
        .and_then(|value| value.trim().parse::<u64>().ok())
        .filter(|value| *value > 0)
        .unwrap_or(default)
}

fn is_drain_notice(row: &Value) -> bool {
    row.get("act")
        .and_then(Value::as_str)
        .map(|act| act.starts_with(DRAIN_NOTICE_PREFIX))
        .unwrap_or(false)
}

fn drain_quiet_path(root: &Path, state_override: &str) -> PathBuf {
    let queue = state_path(root, state_override);
    let text = queue.to_string_lossy().to_string();
    let quiet = if let Some(stem) = text.strip_suffix(".jsonl") {
        format!("{stem}.drain-quiet.json")
    } else {
        format!("{text}.drain-quiet.json")
    };
    PathBuf::from(quiet)
}

fn read_quiet_last(path: &Path) -> Option<i64> {
    let text = std::fs::read_to_string(path).ok()?;
    let value: Value = serde_json::from_str(&text).ok()?;
    parse_iso_seconds(value.get("last_notice_at").and_then(Value::as_str)?)
}

fn write_quiet_state(path: &Path, row_id: &str, when: &str, reason: &str) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    }
    let value = json!({
        "schema": "outbox.drain-quiet/1",
        "last_notice_at": when,
        "last_notice_row_id": if row_id.is_empty() { Value::Null } else { json!(row_id) },
        "last_notice_reason": reason,
    });
    std::fs::write(path, serde_json::to_string_pretty(&value).map_err(|error| error.to_string())? + "\n")
        .map_err(|error| error.to_string())
}

fn pending_counts(root: &Path, state_override: &str) -> Result<(usize, usize), String> {
    let rows = read_rows(&state_path(root, state_override))?;
    let pending: Vec<&Value> = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).collect();
    let work = pending.iter().filter(|row| !is_drain_notice(row)).count();
    Ok((work, pending.len()))
}

/// Check the normal load gate, flush at most 20 rows, wait, and check again. A refused gate is not
/// a stop: the drain waits and checks again until the gate passes. Stop after the batch cap (default
/// 3, at most 3), after 90 minutes, or on the first non-gate refusal. Never skips the gate. Each
/// batch is one atomic flush: waiting rows change only after every row in the batch lands, and the
/// sent receipt is appended only after the door confirms the row. One commons row under the actor
/// names batches, row ids and the stop reason.
pub fn drain_when_quiet(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str, ticket: &str, actor: &str, skip_load_gate: bool, one: bool, max_batches: u64) -> Value {
    if skip_load_gate {
        return json!({ "held": false, "route": "outbox", "action": "drain-when-quiet",
            "refusal": "outbox-drain-skip-refused",
            "detail": "--skip-load-gate is not allowed with --drain-when-quiet; every batch uses the load gate" });
    }
    if one {
        return json!({ "held": false, "route": "outbox", "action": "drain-when-quiet",
            "refusal": "outbox-drain-one-refused",
            "detail": "--one is not allowed with --drain-when-quiet; each batch flushes at most 20 rows" });
    }
    if max_batches < DRAIN_MIN_BATCHES || max_batches > DRAIN_MAX_BATCHES {
        return json!({ "held": false, "route": "outbox", "action": "drain-when-quiet",
            "refusal": "outbox-drain-batches-invalid",
            "detail": format!("--max-batches must be between {DRAIN_MIN_BATCHES} and {DRAIN_MAX_BATCHES}") });
    }
    let deadline_secs = drain_env_secs("DEVKIT_OUTBOX_DRAIN_DEADLINE_SECS", DRAIN_DEFAULT_DEADLINE_SECS);
    let wait_secs = drain_env_secs("DEVKIT_OUTBOX_DRAIN_WAIT_SECS", DRAIN_DEFAULT_WAIT_SECS);
    let started = std::time::Instant::now();
    let mut batches = 0u64;
    let mut sent_total = 0u64;
    let mut sent_ids: Vec<String> = Vec::new();
    let mut gate_checks = 0u64;
    let mut gate_refusals = 0u64;
    let mut last_gate_detail = String::new();
    let mut stop_reason = "outbox-drain-empty";
    let mut stop_refusal = Value::Null;
    let mut stop_detail = String::new();
    let mut last_load_gate = Value::Null;
    loop {
        if started.elapsed().as_secs() >= deadline_secs {
            stop_reason = "outbox-drain-time-limit";
            stop_detail = format!("stopped after {} second(s) of the {} second budget", started.elapsed().as_secs(), deadline_secs);
            if gate_refusals > 0 {
                stop_detail.push_str(&format!("; {gate_refusals} gate refusal(s); last gate: {last_gate_detail}"));
            }
            break;
        }
        let (work_pending, all_pending) = match pending_counts(root, state_override) {
            Ok(counts) => counts,
            Err(detail) => {
                stop_reason = "outbox-drain-state-unreadable";
                stop_refusal = json!("outbox-state-unreadable");
                stop_detail = detail;
                break;
            }
        };
        if work_pending == 0 {
            stop_reason = "outbox-drain-empty";
            stop_detail = if all_pending > 0 {
                "no pending work rows remain; drain notices stay queued".to_string()
            } else {
                "no pending rows remain".to_string()
            };
            break;
        }
        let result = flush_at(root, timeout_from_flag, state_override, account_override, None, false, None, false, Some(DRAIN_BATCH_LIMIT), true);
        gate_checks += 1;
        last_load_gate = result.get("load_gate").cloned().unwrap_or(Value::Null);
        if result["held"].as_bool() != Some(true) {
            let code = result["refusal"].as_str().unwrap_or("outbox-send-failed").to_string();
            let detail = result["detail"].as_str().unwrap_or("batch refused").to_string();
            if code == "outbox-load-gate-refused" {
                gate_refusals += 1;
                last_gate_detail = detail;
                let elapsed = started.elapsed().as_secs();
                if elapsed >= deadline_secs {
                    stop_reason = "outbox-drain-time-limit";
                    stop_detail = format!("stopped after {} second(s) of the {} second budget; {gate_refusals} gate refusal(s); last gate: {last_gate_detail}", elapsed, deadline_secs);
                    break;
                }
                let pause = wait_secs.min(deadline_secs - elapsed);
                std::thread::sleep(std::time::Duration::from_secs(pause));
                continue;
            }
            stop_reason = if code == "outbox-state-unreadable" { "outbox-drain-state-unreadable" } else { "outbox-drain-batch-refused" };
            stop_detail = detail;
            stop_refusal = json!(code);
            break;
        }
        batches += 1;
        sent_total += result["sent"].as_u64().unwrap_or(0);
        if let Some(ids) = result["sent_row_ids"].as_array() {
            for id in ids {
                if let Some(text) = id.as_str() {
                    sent_ids.push(text.to_string());
                }
            }
        }
        if batches >= max_batches {
            stop_reason = "outbox-drain-batch-limit";
            stop_detail = format!("stopped after {} batches of at most {} rows (batch cap {})", batches, DRAIN_BATCH_LIMIT, max_batches);
            break;
        }
        let elapsed = started.elapsed().as_secs();
        if elapsed >= deadline_secs {
            stop_reason = "outbox-drain-time-limit";
            stop_detail = format!("stopped after {} second(s) of the {} second budget", elapsed, deadline_secs);
            break;
        }
        let remaining = deadline_secs - elapsed;
        let pause = wait_secs.min(remaining);
        std::thread::sleep(std::time::Duration::from_secs(pause));
    }
    let path = state_path(root, state_override);
    let quiet_path = drain_quiet_path(root, state_override);
    let ids_text = if sent_ids.is_empty() { "none".to_string() } else { sent_ids.join(",") };
    let notice_time = crate::utc_now_iso();
    let now_secs = parse_iso_seconds(&notice_time).unwrap_or(0);
    let rows_before_notice = read_rows(&path).unwrap_or_default();
    let pending_before_notice = rows_before_notice.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let mut quiet_last = read_quiet_last(&quiet_path);
    let mut notice_row = Value::Null;
    let mut notice_written = false;
    let mut notice_kind = "none";
    let mut quiet_write: Option<(String, String)> = None;
    if sent_total > 0 {
        let notice_id = new_row_id("outboxdrain");
        let notice_act = format!(
            "outbox drain-when-quiet stopped: {} batch(es), {} row(s) sent, row ids {}, reason {} ({}); ticket {}",
            batches, sent_total, ids_text, stop_reason, stop_detail, ticket
        );
        let notice_body = row_body(actor, &notice_act, &notice_id, &notice_time);
        notice_row = json!({
            "row_id": notice_id,
            "actor": actor,
            "act": notice_act,
            "time": notice_time,
            "text": notice_body,
            "state": "pending",
            "attempts": 0,
            "last_refusal": Value::Null,
        });
        if let Err(detail) = append_row(&path, &notice_row) {
            return json!({ "held": false, "route": "outbox", "action": "drain-when-quiet", "batches": batches,
                "sent": sent_total, "row_ids": sent_ids, "stop_reason": stop_reason, "stop_refusal": stop_refusal,
                "refusal": "outbox-drain-notice-refused", "detail": detail,
                "state": path.display().to_string() });
        }
        notice_written = true;
        notice_kind = "sent";
        quiet_last = Some(now_secs);
        quiet_write = Some((notice_row.get("row_id").and_then(Value::as_str).unwrap_or("").to_string(), "sent".to_string()));
    } else if quiet_last.is_none() {
        // First quiet run: start the six-hour clock without writing a row.
        quiet_last = Some(now_secs);
        quiet_write = Some((String::new(), "baseline".to_string()));
    } else if pending_before_notice > 20
        && now_secs.saturating_sub(quiet_last.unwrap_or(now_secs)) as u64 >= DRAIN_QUIET_SECS
    {
        let notice_id = new_row_id("outboxdrain");
        let notice_act = format!(
            "outbox drain-when-quiet quiet: {} batch(es), {} row(s) sent, row ids none, waiting {}, reason {} ({}); ticket {}",
            batches, sent_total, pending_before_notice, stop_reason, stop_detail, ticket
        );
        let notice_body = row_body(actor, &notice_act, &notice_id, &notice_time);
        notice_row = json!({
            "row_id": notice_id,
            "actor": actor,
            "act": notice_act,
            "time": notice_time,
            "text": notice_body,
            "state": "pending",
            "attempts": 0,
            "last_refusal": Value::Null,
        });
        if let Err(detail) = append_row(&path, &notice_row) {
            return json!({ "held": false, "route": "outbox", "action": "drain-when-quiet", "batches": batches,
                "sent": sent_total, "row_ids": sent_ids, "stop_reason": stop_reason, "stop_refusal": stop_refusal,
                "refusal": "outbox-drain-notice-refused", "detail": detail,
                "state": path.display().to_string() });
        }
        notice_written = true;
        notice_kind = "quiet";
        quiet_last = Some(now_secs);
        quiet_write = Some((notice_row.get("row_id").and_then(Value::as_str).unwrap_or("").to_string(), "quiet".to_string()));
    }
    if let Some((row_id, reason)) = quiet_write {
        if let Err(detail) = write_quiet_state(&quiet_path, &row_id, &notice_time, &reason) {
            return json!({ "held": false, "route": "outbox", "action": "drain-when-quiet", "batches": batches,
                "sent": sent_total, "row_ids": sent_ids, "stop_reason": stop_reason, "stop_refusal": stop_refusal,
                "refusal": "outbox-drain-quiet-state-refused", "detail": detail,
                "quiet_state": quiet_path.display().to_string(), "state": path.display().to_string() });
        }
    }
    let rows_after = read_rows(&path).unwrap_or_default();
    let waiting = rows_after.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let quiet_seconds_remaining = quiet_last.map(|last| {
        let due = last.saturating_add(DRAIN_QUIET_SECS as i64);
        due.saturating_sub(now_secs).max(0) as u64
    });
    json!({ "held": true, "route": "outbox", "action": "drain-when-quiet", "batches": batches,
        "max_batches": max_batches, "sent": sent_total, "row_ids": sent_ids, "waiting": waiting,
        "waiting_before_notice": pending_before_notice, "stop_reason": stop_reason,
        "stop_refusal": stop_refusal, "detail": stop_detail, "gate_checks": gate_checks,
        "gate_refusals": gate_refusals, "last_gate_detail": last_gate_detail, "load_gate": last_load_gate,
        "notice": notice_row, "notice_written": notice_written, "notice_kind": notice_kind,
        "quiet_state": quiet_path.display().to_string(), "quiet_seconds_remaining": quiet_seconds_remaining,
        "state": path.display().to_string(),
        "sent_file": sent_path(root, state_override).display().to_string(), "refusal": Value::Null })
}

fn days_from_civil(year: i64, month: i64, day: i64) -> i64 {
    let year = if month <= 2 { year - 1 } else { year };
    let era = if year >= 0 { year } else { year - 399 } / 400;
    let yoe = year - era * 400;
    let mp = month + if month > 2 { -3 } else { 9 };
    let doy = (153 * mp + 2) / 5 + day - 1;
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    era * 146097 + doe - 719468
}

fn parse_iso_seconds(text: &str) -> Option<i64> {
    let t = text.trim();
    if t.len() < 19 {
        return None;
    }
    let year: i64 = t.get(0..4)?.parse().ok()?;
    let month: i64 = t.get(5..7)?.parse().ok()?;
    let day: i64 = t.get(8..10)?.parse().ok()?;
    let hour: i64 = t.get(11..13)?.parse().ok()?;
    let minute: i64 = t.get(14..16)?.parse().ok()?;
    let second: i64 = t.get(17..19)?.parse().ok()?;
    Some(days_from_civil(year, month, day) * 86400 + hour * 3600 + minute * 60 + second)
}

fn row_actor(row: &Value) -> &str {
    row.get("actor").and_then(Value::as_str).unwrap_or("")
}

fn park_attribution(rows: &[Value], row: &Value) -> (String, String) {
    let act = row.get("act").and_then(Value::as_str).unwrap_or("");
    let row_id = row.get("row_id").and_then(Value::as_str).unwrap_or("");
    let row_time = row.get("time").and_then(Value::as_str).unwrap_or("");
    let row_secs = parse_iso_seconds(row_time);
    let latest_commit = |matching: &dyn Fn(&Value) -> bool| -> Option<Value> {
        rows.iter()
            .filter(|other| {
                let other_id = other.get("row_id").and_then(Value::as_str).unwrap_or("");
                if other_id == row_id {
                    return false;
                }
                let other_state = other.get("state").and_then(Value::as_str).unwrap_or("");
                if !other_state.is_empty() && other_state != "pending" {
                    return false;
                }
                let other_act = other.get("act").and_then(Value::as_str).unwrap_or("");
                if !other_act.starts_with("commit ") {
                    return false;
                }
                let other_secs = parse_iso_seconds(other.get("time").and_then(Value::as_str).unwrap_or(""));
                match (row_secs, other_secs) {
                    (Some(now), Some(then)) if then < now => matching(other),
                    _ => false,
                }
            })
            .max_by_key(|other| parse_iso_seconds(other.get("time").and_then(Value::as_str).unwrap_or("")).unwrap_or(0))
            .cloned()
    };
    if let Some(rest) = act.strip_prefix("push branch ") {
        let branch = rest.split_whitespace().next().unwrap_or("");
        if branch.starts_with("sable/") {
            if let Some(commit) = latest_commit(&|other| {
                other.get("act").and_then(Value::as_str).unwrap_or("").contains(branch)
            }) {
                let cid = commit.get("row_id").and_then(Value::as_str).unwrap_or("");
                let ctime = commit.get("time").and_then(Value::as_str).unwrap_or("");
                let cactor = row_actor(&commit);
                let evidence = if cactor.eq_ignore_ascii_case("Sable") {
                    format!("branch {branch}; follows Sable commit row {cid} at {ctime}")
                } else {
                    format!("branch {branch}; follows commit row {cid} actor {cactor} at {ctime}; actor open between Sable and Lives")
                };
                return ("sable".to_string(), evidence);
            }
            return ("sable".to_string(), format!("branch {branch}; no matching commit row"));
        }
    }
    if let Some(commit) = latest_commit(&|_| true) {
        let cid = commit.get("row_id").and_then(Value::as_str).unwrap_or("");
        let ctime = commit.get("time").and_then(Value::as_str).unwrap_or("");
        let cactor = row_actor(&commit);
        let close = match (row_secs, parse_iso_seconds(ctime)) {
            (Some(now), Some(then)) => now - then <= 60,
            _ => false,
        };
        if close && !cactor.eq_ignore_ascii_case("unknown") {
            let attribution = if cactor.eq_ignore_ascii_case("wick") {
                "wick"
            } else if cactor.eq_ignore_ascii_case("sable") {
                "sable"
            } else {
                "none"
            };
            return (attribution.to_string(), format!("follows {cactor} commit row {cid} at {ctime}"));
        }
    }
    if act.starts_with("history-rewrite ") {
        return ("none".to_string(), format!("{act}; no actor named; no adjacent commit row"));
    }
    ("none".to_string(), "no actor named; no adjacent commit row".to_string())
}

fn park_refusal(code: &str, detail: impl Into<String>, waiting: usize, state: &Path) -> Value {
    json!({ "held": false, "route": "outbox", "action": "park", "moved": 0, "waiting": waiting,
        "refusal": code, "detail": detail.into(), "state": state.display().to_string() })
}

/// Move pending `unknown` rows out of the waiting file into the parked file beside it. Only actor
/// `unknown` rows without an account file can move. The sent file is never read or written. One
/// commons row under the actor who ran the park is queued in the waiting file and names the count.
pub fn park(root: &Path, state_override: &str, account_override: &str, ticket: &str, actor: &str, row_id_filter: &str) -> Value {
    let path = state_path(root, state_override);
    let parked_file = parked_path(root, state_override);
    let lock = lock_path(root, state_override);
    if let Some(parent) = lock.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let lock_file = match std::fs::OpenOptions::new().write(true).create_new(true).open(&lock) {
        Ok(file) => file,
        Err(_) => return json!({ "held": false, "route": "outbox", "action": "park", "moved": 0,
            "refusal": "outbox-busy", "detail": "another outbox write holds the lock", "lock": lock.display().to_string() }),
    };
    drop(lock_file);
    let _guard = Lock(lock);
    let rows = match read_rows(&path) {
        Ok(rows) => rows,
        Err(detail) => return park_refusal("outbox-state-unreadable", detail, 0, &path),
    };
    let waiting_before = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let filter = row_id_filter.trim();
    if !filter.is_empty() && !valid_row_id(filter) {
        return park_refusal("outbox-park-row-id-invalid", "a row id holds letters, digits, '-', '_', '.' or ':' only", waiting_before, &path);
    }
    let mut selected: Vec<usize> = Vec::new();
    if filter.is_empty() {
        for (index, row) in rows.iter().enumerate() {
            if row.get("state").and_then(Value::as_str) == Some("pending") && row_actor(row) == "unknown" {
                selected.push(index);
            }
        }
    } else {
        match rows.iter().position(|row| row.get("row_id").and_then(Value::as_str) == Some(filter)) {
            Some(index) => selected.push(index),
            None => return park_refusal("outbox-park-row-not-found", format!("no waiting row has id {filter}"), waiting_before, &path),
        }
    }
    if selected.is_empty() {
        return json!({ "held": false, "route": "outbox", "action": "park", "moved": 0, "waiting": waiting_before,
            "refusal": "outbox-park-nothing", "detail": "no pending rows under actor unknown; nothing moved",
            "state": path.display().to_string(), "parked_file": parked_file.display().to_string() });
    }
    for &index in &selected {
        let row = &rows[index];
        let row_id = row.get("row_id").and_then(Value::as_str).unwrap_or("");
        let actor_name = row_actor(row);
        if actor_name != "unknown" {
            return park_refusal("outbox-park-actor-refused", format!("row {row_id} has actor {actor_name}; only unknown rows can be parked"), waiting_before, &path);
        }
        let account = account_path(root, actor_name, account_override);
        if account.exists() {
            return park_refusal("outbox-park-account-present", format!("row {row_id} has an account file at {}", account.display()), waiting_before, &path);
        }
    }
    let now = crate::utc_now_iso();
    let mut parked_rows = match read_rows(&parked_file) {
        Ok(rows) => rows,
        Err(detail) => return park_refusal("outbox-park-state-unreadable", detail, waiting_before, &path),
    };
    let mut moved_ids: Vec<String> = Vec::new();
    for &index in &selected {
        let mut row = rows[index].clone();
        let (attribution, evidence) = park_attribution(&rows, &row);
        row["parked_at"] = json!(now);
        row["parked_by"] = json!("Buffy");
        row["attribution"] = json!(attribution);
        row["evidence"] = json!(evidence);
        moved_ids.push(row.get("row_id").and_then(Value::as_str).unwrap_or("").to_string());
        parked_rows.push(row);
    }
    let mut keep: Vec<Value> = rows.iter().enumerate()
        .filter(|(index, _)| !selected.contains(index))
        .map(|(_, row)| row.clone())
        .collect();
    let notice_id = new_row_id("outboxpark");
    let notice_time = crate::utc_now_iso();
    let notice_act = format!("outbox park moved {} unattributed rows to {} ticket {}", selected.len(), parked_file.display(), ticket);
    let notice = json!({
        "row_id": notice_id,
        "actor": actor,
        "act": notice_act,
        "time": notice_time,
        "text": row_body(actor, &notice_act, &notice_id, &notice_time),
        "state": "pending",
        "attempts": 0,
        "last_refusal": Value::Null,
    });
    keep.push(notice.clone());
    if let Err(detail) = write_rows(&parked_file, &parked_rows) {
        return park_refusal("outbox-park-state-unwritable", detail, waiting_before, &path);
    }
    if let Err(detail) = write_rows(&path, &keep) {
        return park_refusal("outbox-park-state-unwritable", detail, waiting_before, &path);
    }
    let waiting = keep.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    json!({ "held": true, "route": "outbox", "action": "park", "moved": moved_ids.len(),
        "moved_row_ids": moved_ids, "parked_file": parked_file.display().to_string(),
        "commons": notice, "waiting": waiting, "state": path.display().to_string(), "refusal": Value::Null })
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
    let flushed = flush_at(root, 5, &accept_state, &account_text, Some(&url), true, None, true, None, false);
    let received_rows = read_rows(&received_file).unwrap_or_default();
    let accepted = flushed["held"].as_bool() == Some(true)
        && flushed["sent"].as_u64() == Some(1)
        && received_rows.len() == 1
        && received_rows[0]["turn"].as_str() == Some(accept_id);
    steps.push(format!("row {accept_id} flushed once: sent={} waiting={}; stand-in received {} row(s) with turn={}", flushed["sent"], flushed["waiting"], received_rows.len(), received_rows.first().and_then(|row| row["turn"].as_str()).unwrap_or("")));

    let dup_state = run_dir.join("state-dup.jsonl").to_string_lossy().to_string();
    let dup_queued = enqueue(root, "Wick", "posted a probe row through the local signed stand-in", accept_id, &dup_state);
    let dup_flushed = if dup_queued["held"].as_bool() == Some(true) {
        flush_at(root, 5, &dup_state, &account_text, Some(&url), true, None, true, None, false)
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
        let missing = flush(&root, 2, &override_path, "", false, false);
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
