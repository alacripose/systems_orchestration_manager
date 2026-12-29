//! Buffy's signed door route.
//!
//! One pinned Ed25519 key fingerprint is admitted. A signed request names a read act or one lane
//! write, the route runs the family door binary on this office machine, and the door's own JSON
//! answer comes back. The write path admits one file under Buffy's lane only, with the lane owner
//! ticket named in the signed request. All other operations return `route-op-refused`.
//!
//! This binary is separate from `devkit-example.exe`. It never edits the deployed door, the office
//! marker or any project file. It runs `read`, `list`, `search` and one proved `write` through the
//! deployed door.

use ed25519_dalek::{Signature, Verifier, VerifyingKey};
use serde_json::{json, Value};
use std::collections::HashMap;
use std::fs;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const DEFAULT_OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const DEFAULT_DOOR: &str = "orchestration-devkit/target/release/devkit-example.exe";
const PINNED_FINGERPRINT: &str = "SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM";
const MAX_HEADER_BYTES: usize = 65_536;
const MAX_BODY_BYTES: usize = 2 * 1024 * 1024;
const STALE_SECONDS: u64 = 300;
const NONCE_KEEP_SECONDS: u64 = 900;
const LANE_REL: &str = "lives/buffy/tree";
const MAX_WRITE_BYTES: usize = 1024 * 1024;
const B64: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

#[derive(Clone)]
struct Config {
    office: String,
    door: String,
    fingerprint: String,
    key_file: PathBuf,
    lane: PathBuf,
    lane_ticket: String,
    lane_valid: bool,
    key_a: String,
    key_b: String,
    created_file: PathBuf,
    created: Arc<Mutex<CreatedState>>,
}

struct CreatedState {
    files: HashMap<String, Value>,
    valid: bool,
}

struct Request {
    method: String,
    target: String,
    headers: HashMap<String, String>,
    body: Vec<u8>,
}

fn b64_encode(data: &[u8]) -> String {
    let mut out = String::with_capacity((data.len() + 2) / 3 * 4);
    for chunk in data.chunks(3) {
        let b0 = chunk[0] as u32;
        let b1 = *chunk.get(1).unwrap_or(&0) as u32;
        let b2 = *chunk.get(2).unwrap_or(&0) as u32;
        let n = (b0 << 16) | (b1 << 8) | b2;
        out.push(B64[((n >> 18) & 63) as usize] as char);
        out.push(B64[((n >> 12) & 63) as usize] as char);
        if chunk.len() > 1 {
            out.push(B64[((n >> 6) & 63) as usize] as char);
        } else {
            out.push('=');
        }
        if chunk.len() > 2 {
            out.push(B64[(n & 63) as usize] as char);
        } else {
            out.push('=');
        }
    }
    out
}

fn b64_decode(text: &str) -> Option<Vec<u8>> {
    let mut out = Vec::with_capacity(text.len() / 4 * 3);
    let mut block = [0u8; 4];
    let mut count = 0usize;
    let mut padding = 0usize;
    for ch in text.bytes() {
        let value = match ch {
            b'A'..=b'Z' => ch - b'A',
            b'a'..=b'z' => ch - b'a' + 26,
            b'0'..=b'9' => ch - b'0' + 52,
            b'+' => 62,
            b'/' => 63,
            b'=' => {
                padding += 1;
                continue;
            }
            b'\n' | b'\r' | b' ' | b'\t' => continue,
            _ => return None,
        };
        if padding > 0 {
            return None;
        }
        block[count] = value;
        count += 1;
        if count == 4 {
            out.push((block[0] << 2) | (block[1] >> 4));
            out.push((block[1] << 4) | (block[2] >> 2));
            out.push((block[2] << 6) | block[3]);
            count = 0;
        }
    }
    match (count, padding) {
        (0, 0) => Some(out),
        (2, 2) => {
            out.push((block[0] << 2) | (block[1] >> 4));
            Some(out)
        }
        (3, 1) => {
            out.push((block[0] << 2) | (block[1] >> 4));
            out.push((block[1] << 4) | (block[2] >> 2));
            Some(out)
        }
        _ => None,
    }
}

fn ssh_string(bytes: &[u8], out: &mut Vec<u8>) {
    out.extend_from_slice(&(bytes.len() as u32).to_be_bytes());
    out.extend_from_slice(bytes);
}

fn ssh_ed25519_blob(raw: &[u8; 32]) -> Vec<u8> {
    let mut blob = Vec::with_capacity(51);
    ssh_string(b"ssh-ed25519", &mut blob);
    ssh_string(raw, &mut blob);
    blob
}

fn fingerprint_of_blob(blob: &[u8]) -> String {
    let digest = ring::digest::digest(&ring::digest::SHA256, blob);
    format!("SHA256:{}", b64_encode(digest.as_ref()).trim_end_matches('='))
}

fn read_u32(bytes: &[u8], at: &mut usize) -> Option<u32> {
    if *at + 4 > bytes.len() {
        return None;
    }
    let value = u32::from_be_bytes([bytes[*at], bytes[*at + 1], bytes[*at + 2], bytes[*at + 3]]);
    *at += 4;
    Some(value)
}

fn read_ssh_string<'a>(bytes: &'a [u8], at: &mut usize) -> Option<&'a [u8]> {
    let len = read_u32(bytes, at)? as usize;
    if *at + len > bytes.len() {
        return None;
    }
    let slice = &bytes[*at..*at + len];
    *at += len;
    Some(slice)
}

