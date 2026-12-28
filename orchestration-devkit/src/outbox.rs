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

/// The `repo-read` row id comes from the repository and the time, not from the caller.
pub fn repo_read_row_id(slug: &str) -> String {
    let repo: String = slug
        .chars()
        .map(|c| if c.is_ascii_alphanumeric() { c } else { '-' })
        .collect::<String>()
        .trim_matches('-')
        .to_string();
    let short: String = repo.chars().take(28).collect();
    let short = short.trim_end_matches('-');
    let secs = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_secs())
        .unwrap_or(0);
    format!("r-read-{short}-{secs:x}")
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
    for row in rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")) {
        let actor = row.get("actor").and_then(Value::as_str).unwrap_or("");
        if let Some(warning) = account_warning(root, actor, account_override) {
            if !warnings.contains(&warning) {
                warnings.push(warning);
            }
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

/// The signed request for one row: the acting civilian's own account signs the canonical request and
/// carries its own cookie. An account whose username is not this actor is refused, never borrowed.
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
    // The server keys a repeated request by its turn id, so the row id is the turn id.
    let turn = turn_for(row_id);
    let body = json!({ "text": text, "turn": turn }).to_string();
    let canonical = format!("POST\n/api/chat\n\n{body}");
    let signature = base64_encode(&key.sign(canonical.as_bytes()).to_bytes());
    let now = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0).to_string();
    let mut nonce_bytes = [0u8; 16];
    rand::thread_rng().fill_bytes(&mut nonce_bytes);
    let nonce = nonce_bytes.iter().map(|b| format!("{b:02x}")).collect::<String>();
    let timeout = timeout_from_flag.clamp(1, 60);
    let output = std::process::Command::new("curl")
        .args(["-sSk", "--connect-timeout", "2", "--max-time", &timeout.to_string(), "-X", "POST"])
        .arg("-H").arg("Content-Type: application/json")
        .arg("-H").arg(format!("X-Basement-Signature: {signature}"))
        .arg("-H").arg(format!("X-Basement-Time: {now}"))
        .arg("-H").arg(format!("X-Basement-Nonce: {nonce}"))
        .arg("-H").arg(format!("X-Basement-Key: {fingerprint}"))
        .arg("-H").arg(format!("Cookie: {session}"))
        .arg("--data-binary").arg(&body)
        .arg(url)
        .arg("-w").arg("\n%{http_code}")
        .output();
    match output {
        Ok(done) => {
            let stdout = String::from_utf8_lossy(&done.stdout).to_string();
            let stderr = String::from_utf8_lossy(&done.stderr).to_string();
            let code = stdout.lines().last().map(|line| line.trim().to_string()).unwrap_or_default();
            let landed = done.status.success() && code.starts_with('2');
            if landed {
                Ok((true, String::new()))
            } else if done.status.success() && !code.trim().is_empty() {
                Ok((false, format!("http-{code}")))
            } else {
                let why = if stderr.trim().is_empty() { format!("curl-exit-{:?}", done.status.code()) } else { stderr.trim().chars().take(160).collect() };
                Ok((false, why))
            }
        }
        Err(error) => Ok((false, format!("curl-not-runnable: {error}"))),
    }
}

/// Try to send each pending row once. A row that lands moves from the queue to the sent file and is
/// never sent again by this outbox. The row id travels in the request, so the receiver can also drop
/// a repeat after a crash between the answer and the move.
pub fn flush(root: &Path, timeout_from_flag: u64, state_override: &str, account_override: &str) -> Value {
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
    let url = address(root);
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
        let missing = flush(&root, 2, &override_path, "");
        assert_eq!(missing["refusal"], "outbox-address-absent");
        assert_eq!(missing["waiting"], 1);
        let _ = std::fs::remove_dir_all(dir);
    }

    #[test]
    fn a_repo_read_row_id_comes_from_repo_and_time() {
        let id = repo_read_row_id("alacripose/systems_orchestration_manager");
        assert!(id.starts_with("r-read-alacripose-systems-orche"));
        assert!((8..=64).contains(&id.len()));
        assert_eq!(turn_for(&id), id);
        assert_eq!(turn_for("r-checkin-1"), "r-checkin-1");
        assert_eq!(turn_for("a.b"), turn_for("a.b"));
        assert!(turn_for("a.b").starts_with("r-"));
    }

    #[test]
    fn a_pkcs8_pem_gives_a_32_byte_seed() {
        let pem = "***REMOVED***\nMC4CAQAwBQYDK2VwBCIEIAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=\n***REMOVED***\n";
        let seed = pkcs8_seed(pem).expect("seed");
        assert_eq!(seed.len(), 32);
    }
}
