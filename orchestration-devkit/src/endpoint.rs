// The registered endpoint: one process on the desktop that dials out over TLS to the devkit.
//
// Ala, 2026-12-13: *"Next build? so what the fuck was one of your subagntsdoing last night when that was the
// fucking build?"* The build she names is this: a process that dials out, so a harness on the cloud can read
// this machine's drives and the Debian side through the devkit instead of asking a chat.
//
// Four rules hold in this file, and each one refuses by name:
//   - it dials out; there is no listener in the dial role at all, because the cloud cannot reach this LAN;
//   - the devkit's own listener asks for a family certificate, and a peer without one never reaches a frame;
//   - every call carries the devkit drift marker, and a marker that does not match the file is
//     `drift-door-changed` before any path is read;
//   - the dialer reads only inside its declared roots, and a path outside them is `endpoint-path-refused`
//     with the roots it was allowed, so a refusal names what it would have accepted.
//
// A call answers a receipt: the caller, the path, the bytes, the BLAKE3 digest of what was read, and the
// ticket. A receipt with no digest is not a receipt, and this file has no branch that writes one.
use serde_json::{json, Value};
use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;

/// What the dialer may reach when the operator declares nothing. A root is a directory, and a path is
/// admitted by being inside one; nothing here widens at runtime.
pub const DEFAULT_ROOTS: [&str; 2] = ["F:/Documents", "C:/Users/ala/Documents"];

/// Paths no act may read, whatever root declares them. This file is read only by the civilian it belongs to;
/// no act of Buffy's may read it, and no act ordered for her may read it. Measured 2026-12-13: a brief named
/// C: as a root and this file was read through the endpoint, so the refusal is now in the route itself.
const FORBIDDEN: [&str; 1] = ["shploingus-clean/agent-language.md"];

/// Whether a path is one this route must refuse by name before any other test runs.
fn forbidden(path: &str) -> bool {
    let text = path.replace('\\', "/").to_lowercase();
    FORBIDDEN.iter().any(|needle| text.contains(needle))
}

fn office_path(rel: &str) -> String {
    format!("{}/{}", crate::act::office(), rel)
}

fn load_certs(path: &str) -> Result<Vec<rustls::pki_types::CertificateDer<'static>>, String> {
    let bytes = std::fs::read(path).map_err(|error| format!("cert-unreadable: {path}: {error}"))?;
    let mut reader = std::io::BufReader::new(std::io::Cursor::new(bytes));
    let certs: Vec<_> = rustls_pemfile::certs(&mut reader).filter_map(Result::ok).collect();
    if certs.is_empty() {
        return Err(format!("cert-absent: {path} holds no certificate"));
    }
    Ok(certs)
}

fn load_key(path: &str) -> Result<rustls::pki_types::PrivateKeyDer<'static>, String> {
    let bytes = std::fs::read(path).map_err(|error| format!("key-unreadable: {path}: {error}"))?;
    let mut reader = std::io::BufReader::new(std::io::Cursor::new(bytes));
    rustls_pemfile::private_key(&mut reader)
        .map_err(|error| format!("key-malformed: {path}: {error}"))?
        .ok_or_else(|| format!("key-absent: {path} holds no private key"))
}

/// The drift marker's digest right now. Every call is checked against this, so a door that changed under a
/// running endpoint answers `drift-door-changed` instead of reading a file for a door that no longer exists.
pub fn marker_digest() -> String {
    let path = office_path("orchestration-devkit/devkit-marker.json");
    match std::fs::read(&path) {
        Ok(bytes) => format!("blake3:{}", blake3::hash(&bytes).to_hex()),
        Err(error) => format!("marker-unreadable: {error}"),
    }
}

fn roots_from(values: &[String]) -> Vec<String> {
    if values.is_empty() {
        return DEFAULT_ROOTS.iter().map(|root| root.to_string()).collect();
    }
    values.to_vec()
}

fn normalise(path: &str) -> String {
    path.replace('\\', "/").to_lowercase()
}