fn parse_ssh_ed25519_blob(blob: &[u8]) -> Option<[u8; 32]> {
    let mut at = 0usize;
    let kind = read_ssh_string(blob, &mut at)?;
    if kind != b"ssh-ed25519" {
        return None;
    }
    let key = read_ssh_string(blob, &mut at)?;
    if key.len() != 32 || at != blob.len() {
        return None;
    }
    let mut raw = [0u8; 32];
    raw.copy_from_slice(key);
    Some(raw)
}

/// Parses an OpenSSH public key line, base64 SPKI, base64 SSH blob or bare 32-byte key.
/// Returns the raw 32-byte public key and the matching OpenSSH fingerprint.
fn parse_public_key(value: &str) -> Result<([u8; 32], String), String> {
    let trimmed = value.trim();
    if trimmed.is_empty() {
        return Err("route-key-absent".to_string());
    }
    let mut parts = trimmed.split_whitespace();
    let first = parts.next().unwrap_or("");
    if first == "ssh-ed25519" {
        let blob_text = parts.next().ok_or_else(|| "route-key-unreadable".to_string())?;
        let blob = b64_decode(blob_text).ok_or_else(|| "route-key-unreadable".to_string())?;
        let raw = parse_ssh_ed25519_blob(&blob).ok_or_else(|| "route-key-unreadable".to_string())?;
        return Ok((raw, fingerprint_of_blob(&blob)));
    }
    let bytes = b64_decode(trimmed).ok_or_else(|| "route-key-unreadable".to_string())?;
    if bytes.len() == 32 {
        let mut raw = [0u8; 32];
        raw.copy_from_slice(&bytes);
        return Ok((raw, fingerprint_of_blob(&ssh_ed25519_blob(&raw))));
    }
    if bytes.len() == 44 && bytes[..12] == [0x30, 0x2a, 0x30, 0x05, 0x06, 0x03, 0x2b, 0x65, 0x70, 0x03, 0x21, 0x00] {
        let mut raw = [0u8; 32];
        raw.copy_from_slice(&bytes[12..44]);
        return Ok((raw, fingerprint_of_blob(&ssh_ed25519_blob(&raw))));
    }
    if let Some(raw) = parse_ssh_ed25519_blob(&bytes) {
        return Ok((raw, fingerprint_of_blob(&bytes)));
    }
    Err("route-key-unreadable".to_string())
}

fn find_bytes(haystack: &[u8], needle: &[u8]) -> Option<usize> {
    if needle.is_empty() || haystack.len() < needle.len() {
        return None;
    }
    haystack.windows(needle.len()).position(|window| window == needle)
}

fn read_request(stream: &mut TcpStream) -> Result<Request, String> {
    let mut buf: Vec<u8> = Vec::new();
    let mut tmp = [0u8; 4096];
    let header_end;
    loop {
        if let Some(pos) = find_bytes(&buf, b"\r\n\r\n") {
            header_end = pos + 4;
            break;
        }
        if buf.len() > MAX_HEADER_BYTES {
            return Err("request-headers-too-large".to_string());
        }
        let n = stream.read(&mut tmp).map_err(|error| format!("request-read-failed: {error}"))?;
        if n == 0 {
            return Err("request-incomplete".to_string());
        }
        buf.extend_from_slice(&tmp[..n]);
    }
    let head = String::from_utf8_lossy(&buf[..header_end - 4]).to_string();
    let mut lines = head.split("\r\n");
    let first = lines.next().ok_or_else(|| "request-line-absent".to_string())?;
    let mut parts = first.split_whitespace();
    let method = parts.next().unwrap_or("").to_string();
    let target = parts.next().unwrap_or("").to_string();
    if method.is_empty() || target.is_empty() {
        return Err("request-line-invalid".to_string());
    }
    let mut headers: HashMap<String, String> = HashMap::new();
    for line in lines {
        if let Some((name, value)) = line.split_once(':') {
            headers.insert(name.trim().to_ascii_lowercase(), value.trim().to_string());
        }
    }
    let content_length: usize = headers
        .get("content-length")
        .and_then(|value| value.parse().ok())
        .unwrap_or(0);
    if content_length > MAX_BODY_BYTES {
        return Err("request-body-too-large".to_string());
    }
    let total = header_end + content_length;
    while buf.len() < total {
        let n = stream.read(&mut tmp).map_err(|error| format!("request-read-failed: {error}"))?;
        if n == 0 {
            break;
        }
        buf.extend_from_slice(&tmp[..n]);
        if buf.len() > total + MAX_HEADER_BYTES {
            break;
        }
    }
    if buf.len() < total {
        return Err("request-body-incomplete".to_string());
    }
    Ok(Request {
        method,
        target,
        headers,
        body: buf[header_end..total].to_vec(),
    })
}

fn status_text(status: u16) -> &'static str {
    match status {
        200 => "OK",
        400 => "Bad Request",
        401 => "Unauthorized",
        403 => "Forbidden",
        404 => "Not Found",
        405 => "Method Not Allowed",
        413 => "Payload Too Large",
        500 => "Internal Server Error",
        502 => "Bad Gateway",
        _ => "Status",
    }
}

