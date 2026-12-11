//! usage: mcp-project-write <address> <target> <payload-file> <out-dir> <key-a> <key-b> <agents-file> <ticket-base>

use ed25519_dalek::{Signer, SigningKey};
use serde_json::json;
use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;
use std::path::{Path, PathBuf};

fn escape(text: &str) -> String {
    let mut out = String::with_capacity(text.len() + 8);
    for character in text.chars() {
        match character {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            other if (other as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", other as u32)),
            other => out.push(other),
        }
    }
    out
}

fn body_of(frame: &str) -> String {
    let start = match frame.find("\"body\":") {
        Some(index) => index + "\"body\":".len(),
        None => return frame.to_string(),
    };
    let rest = &frame[start..];
    let end = rest.find(",\"signers\":").unwrap_or(rest.len());
    rest[..end].trim().to_string()
}

fn hex(bytes: &[u8]) -> String {
    let mut out = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        out.push_str(&format!("{byte:02x}"));
    }
    out
}

fn seed(path: &str) -> Result<SigningKey, String> {
    let text = fs::read_to_string(path).map_err(|error| format!("key-unreadable: {path}: {error}"))?;
    let text = text.trim().to_string();
    if text.len() != 64 {
        return Err(format!("key-malformed: {path} holds {} characters, not 64 hex", text.len()));
    }
    let mut bytes = [0u8; 32];
    for index in 0..32 {
        let pair = &text[index * 2..index * 2 + 2];
        bytes[index] = u8::from_str_radix(pair, 16).map_err(|_| format!("key-malformed: {path} at {pair}"))?;
    }
    Ok(SigningKey::from_bytes(&bytes))
}

fn claim_path(path: &str) -> PathBuf {
    let given = PathBuf::from(path);
    let canonical = |value: &Path| match fs::canonicalize(value) {
        Ok(real) => PathBuf::from(real.to_string_lossy().trim_start_matches(r"\\?\").to_string()),
        Err(_) => value.to_path_buf(),
    };
    if given.exists() {
        return canonical(&given);
    }
    match (given.parent(), given.file_name()) {
        (Some(parent), Some(name)) => canonical(parent).join(name),
        _ => given,
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 9 {
        eprintln!("usage: mcp-project-write <address> <target> <payload-file> <out-dir> <key-a> <key-b> <agents-file> <ticket-base>");
        std::process::exit(2);
    }
    let address = &args[1];
    let target = &args[2];
    let out_dir = &args[4];
    let agents_file = &args[7];
    let base = &args[8];

    let payload = match fs::read_to_string(&args[3]) {
        Ok(text) => text,
        Err(error) => {
            eprintln!("payload-unreadable: {error}");
            std::process::exit(2);
        }
    };
    let key_a = match seed(&args[5]) {
        Ok(key) => key,
        Err(refusal) => {
            eprintln!("{refusal}");
            std::process::exit(2);
        }
    };
    let key_b = match seed(&args[6]) {
        Ok(key) => key,
        Err(refusal) => {
            eprintln!("{refusal}");
            std::process::exit(2);
        }
    };

    let register = match fs::read(agents_file) {
        Ok(bytes) => bytes,
        Err(error) => {
            eprintln!("agents-unreadable: {agents_file}: {error}");
            std::process::exit(2);
        }
    };
    let digest = format!("blake3:{}", blake3::hash(&register).to_hex());
    let ticket = match base.rsplit_once('@') {
        Some((head, project)) => format!("{head} agents={digest}@{project}"),
        None => format!("{base} agents={digest}"),
    };

    fs::create_dir_all(out_dir).ok();

    let claim = format!(
        "write|{}|blake3:{}|{}",
        claim_path(target).display(),
        blake3::hash(payload.as_bytes()).to_hex(),
        ticket
    );
    let envelope = json!({
        "claim": claim,
        "digest": hex(blake3::hash(claim.as_bytes()).as_bytes()),
        "signers": [hex(key_a.verifying_key().as_bytes()), hex(key_b.verifying_key().as_bytes())],
        "signatures": [
            hex(&key_a.sign(claim.as_bytes()).to_bytes()),
            hex(&key_b.sign(claim.as_bytes()).to_bytes()),
        ],
    })
    .to_string();

    println!("target: {target}");
    println!("  digest: {digest}");
    println!("  ticket: {ticket}");
    println!("  claim:  {claim}");

    let stream = match TcpStream::connect(address) {
        Ok(stream) => stream,
        Err(error) => {
            eprintln!("connect-failed {address}: {error}");
            std::process::exit(2);
        }
    };
    let mut writer = match stream.try_clone() {
        Ok(writer) => writer,
        Err(error) => {
            eprintln!("connect-failed {address}: {error}");
            std::process::exit(2);
        }
    };
    let mut reader = BufReader::new(stream);

    let params = format!(
        "{{\"path\":\"{}\",\"content\":\"{}\",\"ticket\":\"{}\",\"proof\":\"{}\"}}",
        escape(target),
        escape(&payload),
        escape(&ticket),
        escape(&envelope)
    );
    let request = format!("{{\"stream\":true,\"method\":\"write_file\",\"params\":{params}}}");
    if let Err(error) = writer.write_all(format!("{request}\n").as_bytes()) {
        eprintln!("send-failed: {error}");
        std::process::exit(1);
    }
    writer.flush().ok();

    let mut reply = String::new();
    if let Err(error) = reader.read_line(&mut reply) {
        eprintln!("reply-failed: {error}");
        std::process::exit(1);
    }
    if reply.trim().is_empty() {
        eprintln!("reply-absent: the door closed the connection");
        std::process::exit(1);
    }
    let frame = reply.trim_end().to_string();
    let path = format!("{out_dir}/frame.json");
    fs::write(&path, format!("{frame}\n")).ok();

    let reply_body = body_of(&frame);
    println!("  reply:  {reply_body}");

    if frame.contains("\"held\":true") {
        println!("held");
    } else {
        println!("refused: {reply_body}");
        std::process::exit(1);
    }
}