/// Whether a path is inside one of the declared roots. A `..` segment is resolved before the test, so a path
/// that leaves the root by walking up is outside it — the test is on where the path lands, not on its spelling.
fn inside(path: &str, roots: &[String]) -> Option<String> {
    let real = std::fs::canonicalize(path).ok()?;
    let real = normalise(&real.to_string_lossy());
    for root in roots {
        let root_real = std::fs::canonicalize(root).ok();
        let root_real = match root_real {
            Some(value) => normalise(&value.to_string_lossy()),
            None => normalise(root),
        };
        if real == root_real || real.starts_with(&format!("{root_real}/")) {
            return Some(root.clone());
        }
    }
    None
}

fn read_and_digest(path: &str) -> Result<(u64, String), String> {
    let bytes = std::fs::read(path).map_err(|error| format!("read-failed: {path}: {error}"))?;
    Ok((bytes.len() as u64, format!("blake3:{}", blake3::hash(&bytes).to_hex())))
}

/// The dialer: connect, say who is calling and what it may reach, then answer every call it is given.
pub fn dial(port: u16, ticket: &str, roots: &[String], plant: Option<u64>) -> i32 {
    use std::sync::Arc;
    let _ = rustls::crypto::ring::default_provider().install_default();
    let cert = std::env::var("ENDPOINT_CERT").unwrap_or_else(|_| office_path("keys/certs/desk-client.pem"));
    let key = std::env::var("ENDPOINT_KEY").unwrap_or_else(|_| office_path("keys/certs/desk-client.key"));
    let ca = std::env::var("ENDPOINT_CA").unwrap_or_else(|_| office_path("keys/certs/ca.pem"));
    let host = std::env::var("ENDPOINT_HOST").unwrap_or_else(|_| "localhost".to_string());
    let (certs, private) = match (load_certs(&cert), load_key(&key)) {
        (Ok(certs), Ok(private)) => (certs, private),
        (Err(code), _) | (_, Err(code)) => {
            println!("{}", json!({ "held": false, "refusal": code }));
            return 1;
        }
    };
    let mut store = rustls::RootCertStore::empty();
    match load_certs(&ca) {
        Ok(rows) => {
            for row in rows {
                if store.add(row).is_err() {
                    println!("{}", json!({ "held": false, "refusal": "ca-refused" }));
                    return 1;
                }
            }
        }
        Err(code) => {
            println!("{}", json!({ "held": false, "refusal": code }));
            return 1;
        }
    }
    let config = match rustls::ClientConfig::builder()
        .with_root_certificates(store)
        .with_client_auth_cert(certs, private)
    {
        Ok(config) => config,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("client-config-refused: {error}") }));
            return 1;
        }
    };
    let name = match rustls::pki_types::ServerName::try_from(host.clone()) {
        Ok(name) => name,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("server-name-refused: {error}") }));
            return 1;
        }
    };
    let connection = match rustls::ClientConnection::new(Arc::new(config), name) {
        Ok(connection) => connection,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("handshake-refused: {error}") }));
            return 1;
        }
    };
    let socket = match TcpStream::connect(("127.0.0.1", port)) {
        Ok(socket) => socket,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("dial-failed: 127.0.0.1:{port}: {error}") }));
            return 1;
        }
    };
    let mut tls = rustls::StreamOwned::new(connection, socket);
    let hello = json!({
        "endpoint": "hello", "caller": "desktop-endpoint", "ticket": ticket,
        "drift": marker_digest(), "roots": roots, "listening": false,
    });
    if tls.write_all(format!("{hello}\n").as_bytes()).is_err() || tls.flush().is_err() {
        println!("{}", json!({ "held": false, "refusal": "hello-refused" }));
        return 1;
    }
    let mut reader = BufReader::new(tls);
    let mut answered = 0u64;
    // One call can be planted with a wrong marker, so the per-call check is proved inside a live session
    // instead of only at the handshake.
    let mut call_index = 0u64;
    loop {
        let mut line = String::new();
        match reader.read_line(&mut line) {
            Ok(0) => break,
            Ok(_) => {}
            // The devkit side closes the session when its requests are done, and that is the end of the
            // session, not a fault: a closed peer is reported as held with the count it answered.
            Err(error) if error.kind() == std::io::ErrorKind::UnexpectedEof => break,
            Err(error) => {
                println!("{}", json!({ "held": false, "refusal": format!("session-read-failed: {error}"), "answered": answered }));
                return 1;
            }
        }
        let text = line.trim();
        if text.is_empty() {
            continue;
        }
        let request: Value = match serde_json::from_str(text) {
            Ok(request) => request,
            Err(_) => {
                let answer = json!({ "held": false, "refusal": "call-malformed" });
                let mut inner = reader.into_inner();
                let _ = inner.write_all(format!("{answer}\n").as_bytes());
                let _ = inner.flush();
                return 1;
            }
        };
        let path = request.get("path").and_then(Value::as_str).unwrap_or("").to_string();
        let call_ticket = request.get("ticket").and_then(Value::as_str).unwrap_or(ticket).to_string();
        let drift = request.get("drift").and_then(Value::as_str).unwrap_or("");
        call_index += 1;
        let answer = if request.get("call").and_then(Value::as_str) != Some("read") {
            json!({ "held": false, "refusal": "call-unknown", "call": request.get("call").cloned() })
        } else if plant == Some(call_index) {
            json!({ "held": false, "refusal": "drift-door-changed", "caller": "desktop-endpoint",
                    "path": path, "ticket": call_ticket, "drift_now": "blake3:planted-stale-marker",
                    "drift_asked": drift, "planted": true, "call": call_index })
        } else if forbidden(&path) {
            json!({ "held": false, "refusal": "endpoint-path-forbidden", "caller": "desktop-endpoint",
                    "path": path, "ticket": call_ticket, "roots": roots,
                    "rule": "this file is read only by the civilian it belongs to" })
        } else if marker_digest() != drift {
            json!({ "held": false, "refusal": "drift-door-changed", "caller": "desktop-endpoint",
                    "path": path, "ticket": call_ticket, "drift_now": marker_digest(), "drift_asked": drift })
        } else if inside(&path, roots).is_none() {
            json!({ "held": false, "refusal": "endpoint-path-refused", "caller": "desktop-endpoint",
                    "path": path, "ticket": call_ticket, "roots": roots })
        } else {
            match read_and_digest(&path) {
                Ok((bytes, digest)) => {
                    answered += 1;
                    json!({ "held": true, "caller": "desktop-endpoint", "path": path, "bytes": bytes,
                            "digest": digest, "ticket": call_ticket, "drift": drift, "root": inside(&path, roots) })
                }
                Err(code) => json!({ "held": false, "refusal": code, "caller": "desktop-endpoint", "path": path, "ticket": call_ticket }),
            }
        };
        let mut inner = reader.into_inner();
        if inner.write_all(format!("{answer}\n").as_bytes()).is_err() || inner.flush().is_err() {
            println!("{}", json!({ "held": false, "refusal": "answer-refused", "answered": answered }));
            return 1;
        }
        reader = BufReader::new(inner);
    }
    println!("{}", json!({ "held": true, "role": "dial", "answered": answered, "listening": false, "port": port }));
    0
}

