//! HTTPS listener over family TLS, requiring a family client certificate.
use std::io::{Read, Write};
use std::net::TcpListener;
use std::sync::Arc;
use std::time::Duration;

use crate::{api, transport, App};

fn find_header_end(buf: &[u8]) -> Option<usize> {
    buf.windows(4).position(|window| window == b"\r\n\r\n").map(|index| index + 4)
}

fn read_http<T: Read + Write>(io: &mut T) -> Option<(String, String, String)> {
    let mut buf: Vec<u8> = Vec::new();
    let mut chunk = [0u8; 4096];
    let header_end = loop {
        if let Some(end) = find_header_end(&buf) { break end; }
        if buf.len() > 65_536 { return None; }
        match io.read(&mut chunk) {
            Ok(0) => return None,
            Ok(count) => buf.extend_from_slice(&chunk[..count]),
            Err(_) => return None,
        }
    };
    let head = String::from_utf8_lossy(&buf[..header_end]).to_string();
    let content_length = head.lines().find_map(|line| {
        let lower = line.to_ascii_lowercase();
        lower.strip_prefix("content-length:").and_then(|v| v.trim().parse::<usize>().ok())
    }).unwrap_or(0);
    if content_length > 1_048_576 { return None; }
    while buf.len() < header_end + content_length {
        match io.read(&mut chunk) {
            Ok(0) => break,
            Ok(count) => buf.extend_from_slice(&chunk[..count]),
            Err(_) => return None,
        }
    }
    let body_end = (header_end + content_length).min(buf.len());
    let body = String::from_utf8_lossy(&buf[header_end..body_end]).to_string();
    let mut parts = head.lines().next().unwrap_or("").split_whitespace();
    let method = parts.next().unwrap_or("GET").to_string();
    let target = parts.next().unwrap_or("/").to_string();
    Some((method, target, body))
}

fn handle_io<T: Read + Write>(io: &mut T, app: &Arc<App>) {
    let Some((method, target, body)) = read_http(io) else { return };
    let (status, ctype, resp) = api::dispatch(app, &method, &target, &body);
    let reason = match status { 200 => "OK", 400 => "Bad Request", 404 => "Not Found", _ => "Error" };
    let response = format!(
        "HTTP/1.1 {status} {reason}\r\nContent-Type: {ctype}\r\nContent-Length: {}\r\nConnection: close\r\nCache-Control: no-store\r\n\r\n{resp}",
        resp.as_bytes().len()
    );
    let _ = io.write_all(response.as_bytes());
    let _ = io.flush();
}

/// Serve the family mail routes over TLS, requiring a family client certificate.
pub fn serve(app: Arc<App>, addr: &str, port: u16, cert: &str, key: &str, ca: &str) -> Result<(), String> {
    let config = transport::server_config(cert, key, ca)?;
    let listener = TcpListener::bind((addr, port))
        .map_err(|e| format!("tls-bind-failed: {addr}:{port}: {e}"))?;
    eprintln!("family-mail TLS on https://{addr}:{port} (family cert required; routes: /pager, /api/family-mail/addresses|send|receive|list|read|notices|verify)");
    for incoming in listener.incoming() {
        let stream = match incoming { Ok(stream) => stream, Err(_) => continue };
        let _ = stream.set_read_timeout(Some(Duration::from_secs(15)));
        let _ = stream.set_write_timeout(Some(Duration::from_secs(15)));
        let config = config.clone();
        let app = app.clone();
        std::thread::spawn(move || {
            let Ok(connection) = rustls::ServerConnection::new(config) else { return };
            let mut tls = rustls::StreamOwned::new(connection, stream);
            handle_io(&mut tls, &app);
            tls.conn.send_close_notify();
            let _ = tls.flush();
        });
    }
    Ok(())
}