fn respond(stream: &mut TcpStream, status: u16, value: &Value) {
    let body = serde_json::to_string(value).unwrap_or_else(|_| "{\"held\":false,\"refusal\":\"route-response-failed\"}".to_string());
    let head = format!(
        "HTTP/1.1 {status} {}\r\nContent-Type: application/json\r\nContent-Length: {}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n",
        status_text(status),
        body.len()
    );
    let _ = stream.write_all(head.as_bytes());
    let _ = stream.write_all(body.as_bytes());
    let _ = stream.flush();
}

fn now_seconds() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0)
}

fn split_target(target: &str) -> (&str, &str) {
    match target.split_once('?') {
        Some((path, query)) => (path, query),
        None => (target, ""),
    }
}

fn valid_ticket(ticket: &str) -> bool {
    ticket.starts_with("T-")
        && ticket.len() >= 3
        && ticket.len() <= 80
        && ticket.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_' || c == '@' || c == '.')
}

fn valid_path(path: &str) -> bool {
    !path.is_empty() && path.len() <= 4096 && !path.contains('\0') && !path.contains('\n') && !path.contains('\r')
}

fn ticket_id_of(ticket: &str) -> String {
    ticket
        .trim()
        .split_whitespace()
        .next()
        .unwrap_or("")
        .split('@')
        .next()
        .unwrap_or("")
        .trim()
        .to_string()
}

fn ticket_exists(office: &str, id: &str) -> bool {
    let root = Path::new(office).join("tickets");
    root.join(format!("{id}.md")).is_file() || root.join("archive").join(format!("{id}.md")).is_file()
}

fn load_created(path: &Path) -> CreatedState {
    let text = match fs::read_to_string(path) {
        Ok(text) => text,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
            return CreatedState { files: HashMap::new(), valid: true }
        }
        Err(_) => return CreatedState { files: HashMap::new(), valid: false },
    };
    let value: Value = match serde_json::from_str(&text) {
        Ok(value) => value,
        Err(_) => return CreatedState { files: HashMap::new(), valid: false },
    };
    let mut files = HashMap::new();
    let rows = value.get("files").and_then(Value::as_array).cloned().unwrap_or_default();
    for row in rows {
        let file_path = row
            .get("path")
            .and_then(Value::as_str)
            .or_else(|| row.as_str())
            .unwrap_or("")
            .to_string();
        if file_path.is_empty() {
            continue;
        }
        let entry = if row.is_object() { row } else { json!({ "path": file_path }) };
        files.insert(file_path.to_lowercase(), entry);
    }
    CreatedState { files, valid: true }
}

fn save_created(path: &Path, files: &HashMap<String, Value>) {
    let mut rows: Vec<Value> = files.values().cloned().collect();
    rows.sort_by_key(|row| row.get("path").and_then(Value::as_str).unwrap_or("").to_string());
    let doc = json!({ "schema": "buffy-route.created/1", "files": rows });
    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    if let Ok(text) = serde_json::to_string_pretty(&doc) {
        if let Err(error) = fs::write(path, text) {
            eprintln!("buffy-route created-ledger-write-failed error={error}");
        }
    }
}

fn agents_digest_for(lane: &Path, target: &Path) -> Option<String> {
    let mut dir = target.parent()?;
    loop {
        if !dir.starts_with(lane) {
            break;
        }
        let candidate = dir.join("AGENTS.md");
        if candidate.is_file() {
            let bytes = fs::read(&candidate).ok()?;
            return Some(format!("blake3:{}", blake3::hash(&bytes).to_hex()));
        }
        if dir == lane {
            break;
        }
        dir = dir.parent()?;
    }
    None
}

fn lane_refused(detail: &str) -> Value {
    json!({
        "held": false,
        "refusal": "route-write-lane-refused",
        "detail": detail
    })
}

fn validate_lane_path(config: &Config, raw: &str) -> Result<(String, String, PathBuf), Value> {
    if raw.is_empty() || raw.len() > 2000 || raw.contains('\0') || raw.contains('\n') || raw.contains('\r') {
        return Err(lane_refused("path must be a non-empty single-line path"));
    }
    if raw.contains('\\') {
        return Err(lane_refused("use forward slashes in the lane path"));
    }
    if raw.starts_with('/') || raw.contains(':') {
        return Err(lane_refused("path must be relative to the office root"));
    }
    let parts: Vec<&str> = raw.split('/').collect();
    if parts.iter().any(|part| part.is_empty() || *part == "." || *part == "..") {
        return Err(lane_refused("path must not contain empty, dot or parent segments"));
    }
    if parts.len() < 4
        || !parts[0].eq_ignore_ascii_case("lives")
        || !parts[1].eq_ignore_ascii_case("buffy")
        || !parts[2].eq_ignore_ascii_case("tree")
    {
        return Err(lane_refused("path must start with lives/buffy/tree/"));
    }
    let target = config.lane.join(parts[3..].join("/"));
    if !target.starts_with(&config.lane) || target == config.lane {
        return Err(lane_refused("path is outside Buffy's lane"));
    }
    let mut cur = config.lane.clone();
    for part in &parts[3..] {
        cur.push(part);
        if let Ok(meta) = fs::symlink_metadata(&cur) {
            if meta.file_type().is_symlink() {
                return Err(lane_refused("path crosses a symlink in the lane"));
            }
        }
    }
    let key = parts[3..]
        .iter()
        .map(|part| part.to_ascii_lowercase())
        .collect::<Vec<_>>()
        .join("/");
    Ok((raw.to_string(), key, target))
}

