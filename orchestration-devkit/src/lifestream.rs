//! Roster-identified collab and lifestream posts over TLS.
use serde_json::{json, Value};
use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;
use std::sync::Arc;
use std::time::Duration;

pub const ROSTER: &str = "orchestration-devkit/roster.json";
pub const CERT: &str = "keys/certs/desk-client.pem";
pub const KEY: &str = "keys/certs/desk-client.key";
pub const CA: &str = "keys/certs/ca.pem";
pub const KEY_A: &str = "keys/release-a.key";
pub const KEY_B: &str = "keys/release-b.key";

fn office(rel: &str) -> String { format!("{}/{}", crate::act::office(), rel) }

fn refusal(route: &str, code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "route": route, "refusal": code, "detail": detail.into() })
}

struct RosterRow {
    key: String,
    name: String,
    row: String,
    address: String,
    email: Option<String>,
}

fn roster_lookup(who: &str) -> Result<RosterRow, String> {
    let text = std::fs::read_to_string(office(ROSTER)).map_err(|_| "roster-file-absent".to_string())?;
    let value: Value = serde_json::from_str(&text).map_err(|_| "roster-unreadable".to_string())?;
    let rows = value.get("members").and_then(Value::as_array).ok_or_else(|| "roster-unreadable".to_string())?;
    let wanted = who.trim().to_lowercase();
    if wanted.is_empty() { return Err("roster-row-absent".to_string()); }
    if wanted == "buffy" || wanted == "ala" { return Err("roster-identity-forbidden".to_string()); }
    for row in rows {
        let key = row.get("key").and_then(Value::as_str).unwrap_or("").to_string();
        let name = row.get("name").and_then(Value::as_str).unwrap_or("").to_string();
        if key.eq_ignore_ascii_case(&wanted) || name.eq_ignore_ascii_case(&wanted) {
            if key.is_empty() || name.is_empty() { return Err("roster-row-mismatch".to_string()); }
            let lower = format!("{} {}", key.to_lowercase(), name.to_lowercase());
            if lower.contains("buffy") || lower.contains("ala") { return Err("roster-identity-forbidden".to_string()); }
            let row_path = row.get("row").and_then(Value::as_str).unwrap_or("").to_string();
            let address = row.get("lifestream_tls").and_then(Value::as_str).unwrap_or("").to_string();
            let email = row.get("email").and_then(Value::as_str).map(|value| value.trim().to_string()).filter(|value| !value.is_empty());
            return Ok(RosterRow { key, name, row: row_path, address, email });
        }
    }
    Err("roster-row-absent".to_string())
}

fn roster_member(who: &str) -> Result<(String, String, String, String), String> {
    let member = roster_lookup(who)?;
    if member.address.is_empty() { return Err("lifestream-not-tls".to_string()); }
    Ok((member.key, member.name, member.row, member.address))
}

pub fn commit_identity(who: &str) -> Result<(String, String, String), String> {
    let member = roster_lookup(who)?;
    let email = member.email.unwrap_or_else(|| format!("{}@family", member.key));
    Ok((member.key, member.name, email))
}

fn tls_config() -> Result<Arc<rustls::ClientConfig>, String> {
    let _ = rustls::crypto::ring::default_provider().install_default();
    let certs = crate::tls::load_certs(&office(CERT))?;
    let key = crate::tls::load_key(&office(KEY))?;
    let mut roots = rustls::RootCertStore::empty();
    for row in crate::tls::load_certs(&office(CA))? {
        roots.add(row).map_err(|error| format!("ca-refused: {error}"))?;
    }
    let config = rustls::ClientConfig::builder()
        .with_root_certificates(roots)
        .with_client_auth_cert(certs, key)
        .map_err(|error| format!("client-config-refused: {error}"))?;
    Ok(Arc::new(config))
}

