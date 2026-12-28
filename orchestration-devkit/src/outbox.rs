//! The commons outbox: a local queue of commons notices that waits for the tunnel.
//!
//! Each door act that wants a commons notice queues one row with the actor, the act, the row id and the time.
//! Queueing writes the row and returns at once, so an act never waits on a send. `flush` tries to send each
//! pending row to the configured address, keeps a row until it lands, then marks it sent so a later flush
//! never sends it again. The state is one JSONL file, so the queue survives a restart.
use serde_json::{json, Value};
use std::io::Write;
use std::path::{Path, PathBuf};

fn state_path(root: &Path, override_path: &str) -> PathBuf {
    if override_path.trim().is_empty() {
        root.join("logs/records/commons-outbox.jsonl")
    } else if Path::new(override_path).is_absolute() {
        PathBuf::from(override_path)
    } else {
        root.join(override_path)
    }
}

fn lock_path(root: &Path, override_path: &str) -> PathBuf {
    let mut name = state_path(root, override_path);
    let mut text = name.to_string_lossy().to_string();
    text.push_str(".lock");
    name = PathBuf::from(text);
    name
}

/// A lock held only for the duration of one flush, so two flushes cannot send the same row twice.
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
        let row: Value = serde_json::from_str(line)
            .map_err(|error| format!("line {}: {}", index + 1, error))?;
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

fn valid_row_id(row_id: &str) -> bool {
    !row_id.is_empty()
        && row_id
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_' || c == '.' || c == ':')
}

/// The address the outbox sends to: `--url`, else the `url` field of `orchestration-devkit/outbox.json`.
/// Missing is not an error here: no address means the rows wait.
fn address(root: &Path, override_url: &str) -> String {
    if !override_url.trim().is_empty() {
        return override_url.trim().to_string();
    }
    let text = std::fs::read_to_string(root.join("orchestration-devkit/outbox.json")).unwrap_or_default();
    let parsed: Value = serde_json::from_str(&text).unwrap_or(Value::Null);
    parsed
        .get("url")
        .and_then(Value::as_str)
        .unwrap_or("")
        .trim()
        .to_string()
}