fn check_auth(request: &Request, config: &Config, nonces: &Arc<Mutex<HashMap<String, u64>>>) -> Result<(String, [u8; 32]), (u16, Value)> {
    let method_path = request.target.as_str();
    let (path, query) = split_target(method_path);
    let public_key_text = request.headers.get("x-buffy-public-key").cloned().unwrap_or_default();
    let signature_text = request.headers.get("x-buffy-signature").cloned().unwrap_or_default();
    let time_text = request.headers.get("x-buffy-time").cloned().unwrap_or_default();
    let nonce = request.headers.get("x-buffy-nonce").cloned().unwrap_or_default();
    if public_key_text.is_empty() || signature_text.is_empty() || time_text.is_empty() || nonce.is_empty() {
        return Err((401, json!({
            "held": false,
            "refusal": "route-signature-incomplete",
            "detail": "send X-Buffy-Public-Key, X-Buffy-Time, X-Buffy-Nonce and X-Buffy-Signature"
        })));
    }
    let (raw, fingerprint) = parse_public_key(&public_key_text).map_err(|code| (401, json!({
        "held": false,
        "refusal": code,
        "detail": "the public key header is not an Ed25519 public key"
    })))?;
    if fingerprint != config.fingerprint {
        return Err((403, json!({
            "held": false,
            "refusal": "route-key-refused",
            "detail": "only the pinned Buffy route key fingerprint is admitted",
            "expected_fingerprint": config.fingerprint,
            "presented_fingerprint": fingerprint
        })));
    }
    let sent_time: u64 = time_text.parse().map_err(|_| (401, json!({
        "held": false,
        "refusal": "route-time-invalid",
        "detail": "X-Buffy-Time must be unix seconds"
    })))?;
    let now = now_seconds();
    if now.abs_diff(sent_time) > STALE_SECONDS {
        return Err((401, json!({
            "held": false,
            "refusal": "route-request-stale",
            "detail": "X-Buffy-Time is outside the five minute window",
            "now": now,
            "sent": sent_time
        })));
    }
    if nonce.len() < 16 || nonce.len() > 128 || !nonce.chars().all(|c| c.is_ascii_hexdigit() || c == '-') {
        return Err((401, json!({
            "held": false,
            "refusal": "route-nonce-invalid",
            "detail": "X-Buffy-Nonce must be a 16 byte hex nonce"
        })));
    }
    {
        let mut seen = nonces.lock().unwrap_or_else(|poisoned| poisoned.into_inner());
        seen.retain(|_, at| now.saturating_sub(*at) <= NONCE_KEEP_SECONDS);
        if seen.contains_key(&nonce) {
            return Err((401, json!({
                "held": false,
                "refusal": "route-nonce-replayed",
                "detail": "this nonce was already used"
            })));
        }
        seen.insert(nonce.clone(), now);
    }
    let signature_bytes = b64_decode(&signature_text).ok_or_else(|| (401, json!({
        "held": false,
        "refusal": "route-signature-invalid",
        "detail": "signature is not base64"
    })))?;
    let signature = Signature::from_slice(&signature_bytes).map_err(|_| (401, json!({
        "held": false,
        "refusal": "route-signature-invalid",
        "detail": "signature is not 64 bytes"
    })))?;
    let key = VerifyingKey::from_bytes(&raw).map_err(|_| (401, json!({
        "held": false,
        "refusal": "route-key-invalid",
        "detail": "public key is not a valid Ed25519 point"
    })))?;
    let body = String::from_utf8_lossy(&request.body);
    let canonical = format!("{}\n{}\n{}\n{}", request.method, path, query, body);
    if key.verify(canonical.as_bytes(), &signature).is_err() {
        return Err((401, json!({
            "held": false,
            "refusal": "route-signature-invalid",
            "detail": "the Ed25519 signature does not verify over method, path, query and body"
        })));
    }
    Ok((fingerprint, raw))
}

fn enroll_key(config: &Config, raw: &[u8; 32], fingerprint: &str) {
    if config.key_file.exists() {
        return;
    }
    if let Some(parent) = config.key_file.parent() {
        let _ = std::fs::create_dir_all(parent);
    }
    let line = format!("ssh-ed25519 {} buffy_route_ed25519\n", b64_encode(&ssh_ed25519_blob(raw)));
    match std::fs::write(&config.key_file, line) {
        Ok(()) => eprintln!("route key enrolled fingerprint={fingerprint} path={}", config.key_file.display()),
        Err(error) => eprintln!("route key enroll failed path={} error={error}", config.key_file.display()),
    }
}

