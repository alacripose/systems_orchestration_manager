//! TLS transport helpers using only family certificates. No public CA, no third-party host.
use std::io::{BufReader, Cursor, Read, Write};
use std::net::TcpStream;
use std::sync::Arc;
use std::time::Duration;

use rustls::pki_types::{CertificateDer, PrivateKeyDer, ServerName};

fn load_certs(path: &str) -> Result<Vec<CertificateDer<'static>>, String> {
    let bytes = std::fs::read(path).map_err(|e| format!("cert-unreadable: {path}: {e}"))?;
    let mut reader = BufReader::new(Cursor::new(bytes));
    let certs: Vec<_> = rustls_pemfile::certs(&mut reader).filter_map(Result::ok).collect();
    if certs.is_empty() { return Err(format!("cert-absent: {path}")); }
    Ok(certs)
}

fn load_key(path: &str) -> Result<PrivateKeyDer<'static>, String> {
    let bytes = std::fs::read(path).map_err(|e| format!("key-unreadable: {path}: {e}"))?;
    let mut reader = BufReader::new(Cursor::new(bytes));
    rustls_pemfile::private_key(&mut reader)
        .map_err(|e| format!("key-malformed: {path}: {e}"))?
        .ok_or_else(|| format!("key-absent: {path}"))
}

fn roots_from(ca: &str) -> Result<rustls::RootCertStore, String> {
    let mut roots = rustls::RootCertStore::empty();
    for cert in load_certs(ca)? {
        roots.add(cert).map_err(|e| format!("ca-refused: {e}"))?;
    }
    Ok(roots)
}

pub fn server_config(cert: &str, key: &str, ca: &str) -> Result<Arc<rustls::ServerConfig>, String> {
    let _ = rustls::crypto::ring::default_provider().install_default();
    let roots = Arc::new(roots_from(ca)?);
    let verifier = rustls::server::WebPkiClientVerifier::builder(roots)
        .build().map_err(|e| format!("client-verifier-refused: {e}"))?;
    let config = rustls::ServerConfig::builder()
        .with_client_cert_verifier(verifier)
        .with_single_cert(load_certs(cert)?, load_key(key)?)
        .map_err(|e| format!("server-cert-refused: {e}"))?;
    Ok(Arc::new(config))
}

pub fn client_config(ca: &str, client_cert: &str, client_key: &str) -> Result<Arc<rustls::ClientConfig>, String> {
    let _ = rustls::crypto::ring::default_provider().install_default();
    let config = rustls::ClientConfig::builder()
        .with_root_certificates(roots_from(ca)?)
        .with_client_auth_cert(load_certs(client_cert)?, load_key(client_key)?)
        .map_err(|e| format!("client-cert-refused: {e}"))?;
    Ok(Arc::new(config))
}

pub struct HttpResponse { pub status: u16, pub body: String }

/// One HTTPS request with the family CA and a family client certificate.
pub fn https_request(
    base_url: &str, method: &str, path: &str, body: &str,
    ca: &str, client_cert: &str, client_key: &str,
) -> Result<HttpResponse, String> {
    let rest = base_url.strip_prefix("https://").ok_or("url-not-family-https")?;
    let (host, port_text) = rest.split_once(':').ok_or("url-port-absent")?;
    let host = host.trim_end_matches('/');
    let port: u16 = port_text.parse().map_err(|_| "url-port-malformed".to_string())?;
    let config = client_config(ca, client_cert, client_key)?;
    let name = ServerName::try_from(host.to_string()).map_err(|_| "tls-server-name-refused".to_string())?;
    let connection = rustls::ClientConnection::new(config, name)
        .map_err(|e| format!("tls-client-refused: {e}"))?;
    let tcp = TcpStream::connect((host, port)).map_err(|e| format!("tls-connect-failed: {host}:{port}: {e}"))?;
    let _ = tcp.set_read_timeout(Some(Duration::from_secs(20)));
    let _ = tcp.set_write_timeout(Some(Duration::from_secs(20)));
    let mut tls = rustls::StreamOwned::new(connection, tcp);
    let request = format!(
        "{method} {path} HTTP/1.1\r\nHost: {host}:{port}\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: {}\r\n\r\n{body}",
        body.len()
    );
    tls.write_all(request.as_bytes()).and_then(|_| tls.flush())
        .map_err(|e| format!("tls-write-failed: {e}"))?;
    let mut raw = Vec::new();
    tls.read_to_end(&mut raw).map_err(|e| format!("tls-read-failed: {e}"))?;
    let text = String::from_utf8_lossy(&raw).to_string();
    let (head, body_text) = text.split_once("\r\n\r\n").ok_or("http-response-malformed")?;
    let status = head.lines().next().and_then(|line| line.split_whitespace().nth(1))
        .and_then(|value| value.parse().ok()).ok_or("http-status-malformed")?;
    Ok(HttpResponse { status, body: body_text.to_string() })
}