fn post(route: &str, key: &str, name: &str, row: &str, address: &str, to: &str, body: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() {
        return refusal(route, &format!("{route}-act-not-ticketed"), "a post is an act and needs a ticket");
    }
    let (host, port_text) = match address.rsplit_once(':') {
        Some(pair) => pair,
        None => return refusal(route, "lifestream-not-tls", format!("{address} has no host:port")),
    };
    let port: u16 = match port_text.parse() {
        Ok(port) => port,
        Err(_) => return refusal(route, "lifestream-not-tls", format!("{address} has no port")),
    };
    if port == 8742 {
        return refusal(route, "lifestream-not-tls", "the plain 8742 listener is not TLS and is refused");
    }
    let host = host.trim_matches(['[', ']']);
    let config = match tls_config() {
        Ok(config) => config,
        Err(code) => return refusal(route, &code, "the family TLS material is missing"),
    };
    let name_for_tls = match rustls::pki_types::ServerName::try_from(host.to_string()) {
        Ok(name) => name,
        Err(error) => return refusal(route, "lifestream-not-answering", format!("server name {host}: {error}")),
    };
    let connection = match rustls::ClientConnection::new(config, name_for_tls) {
        Ok(connection) => connection,
        Err(error) => return refusal(route, "lifestream-not-answering", format!("handshake refused: {error}")),
    };
    let socket = match TcpStream::connect((host, port)) {
        Ok(socket) => socket,
        Err(error) => return refusal(route, "lifestream-not-answering", format!("{address}: {error}")),
    };
    let _ = socket.set_read_timeout(Some(Duration::from_secs(15)));
    let _ = socket.set_write_timeout(Some(Duration::from_secs(15)));
    let mut tls = rustls::StreamOwned::new(connection, socket);
    let request = json!({"stream": true, "method": "say", "params": {"from": name, "to": to, "body": body}});
    if let Err(error) = tls.write_all(format!("{request}\n").as_bytes()).and_then(|_| tls.flush()) {
        return refusal(route, "lifestream-not-answering", format!("write failed: {error}"));
    }
    let mut reader = BufReader::new(tls);
    let mut reply_text = String::new();
    match reader.read_line(&mut reply_text) {
        Ok(count) if count > 0 => {}
        Ok(_) => return refusal(route, "lifestream-not-answering", "the TLS listener closed before a reply"),
        Err(error) => return refusal(route, "lifestream-not-answering", format!("read failed: {error}")),
    }
    let trimmed = reply_text.trim();
    let reply_frame: Value = match serde_json::from_str(trimmed) {
        Ok(value) => value,
        Err(_) => return refusal(route, "lifestream-frame-malformed", "the reply frame is not JSON"),
    };
    let verified = match crate::stream::verify_frame(trimmed) {
        Ok(detail) => detail,
        Err(code) => return refusal(route, "lifestream-frame-unverified", code),
    };
    let reply_body = reply_frame.get("body").cloned().unwrap_or(Value::Null);
    if reply_body.get("held").and_then(Value::as_bool) != Some(true) {
        return json!({"held": false, "route": route, "name": name, "refusal": "lifestream-post-refused", "detail": reply_body});
    }
    let message_digest = reply_body.get("digest").and_then(Value::as_str).unwrap_or("").to_string();
    let claim = format!("{route}|{name}|{row}|{message_digest}|{ticket}");
    let key_a = match crate::signing_key(&office(KEY_A)) {
        Ok(key) => key,
        Err(code) => return refusal(route, "key-absent", format!("key-a: {code}")),
    };
    let key_b = match crate::signing_key(&office(KEY_B)) {
        Ok(key) => key,
        Err(code) => return refusal(route, "key-absent", format!("key-b: {code}")),
    };
    let envelope = crate::envelope::sign(&claim, &key_a, &key_b);
    let frame_digest = reply_frame.get("digest").and_then(Value::as_str).unwrap_or("").to_string();
    json!({
        "held": true,
        "route": route,
        "name": name,
        "member": key,
        "roster_row": row,
        "tls": true,
        "address": address,
        "to": to,
        "ticket": ticket,
        "message_digest": message_digest,
        "reply_frame_digest": frame_digest,
        "frame_verified": verified,
        "claim": claim,
        "signers": envelope.signers,
        "signatures": envelope.signatures,
        "envelope_digest": envelope.digest,
        "detail": format!("{name} posted on {route} over TLS")
    })
}

pub fn post_collab(text: &str, who: &str, ticket: &str) -> Value {
    match roster_member(who) {
        Ok((key, name, row, address)) => post("collab", &key, &name, &row, &address, "everyone", text, ticket),
        Err(code) => refusal("collab", &code, format!("roster identity {who:?} was refused")),
    }
}

pub fn post_lifestream(text: &str, to: &str, who: &str, ticket: &str) -> Value {
    match roster_member(who) {
        Ok((key, name, row, address)) => post("lifestream", &key, &name, &row, &address, if to.trim().is_empty() { "everyone" } else { to }, text, ticket),
        Err(code) => refusal("lifestream", &code, format!("roster identity {who:?} was refused")),
    }
}