fn handle_write(body: &Value, config: &Config, stream: &mut TcpStream) {
    let ticket_raw = body.get("ticket").and_then(Value::as_str).unwrap_or("");
    if ticket_raw.trim().is_empty() {
        respond(stream, 400, &json!({
            "held": false,
            "refusal": "route-write-ticket-absent",
            "detail": "a write needs the lane owner ticket in the signed request"
        }));
        return;
    }
    let ticket_id = ticket_id_of(ticket_raw);
    if !valid_ticket(&ticket_id) || !ticket_exists(&config.office, &ticket_id) {
        respond(stream, 404, &json!({
            "held": false,
            "refusal": "route-ticket-refused",
            "detail": format!("ticket {ticket_id} does not exist at tickets/{ticket_id}.md"),
            "ticket": ticket_id
        }));
        return;
    }
    if !config.lane_valid || config.lane_ticket.is_empty() {
        respond(stream, 503, &json!({
            "held": false,
            "refusal": "route-write-lane-absent",
            "detail": "the Buffy lane owner could not be read from lives/buffy/life.json"
        }));
        return;
    }
    if ticket_id != config.lane_ticket {
        respond(stream, 403, &json!({
            "held": false,
            "refusal": "route-write-ticket-refused",
            "detail": format!("ticket {ticket_id} does not own Buffy's lane; the lane owner is {}", config.lane_ticket)
        }));
        return;
    }
    let raw_path = body.get("path").and_then(Value::as_str).unwrap_or("");
    let (relative, key, target) = match validate_lane_path(config, raw_path) {
        Ok(parts) => parts,
        Err(refusal) => {
            respond(stream, 403, &refusal);
            return;
        }
    };
    let bytes = if let Some(text) = body.get("content").and_then(Value::as_str) {
        text.as_bytes().to_vec()
    } else if let Some(encoded) = body.get("content_base64").and_then(Value::as_str) {
        match b64_decode(encoded) {
            Some(bytes) => bytes,
            None => {
                respond(stream, 400, &json!({
                    "held": false,
                    "refusal": "route-body-invalid",
                    "detail": "content_base64 is not valid base64"
                }));
                return;
            }
        }
    } else {
        respond(stream, 400, &json!({
            "held": false,
            "refusal": "route-body-invalid",
            "detail": "write needs content or content_base64"
        }));
        return;
    };
    if bytes.len() > MAX_WRITE_BYTES {
        respond(stream, 413, &json!({
            "held": false,
            "refusal": "route-write-too-large",
            "detail": format!("write content is over {MAX_WRITE_BYTES} bytes")
        }));
        return;
    }
    let agents = match agents_digest_for(&config.lane, &target) {
        Some(digest) => digest,
        None => {
            respond(stream, 500, &json!({
                "held": false,
                "refusal": "route-write-agents-absent",
                "detail": "the lane AGENTS.md register could not be read"
            }));
            return;
        }
    };
    let mut state = config.created.lock().unwrap_or_else(|poisoned| poisoned.into_inner());
    if !state.valid {
        respond(stream, 503, &json!({
            "held": false,
            "refusal": "route-write-ledger-invalid",
            "detail": "route/state/created.json is unreadable; write refused"
        }));
        return;
    }
    if target.exists() {
        if target.is_dir() || !state.files.contains_key(&key) {
            respond(stream, 409, &json!({
                "held": false,
                "refusal": "route-write-overwrite-refused",
                "detail": "file exists in the lane and was not created through this route",
                "path": relative
            }));
            return;
        }
    }
    let door_ticket = format!("{ticket_id} agents={agents}");
    let child = Command::new(&config.door)
        .arg("prove-write")
        .arg("--path")
        .arg(&relative)
        .arg("--ticket")
        .arg(&door_ticket)
        .arg("--key-a")
        .arg(&config.key_a)
        .arg("--key-b")
        .arg(&config.key_b)
        .arg("--encoding")
        .arg("base64")
        .env("DEVKIT_ROOT", &config.office)
        .current_dir(&config.office)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn();
    let mut child = match child {
        Ok(child) => child,
        Err(error) => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-unreachable",
                "detail": format!("could not run the deployed door: {error}")
            }));
            return;
        }
    };
    if let Some(mut stdin) = child.stdin.take() {
        if let Err(error) = stdin.write_all(b64_encode(&bytes).as_bytes()) {
            let _ = child.wait();
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-stdin-failed",
                "detail": format!("could not send bytes to the door: {error}")
            }));
            return;
        }
    }
    let output = match child.wait_with_output() {
        Ok(output) => output,
        Err(error) => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-unreachable",
                "detail": format!("could not read the door answer: {error}")
            }));
            return;
        }
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    let answer = serde_json::Deserializer::from_str(&stdout)
        .into_iter::<Value>()
        .next()
        .and_then(|item| item.ok());
    let answer = match answer {
        Some(value) => value,
        None => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-answer-unreadable",
                "detail": "the door did not print a JSON answer",
                "door_exit": output.status.code(),
                "stdout": stdout.chars().take(500).collect::<String>(),
                "stderr": stderr.chars().take(500).collect::<String>()
            }));
            return;
        }
    };
    if answer.get("held").and_then(Value::as_bool) == Some(true) {
        let entry = json!({
            "path": key,
            "created_at": now_seconds(),
            "digest": answer.get("digest").cloned().unwrap_or(Value::Null)
        });
        state.files.insert(key.clone(), entry);
        save_created(&config.created_file, &state.files);
    }
    respond(stream, 200, &answer);
}