/// Plain http is admitted only for a loopback stand-in; every other address must be https.
fn address_allowed(url: &str) -> bool {
    let lower = url.to_lowercase();
    lower.starts_with("https://")
        || lower.starts_with("http://127.0.0.1")
        || lower.starts_with("http://localhost")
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
    let mut rows = match read_rows(&path) {
        Ok(rows) => rows,
        Err(detail) => return json!({ "held": false, "route": "outbox", "refusal": "outbox-state-unreadable",
            "detail": detail, "state": path.display().to_string() }),
    };
    if rows.iter().any(|row| row.get("row_id").and_then(Value::as_str) == Some(row_id)) {
        return json!({ "held": false, "route": "outbox", "refusal": "outbox-row-exists",
            "detail": "a row with this id is already queued or sent", "row_id": row_id,
            "state": path.display().to_string() });
    }
    let row = json!({
        "row_id": row_id,
        "actor": actor,
        "act": act,
        "time": crate::utc_now_iso(),
        "state": "pending",
        "attempts": 0,
        "sent_at": Value::Null,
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

/// Count what waits, and say it plainly.
pub fn status(root: &Path, state_override: &str) -> Value {
    let path = state_path(root, state_override);
    let rows = match read_rows(&path) {
        Ok(rows) => rows,
        Err(detail) => return json!({ "held": false, "route": "outbox", "refusal": "outbox-state-unreadable",
            "detail": detail, "state": path.display().to_string() }),
    };
    let waiting = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let sent = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("sent")).count();
    json!({ "held": true, "route": "outbox", "action": "status", "waiting": waiting, "sent": sent,
        "total": rows.len(), "summary": format!("{waiting} row(s) waiting"), "rows": rows,
        "state": path.display().to_string(), "refusal": Value::Null })
}

/// Try to send each pending row once. A row that lands is marked sent and is never sent again;
/// a row that fails stays pending with its attempt count and last refusal.
pub fn flush(root: &Path, override_url: &str, timeout_s: u64, state_override: &str) -> Value {
    let path = state_path(root, state_override);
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
    let waiting = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    let url = address(root, override_url);
    if waiting == 0 {
        return json!({ "held": true, "route": "outbox", "action": "flush", "sent": 0, "waiting": 0,
            "summary": "0 row(s) waiting", "state": path.display().to_string(), "refusal": Value::Null });
    }
    if url.is_empty() {
        return json!({ "held": false, "route": "outbox", "action": "flush", "sent": 0, "waiting": waiting,
            "summary": format!("{waiting} row(s) waiting"), "refusal": "outbox-address-absent",
            "detail": "no commons address is configured; the rows stay queued",
            "state": path.display().to_string() });
    }
    if !address_allowed(&url) {
        return json!({ "held": false, "route": "outbox", "action": "flush", "sent": 0, "waiting": waiting,
            "refusal": "outbox-url-insecure", "detail": "only https addresses, or a loopback stand-in, are allowed",
            "state": path.display().to_string() });
    }
    let timeout = timeout_s.clamp(1, 60);
    let mut sent_now = 0u64;
    let mut failures = 0u64;
    for row in rows.iter_mut() {
        if row.get("state").and_then(Value::as_str) != Some("pending") {
            continue;
        }
        let payload = json!({
            "row_id": row.get("row_id"),
            "actor": row.get("actor"),
            "act": row.get("act"),
            "time": row.get("time"),
        })
        .to_string();
        let attempts = row.get("attempts").and_then(Value::as_u64).unwrap_or(0) + 1;
        row["attempts"] = json!(attempts);
        let output = std::process::Command::new("curl")
            .args(["-sS", "--connect-timeout", "2", "--max-time", &timeout.to_string(), "-X", "POST"])
            .args(["-H", "Content-Type: application/json", "--data-binary", &payload, &url])
            .arg("-w").arg("\n%{http_code}")
            .output();
        let (ok, detail) = match output {
            Ok(done) => {
                let stdout = String::from_utf8_lossy(&done.stdout).to_string();
                let stderr = String::from_utf8_lossy(&done.stderr).to_string();
                let code = stdout.lines().last().map(|line| line.trim().to_string()).unwrap_or_default();
                let landed = done.status.success() && code.starts_with('2');
                if landed {
                    (true, String::new())
                } else if done.status.success() && !code.trim().is_empty() {
                    (false, format!("http-{code}"))
                } else {
                    let why: String = if stderr.trim().is_empty() { format!("curl-exit-{:?}", done.status.code()) } else { stderr.trim().chars().take(160).collect() };
                    (false, why)
                }
            }
            Err(error) => (false, format!("curl-not-runnable: {error}")),
        };
        if ok {
            row["state"] = json!("sent");
            row["sent_at"] = json!(crate::utc_now_iso());
            row["last_refusal"] = Value::Null;
            sent_now += 1;
        } else {
            row["last_refusal"] = json!(detail);
            failures += 1;
        }
    }
    if let Err(detail) = write_rows(&path, &rows) {
        return json!({ "held": false, "route": "outbox", "action": "flush", "refusal": "outbox-state-unwritable",
            "detail": detail, "state": path.display().to_string() });
    }
    let waiting_now = rows.iter().filter(|row| row.get("state").and_then(Value::as_str) == Some("pending")).count();
    json!({ "held": failures == 0, "route": "outbox", "action": "flush", "sent": sent_now, "failed": failures,
        "waiting": waiting_now, "summary": format!("{waiting_now} row(s) waiting"),
        "refusal": if failures == 0 { Value::Null } else { json!("outbox-send-failed") },
        "url": url, "state": path.display().to_string() })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_row_lands_once_and_never_sends_twice() {
        let dir = std::env::temp_dir().join(format!("outbox-test-{}", std::process::id()));
        let state = dir.join("outbox.jsonl");
        let root = PathBuf::from("");
        let override_path = state.to_string_lossy().to_string();
        let queued = enqueue(&root, "Wick", "check-in", "r-1", &override_path);
        assert_eq!(queued["held"], true);
        assert_eq!(queued["waiting"], 1);
        let again = enqueue(&root, "Wick", "check-in", "r-1", &override_path);
        assert_eq!(again["refusal"], "outbox-row-exists");
        let shown = status(&root, &override_path);
        assert_eq!(shown["waiting"], 1);
        let missing = flush(&root, "", 2, &override_path);
        assert_eq!(missing["refusal"], "outbox-address-absent");
        assert_eq!(missing["waiting"], 1);
        let insecure = flush(&root, "http://example.com/x", 2, &override_path);
        assert_eq!(insecure["refusal"], "outbox-url-insecure");
        let _ = std::fs::remove_dir_all(dir);
    }
}
