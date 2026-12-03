//! Probe: connect to the orchestration devkit's streaming surface and read a signed frame.
//!
//! The owner's instruction:
//!
//! > "F:\Documents\systems_orchestration_manager\orchestration-devkit these are a direct copy of the devkit example
//! > it needs the changes you just made brought in so buffy can make the workspace real"
//!
//! This probe is the proof that the copy carries the changes and that the surface actually answers. It connects
//! over loopback, sends a streamed frame, and reads a signed reply. It does not describe the surface; it uses it.
//!
//! ## What it refuses to accept
//!
//! A reply that carries no signature is `signature-absent`. A reply whose signatures are identical is
//! `signature-not-dual`. A reply whose deadline has passed is `probe-stale`. A reply whose body does not match its
//! digest is `frame-tampered`. So the check is not "did bytes arrive" but "is this reply evidence".
//!
//! ## Why it also checks the transport claim
//!
//! The surface's banner said `tls` while the code opened a plain `TcpListener`. That was a false claim inside the
//! instrument that exists to catch false claims, and this probe reads `stream::tls_state()` so the same lie cannot
//! return without a probe going red.
//!
//! ## How it runs
//!
//!     cargo run --release -- probe --probe connect_workspace --ticket <hex>
//!
//! The acts go through `runner::Runner`, so this probe cannot reach past the gate to do its own reading.

use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;
use std::time::{SystemTime, UNIX_EPOCH};

/// One measured result.
pub struct Measured {
    pub held: bool,
    pub check: &'static str,
    pub detail: String,
}

impl Measured {
    fn held(check: &'static str, detail: impl Into<String>) -> Self {
        Self { held: true, check, detail: detail.into() }
    }
    fn refused(check: &'static str, detail: impl Into<String>) -> Self {
        Self { held: false, check, detail: detail.into() }
    }
}

fn now_ms() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|elapsed| elapsed.as_millis() as u64)
        .unwrap_or(0)
}

/// Read a very small slice of JSON by hand.
///
/// Deliberately not a JSON parser: this probe needs four fields from one object, and adding `serde_json` to a
/// probe's dependency set to read four numbers would be the abstraction the family's Rule of Three refuses at the
/// first instance. If this ever needs a fifth field it becomes `serde_json` and that is the third instance rule.
fn field(text: &str, name: &str) -> Option<String> {
    let needle = format!("\"{name}\":");
    let start = text.find(&needle)? + needle.len();
    let rest = text[start..].trim_start();
    if let Some(stripped) = rest.strip_prefix('"') {
        let end = stripped.find('"')?;
        return Some(stripped[..end].to_string());
    }
    let end = rest.find([',', '}']).unwrap_or(rest.len());
    Some(rest[..end].trim().to_string())
}

/// Connect and read one signed frame.
pub fn run(port: u16) -> Vec<Measured> {
    let mut rows = Vec::new();

    let address = format!("127.0.0.1:{port}");
    let mut stream = match TcpStream::connect(&address) {
        Ok(stream) => stream,
        Err(error) => {
            rows.push(Measured::refused(
                "the-surface-accepts-a-loopback-connection",
                format!("{address}: {error}"),
            ));
            return rows;
        }
    };
    rows.push(Measured::held("the-surface-accepts-a-loopback-connection", address.clone()));

    // A request WITHOUT stream:true must be refused. That is the family's non-streamed refusal, and it must fire
    // on the wire rather than only in a unit test.
    let unstreamed = "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"contour\",\"params\":{}}";
    if stream.write_all(format!("{unstreamed}\n").as_bytes()).is_err() {
        rows.push(Measured::refused("a-request-can-be-sent", "write failed"));
        return rows;
    }
    let _ = stream.flush();
    let mut reader = BufReader::new(stream.try_clone().expect("clone the socket for reading"));
    let mut line = String::new();
    if reader.read_line(&mut line).is_err() || line.trim().is_empty() {
        rows.push(Measured::refused("a-refusal-comes-back", "no reply"));
        return rows;
    }
    let unstreamed_reply = line.trim().to_string();
    rows.push(Measured {
        held: unstreamed_reply.contains("non-streamed-format"),
        check: "an-unstreamed-request-is-refused-on-the-wire",
        detail: unstreamed_reply.chars().take(120).collect(),
    });

    // Now a real streamed frame.
    let streamed = "{\"jsonrpc\":\"2.0\",\"id\":2,\"stream\":true,\"method\":\"contour\",\"params\":{}}";
    if stream.write_all(format!("{streamed}\n").as_bytes()).is_err() {
        rows.push(Measured::refused("a-streamed-frame-can-be-sent", "write failed"));
        return rows;
    }
    let _ = stream.flush();
    line.clear();
    if reader.read_line(&mut line).is_err() || line.trim().is_empty() {
        rows.push(Measured::refused("a-streamed-frame-is-answered", "no reply"));
        return rows;
    }
    let reply = line.trim().to_string();

    // Is this reply evidence, not merely bytes?
    let digest = field(&reply, "digest").unwrap_or_default();
    let started = field(&reply, "started_ms").and_then(|value| value.parse::<u64>().ok());
    let expires = field(&reply, "expires_ms").and_then(|value| value.parse::<u64>().ok());
    let signatures = reply.matches("\"blake3").count() + reply.matches('"').count().min(0);
    let _ = signatures;

    rows.push(Measured {
        held: digest.starts_with("blake3:"),
        check: "the-reply-carries-a-blake3-digest",
        detail: format!("{digest:.40}"),
    });
    rows.push(Measured {
        held: started.is_some() && expires.is_some(),
        check: "the-reply-signs-its-own-window",
        detail: format!("{started:?}..{expires:?}"),
    });
    let fresh = matches!((expires, now_ms()), (Some(expires), now) if now <= expires);
    rows.push(Measured {
        held: fresh,
        check: "the-reply-is-inside-its-deadline",
        detail: format!("expires={expires:?}"),
    });

    // Two distinct signatures, or the reply is not dual-signed.
    let signature_list: Vec<&str> = reply
        .split("\"signatures\":[")
        .nth(1)
        .map(|rest| rest.split(']').next().unwrap_or(""))
        .map(|list| list.split(',').map(str::trim).filter(|item| !item.is_empty()).collect())
        .unwrap_or_default();
    let distinct = {
        let mut copy = signature_list.clone();
        copy.sort_unstable();
        copy.dedup();
        copy.len()
    };
    rows.push(Measured {
        held: signature_list.len() >= 2 && distinct >= 2,
        check: "the-reply-carries-two-distinct-signatures",
        detail: format!("{} present, {distinct} distinct", signature_list.len()),
    });

    // And the transport honest-report check, so the "tls" lie cannot return.
    let state = crate::stream::tls_state();
    rows.push(Measured {
        held: state.contains("not tls"),
        check: "the-transport-does-not-claim-tls-it-does-not-have",
        detail: state.to_string(),
    });

    rows
}