fn handle_main_merge(request: &Request, config: &Config, stream: &mut TcpStream) {
    if request.method != "POST" {
        respond(stream, 405, &json!({
            "held": false,
            "refusal": "route-method-refused",
            "detail": "POST /door/main-merge"
        }));
        return;
    }
    let (path, query) = split_target(&request.target);
    let body_text = match std::str::from_utf8(&request.body) {
        Ok(text) => text.to_string(),
        Err(_) => {
            respond(stream, 400, &json!({
                "held": false,
                "refusal": "route-body-invalid",
                "detail": "main-merge body must be UTF-8 JSON"
            }));
            return;
        }
    };
    let headers = &request.headers;
    let document = json!({
        "method": request.method,
        "path": path,
        "query": query,
        "body": body_text,
        "public_key": headers.get("x-buffy-public-key").cloned().unwrap_or_default(),
        "time": headers.get("x-buffy-time").cloned().unwrap_or_default(),
        "nonce": headers.get("x-buffy-nonce").cloned().unwrap_or_default(),
        "signature": headers.get("x-buffy-signature").cloned().unwrap_or_default()
    });
    let document_text = serde_json::to_string(&document).unwrap_or_default();
    let child = Command::new(&config.door)
        .arg("main-merge")
        .arg("--signed-request")
        .arg("-")
        .env("DEVKIT_ROOT", &config.office)
        .current_dir(&config.office)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn();
    let mut child = match child {
        Ok(child) => child,
        Err(error) => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-unreachable",
                "detail": format!("could not run the deployed door: {error}")
            }));
            return;
        }
    };
    if let Some(mut stdin) = child.stdin.take() {
        if let Err(error) = stdin.write_all(document_text.as_bytes()) {
            let _ = child.wait();
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-stdin-failed",
                "detail": format!("could not send the signed request to the door: {error}")
            }));
            return;
        }
    }
    let output = match child.wait_with_output() {
        Ok(output) => output,
        Err(error) => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-unreachable",
                "detail": format!("could not read the door answer: {error}")
            }));
            return;
        }
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    let answer = serde_json::Deserializer::from_str(&stdout)
        .into_iter::<Value>()
        .next()
        .and_then(|item| item.ok());
    match answer {
        Some(value) => respond(stream, 200, &value),
        None => respond(stream, 502, &json!({
            "held": false,
            "refusal": "route-door-answer-unreadable",
            "detail": "the door did not print a JSON answer",
            "door_exit": output.status.code(),
            "stdout": stdout.chars().take(500).collect::<String>(),
            "stderr": stderr.chars().take(500).collect::<String>()
        })),
    }
}

fn handle_main_push(request: &Request, config: &Config, stream: &mut TcpStream) {
    if request.method != "POST" {
        respond(stream, 405, &json!({
            "held": false,
            "refusal": "route-method-refused",
            "detail": "POST /door/main-push"
        }));
        return;
    }
    let (path, query) = split_target(&request.target);
    let body_text = match std::str::from_utf8(&request.body) {
        Ok(text) => text.to_string(),
        Err(_) => {
            respond(stream, 400, &json!({
                "held": false,
                "refusal": "route-body-invalid",
                "detail": "main-push body must be UTF-8 JSON"
            }));
            return;
        }
    };
    let headers = &request.headers;
    let document = json!({
        "method": request.method,
        "path": path,
        "query": query,
        "body": body_text,
        "public_key": headers.get("x-buffy-public-key").cloned().unwrap_or_default(),
        "time": headers.get("x-buffy-time").cloned().unwrap_or_default(),
        "nonce": headers.get("x-buffy-nonce").cloned().unwrap_or_default(),
        "signature": headers.get("x-buffy-signature").cloned().unwrap_or_default()
    });
    let document_text = serde_json::to_string(&document).unwrap_or_default();
    let child = Command::new(&config.door)
        .arg("main-push")
        .arg("--signed-request")
        .arg("-")
        .env("DEVKIT_ROOT", &config.office)
        .current_dir(&config.office)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn();
    let mut child = match child {
        Ok(child) => child,
        Err(error) => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-unreachable",
                "detail": format!("could not run the deployed door: {error}")
            }));
            return;
        }
    };
    if let Some(mut stdin) = child.stdin.take() {
        if let Err(error) = stdin.write_all(document_text.as_bytes()) {
            let _ = child.wait();
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-stdin-failed",
                "detail": format!("could not send the signed request to the door: {error}")
            }));
            return;
        }
    }
    let output = match child.wait_with_output() {
        Ok(output) => output,
        Err(error) => {
            respond(stream, 502, &json!({
                "held": false,
                "refusal": "route-door-unreachable",
                "detail": format!("could not read the door answer: {error}")
            }));
            return;
        }
    };
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    let answer = serde_json::Deserializer::from_str(&stdout)
        .into_iter::<Value>()
        .next()
        .and_then(|item| item.ok());
    match answer {
        Some(value) => respond(stream, 200, &value),
        None => respond(stream, 502, &json!({
            "held": false,
            "refusal": "route-door-answer-unreadable",
            "detail": "the door did not print a JSON answer",
            "door_exit": output.status.code(),
            "stdout": stdout.chars().take(500).collect::<String>(),
            "stderr": stderr.chars().take(500).collect::<String>()
        })),
    }
}