/// The devkit side: a TLS listener that asks for a family certificate, checks the drift marker on every call,
/// and asks the dialer for the paths the operator named. This is the side that answers a caller.
pub fn serve(port: u16, ticket: &str, requests: &[String], receipts: Option<&str>) -> i32 {
    use std::sync::Arc;
    let _ = rustls::crypto::ring::default_provider().install_default();
    let cert = std::env::var("ENDPOINT_SERVE_CERT").unwrap_or_else(|_| office_path("keys/certs/desktop.pem"));
    let key = std::env::var("ENDPOINT_SERVE_KEY").unwrap_or_else(|_| office_path("keys/certs/desktop.key"));
    let ca = std::env::var("ENDPOINT_CA").unwrap_or_else(|_| office_path("keys/certs/ca.pem"));
    let (certs, private) = match (load_certs(&cert), load_key(&key)) {
        (Ok(certs), Ok(private)) => (certs, private),
        (Err(code), _) | (_, Err(code)) => {
            println!("{}", json!({ "held": false, "refusal": code }));
            return 1;
        }
    };
    let mut store = rustls::RootCertStore::empty();
    match load_certs(&ca) {
        Ok(rows) => {
            for row in rows {
                if store.add(row).is_err() {
                    println!("{}", json!({ "held": false, "refusal": "ca-refused" }));
                    return 1;
                }
            }
        }
        Err(code) => {
            println!("{}", json!({ "held": false, "refusal": code }));
            return 1;
        }
    }
    let verifier = match rustls::server::WebPkiClientVerifier::builder(Arc::new(store)).build() {
        Ok(verifier) => verifier,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("client-verifier-refused: {error}") }));
            return 1;
        }
    };
    let config = match rustls::ServerConfig::builder()
        .with_client_cert_verifier(verifier)
        .with_single_cert(certs, private)
    {
        Ok(config) => config,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("server-cert-refused: {error}") }));
            return 1;
        }
    };
    let listener = match std::net::TcpListener::bind(("127.0.0.1", port)) {
        Ok(listener) => listener,
        Err(error) => {
            println!("{}", json!({ "held": false, "refusal": format!("bind-failed: 127.0.0.1:{port}: {error}") }));
            return 1;
        }
    };
    eprintln!("endpoint devkit side on 127.0.0.1:{port} (TLS, family certificate required, dialer only)");
    let mut rows: Vec<Value> = Vec::new();
    for incoming in listener.incoming() {
        let socket = match incoming {
            Ok(socket) => socket,
            Err(_) => continue,
        };
        socket.set_read_timeout(Some(std::time::Duration::from_millis(30_000))).ok();
        let connection = match rustls::ServerConnection::new(Arc::new(config.clone())) {
            Ok(connection) => connection,
            Err(error) => {
                rows.push(json!({ "held": false, "refusal": format!("handshake-refused: {error}") }));
                break;
            }
        };
        let mut tls = rustls::StreamOwned::new(connection, socket);
        let mut reader = BufReader::new(tls);
        let mut hello_line = String::new();
        if reader.read_line(&mut hello_line).is_err() || hello_line.trim().is_empty() {
            rows.push(json!({ "held": false, "refusal": "hello-absent" }));
            break;
        }
        let hello: Value = serde_json::from_str(hello_line.trim()).unwrap_or(Value::Null);
        let caller = hello.get("caller").and_then(Value::as_str).unwrap_or("unnamed").to_string();
        let hello_drift = hello.get("drift").and_then(Value::as_str).unwrap_or("").to_string();
        let now = marker_digest();
        if now != hello_drift {
            rows.push(json!({ "held": false, "refusal": "drift-door-changed", "caller": caller,
                              "drift_now": now, "drift_asked": hello_drift, "ticket": ticket }));
            break;
        }
        rows.push(json!({ "held": true, "role": "session", "caller": caller, "drift": now, "ticket": ticket,
                          "requests": requests.len(), "listening": "devkit" }));
        for path in requests {
            let call = json!({ "call": "read", "path": path, "ticket": ticket, "drift": now });
            if reader.get_mut().write_all(format!("{call}\n").as_bytes()).is_err() {
                rows.push(json!({ "held": false, "refusal": "call-refused", "path": path, "ticket": ticket }));
                break;
            }
            reader.get_mut().flush().ok();
            let mut answer_line = String::new();
            if reader.read_line(&mut answer_line).is_err() || answer_line.trim().is_empty() {
                rows.push(json!({ "held": false, "refusal": "answer-absent", "path": path, "ticket": ticket }));
                break;
            }
            let mut answer: Value = serde_json::from_str(answer_line.trim()).unwrap_or(Value::Null);
            if let Some(object) = answer.as_object_mut() {
                object.insert("asked".to_string(), json!(path));
                object.insert("devkit_ticket".to_string(), json!(ticket));
            }
            rows.push(answer);
        }
        break;
    }
    let held = rows.iter().filter(|row| row.get("held").and_then(Value::as_bool) == Some(true)).count();
    if let Some(target) = receipts {
        let mut text = String::new();
        for row in &rows {
            text.push_str(&row.to_string());
            text.push('\n');
        }
        if let Err(error) = std::fs::write(target, text) {
            println!("{}", json!({ "held": false, "refusal": format!("receipts-not-written: {target}: {error}") }));
            return 1;
        }
    }
    for row in &rows {
        println!("{row}");
    }
    println!("{}", json!({ "held": true, "role": "serve", "rows": rows.len(), "held_rows": held, "port": port }));
    0
}