fn handle_door(request: &Request, config: &Config, stream: &mut TcpStream) {
    let (path, _) = split_target(&request.target);
    if request.method != "POST" {
        respond(stream, 405, &json!({
            "held": false,
            "refusal": "route-method-refused",
            "detail": "POST /door/read, POST /door/list, POST /door/search or POST /door/write"
        }));
        return;
    }
    let body_text = String::from_utf8_lossy(&request.body).to_string();
    let body: Value = match serde_json::from_str(&body_text) {
        Ok(value) => value,
        Err(_) => {
            respond(stream, 400, &json!({
                "held": false,
                "refusal": "route-body-invalid",
                "detail": "body must be JSON with op, path and ticket"
            }));
            return;
        }
    };
    let op = body.get("op").and_then(Value::as_str).unwrap_or(match path {
        "/door/list" => "list",
        "/door/search" => "search",
        "/door/write" => "write",
        _ => "read",
    });
    if op == "write" {
        if path != "/door/write" {
            respond(stream, 403, &json!({
                "held": false,
                "refusal": "route-op-refused",
                "detail": "use POST /door/write for the one lane write",
                "requested_op": op
            }));
            return;
        }
        handle_write(&body, config, stream);
        return;
    }
    if !matches!(op, "read" | "list" | "search") || path == "/door/write" {
        respond(stream, 403, &json!({
            "held": false,
            "refusal": "route-op-refused",
            "detail": "only read, list, search and one lane write are admitted",
            "requested_op": op
        }));
        return;
    }
    let ticket = body.get("ticket").and_then(Value::as_str).unwrap_or("");
    let ticket_id = ticket_id_of(ticket);
    if ticket.trim().is_empty() || !valid_ticket(&ticket_id) {
        respond(stream, 400, &json!({
            "held": false,
            "refusal": "route-ticket-invalid",
            "detail": "send a ticket like T-BUFFY-0035"
        }));
        return;
    }
    if !ticket_exists(&config.office, &ticket_id) {
        respond(stream, 404, &json!({
            "held": false,
            "refusal": "route-ticket-refused",
            "detail": format!("ticket {ticket_id} does not exist at tickets/{ticket_id}.md"),
            "ticket": ticket_id
        }));
        return;
    }
    let path_arg = body.get("path").and_then(Value::as_str).unwrap_or("");
    if !valid_path(path_arg) {
        respond(stream, 400, &json!({
            "held": false,
            "refusal": "route-path-invalid",
            "detail": "path must be a non-empty single-line path"
        }));
        return;
    }
    let mut command = Command::new(&config.door);
    match op {
        "read" => {
            command.arg("read").arg("--path").arg(path_arg).arg("--ticket").arg(ticket);
        }
        "list" => {
            command.arg("list").arg("--path").arg(path_arg).arg("--ticket").arg(ticket);
        }
        "search" => {
            let query = body.get("query").and_then(Value::as_str).unwrap_or("");
            if query.is_empty() || query.len() > 512 || query.contains('\0') {
                respond(stream, 400, &json!({
                    "held": false,
                    "refusal": "route-query-invalid",
                    "detail": "search needs a query up to 512 bytes"
                }));
                return;
            }
            command.arg("search").arg("--path").arg(path_arg).arg("--query").arg(query).arg("--ticket").arg(ticket);
        }
        _ => unreachable!(),
    }
    command.env("DEVKIT_ROOT", &config.office).current_dir(&config.office);
    match command.output() {
        Ok(output) => {
            let stdout = String::from_utf8_lossy(&output.stdout).to_string();
            let stderr = String::from_utf8_lossy(&output.stderr).to_string();
            match serde_json::from_str::<Value>(&stdout) {
                Ok(answer) => respond(stream, 200, &answer),
                Err(_) => respond(stream, 502, &json!({
                    "held": false,
                    "refusal": "route-door-answer-unreadable",
                    "detail": "the door did not print a JSON answer",
                    "door_exit": output.status.code(),
                    "stdout": stdout.chars().take(500).collect::<String>(),
                    "stderr": stderr.chars().take(500).collect::<String>()
                })),
            }
        }
        Err(error) => respond(stream, 502, &json!({
            "held": false,
            "refusal": "route-door-unreachable",
            "detail": format!("could not run the deployed door: {error}")
        })),
    }
}

fn handle(mut stream: TcpStream, config: Arc<Config>, nonces: Arc<Mutex<HashMap<String, u64>>>) {
    let _ = stream.set_read_timeout(Some(Duration::from_secs(20)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(20)));
    let request = match read_request(&mut stream) {
        Ok(request) => request,
        Err(code) => {
            let status = if code == "request-body-too-large" || code == "request-headers-too-large" { 413 } else { 400 };
            respond(&mut stream, status, &json!({ "held": false, "refusal": code }));
            return;
        }
    };
    let (path, _) = split_target(&request.target);
    if request.method == "GET" && path == "/health" {
        let health = json!({
            "held": true,
            "schema": "buffy-route.health/1",
            "service": "buffy-route",
            "pid": std::process::id(),
            "fingerprint": config.fingerprint,
            "key_enrolled": config.key_file.exists(),
            "key_file": config.key_file.display().to_string(),
            "door": config.door,
            "read_routes": ["read", "list", "search"],
            "write_routes": ["write"],
            "main_merge_routes": ["main-merge"],
            "main_merge_policy": "signed request over exact text, one-use nonce, 300 second window, fast-forward local main only",
            "main_push_routes": ["main-push"],
            "main_push_policy": "signed request over exact text, one-use nonce, 300 second window, exact old-sha lease to origin main only, fast-forward only",
            "write_policy": "one file under lives/buffy/tree with the lane owner ticket T-BUFFY-0006",
            "lane": config.lane.display().to_string(),
            "lane_ticket": config.lane_ticket,
            "lane_valid": config.lane_valid,
            "created_file": config.created_file.display().to_string()
        });
        respond(&mut stream, 200, &health);
        return;
    }
    if path == "/door/read" || path == "/door/list" || path == "/door/search" || path == "/door/write" || path == "/door/main-merge" || path == "/door/main-push" {
        match check_auth(&request, &config, &nonces) {
            Ok((fingerprint, raw)) => {
                enroll_key(&config, &raw, &fingerprint);
                if path == "/door/main-merge" {
                    handle_main_merge(&request, &config, &mut stream);
                } else if path == "/door/main-push" {
                    handle_main_push(&request, &config, &mut stream);
                } else {
                    handle_door(&request, &config, &mut stream);
                }
            }
            Err((status, value)) => respond(&mut stream, status, &value),
        }
        return;
    }
    respond(&mut stream, 404, &json!({
        "held": false,
        "refusal": "route-unknown",
        "detail": "GET /health or signed POST /door/read, /door/list, /door/search, /door/write, /door/main-merge, /door/main-push"
    }));
}

fn arg_value(args: &[String], flag: &str) -> Option<String> {
    args.iter().position(|arg| arg == flag).and_then(|index| args.get(index + 1).cloned())
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.iter().any(|arg| arg == "--help" || arg == "-h") {
        println!("usage: buffy-route [--port 8765]");
        println!("env: BUFFY_ROUTE_OFFICE, BUFFY_ROUTE_DOOR, BUFFY_ROUTE_FINGERPRINT, BUFFY_ROUTE_KEY_FILE");
        return;
    }
    let port: u16 = arg_value(&args, "--port").and_then(|value| value.parse().ok()).unwrap_or(8765);
    let office = std::env::var("BUFFY_ROUTE_OFFICE").ok().filter(|v| !v.trim().is_empty()).unwrap_or_else(|| DEFAULT_OFFICE.to_string());
    let door = std::env::var("BUFFY_ROUTE_DOOR").ok().filter(|v| !v.trim().is_empty())
        .unwrap_or_else(|| format!("{}/{}", office.trim_end_matches('/'), DEFAULT_DOOR));
    let fingerprint = std::env::var("BUFFY_ROUTE_FINGERPRINT").ok().filter(|v| !v.trim().is_empty())
        .unwrap_or_else(|| PINNED_FINGERPRINT.to_string());
    let key_file = std::env::var("BUFFY_ROUTE_KEY_FILE").ok().filter(|v| !v.trim().is_empty())
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from(format!("{}/route/keys/buffy_route_ed25519.pub", office.trim_end_matches('/'))));
    let office_clean = office.trim_end_matches('/').trim_end_matches('\\').to_string();
    let lane = PathBuf::from(&office_clean).join(LANE_REL);
    let mut lane_ticket = String::new();
    let mut lane_valid = false;
    if let Ok(text) = fs::read_to_string(Path::new(&office_clean).join("lives/buffy/life.json")) {
        if let Ok(value) = serde_json::from_str::<Value>(&text) {
            let ticket_text = value.get("ticket").and_then(Value::as_str).unwrap_or("");
            let id = ticket_id_of(ticket_text);
            let worktree = value.get("worktree").and_then(Value::as_str).unwrap_or("").replace('\\', "/");
            let wanted = lane.to_string_lossy().replace('\\', "/");
            if !id.is_empty() && worktree.eq_ignore_ascii_case(&wanted) {
                lane_ticket = id;
                lane_valid = true;
            }
        }
    }
    let key_a = std::env::var("BUFFY_ROUTE_KEY_A").ok().filter(|v| !v.trim().is_empty())
        .unwrap_or_else(|| format!("{}/keys/release-a.key", office_clean));
    let key_b = std::env::var("BUFFY_ROUTE_KEY_B").ok().filter(|v| !v.trim().is_empty())
        .unwrap_or_else(|| format!("{}/keys/release-b.key", office_clean));
    let created_file = std::env::var("BUFFY_ROUTE_CREATED_FILE").ok().filter(|v| !v.trim().is_empty())
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from(&office_clean).join("route/state/created.json"));
    let created = Arc::new(Mutex::new(load_created(&created_file)));
    let config = Arc::new(Config { office, door, fingerprint, key_file, lane, lane_ticket, lane_valid, key_a, key_b, created_file, created });
    let listener = match TcpListener::bind(("127.0.0.1", port)) {
        Ok(listener) => listener,
        Err(error) => {
            eprintln!("buffy-route refused bind port={port} error={error}");
            std::process::exit(2);
        }
    };
    eprintln!(
        "buffy-route listening on 127.0.0.1:{port} fingerprint={} key_file={}",
        config.fingerprint,
        config.key_file.display()
    );
    let nonces = Arc::new(Mutex::new(HashMap::new()));
    for incoming in listener.incoming() {
        match incoming {
            Ok(stream) => {
                let config = Arc::clone(&config);
                let nonces = Arc::clone(&nonces);
                std::thread::spawn(move || handle(stream, config, nonces));
            }
            Err(error) => eprintln!("buffy-route accept failed error={error}"),
        }
    }
}
