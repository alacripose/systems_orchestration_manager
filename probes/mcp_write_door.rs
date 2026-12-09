//! Probe: the MCP write door, called four times over the streamed loopback surface.
//!
//! Kept as a probe because it is the only record that the door refuses **through the surface an agent uses**,
//! not through the CLI that shares the same function. The probe signs nothing and holds no key: it carries the
//! envelopes the kit signed, and lets the door judge them.
//!
//! usage: mcp-write-door-probe <address> <target> <payload> <proof-other> <proof-tampered> <proof-target> <out-dir> <ticket>
//!
//! Each reply frame is written to `<out-dir>/case-N.frame.json`, so the transcript can be verified later with
//! `devkit-example verify`.

use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;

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

/// The `body` of a reply frame, which is the tool's answer. Cut out by hand because the probe carries no JSON
/// library: the frame shape is fixed by `stream::signed_frame`.
fn body_of(frame: &str) -> String {
    let start = match frame.find("\"body\":") {
        Some(index) => index + "\"body\":".len(),
        None => return frame.to_string(),
    };
    let rest = &frame[start..];
    let end = rest.find(",\"signers\":").unwrap_or(rest.len());
    rest[..end].trim().to_string()
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 9 {
        eprintln!(
            "usage: mcp-write-door-probe <address> <target> <payload> <proof-other> <proof-tampered> <proof-target> <out-dir> <ticket>"
        );
        std::process::exit(2);
    }
    let address = &args[1];
    let target = &args[2];
    let payload = match fs::read_to_string(&args[3]) {
        Ok(text) => text,
        Err(error) => {
            eprintln!("payload-unreadable: {error}");
            std::process::exit(2);
        }
    };
    let proof_other = fs::read_to_string(&args[4]).unwrap_or_default();
    let proof_tampered = fs::read_to_string(&args[5]).unwrap_or_default();
    let proof_target = fs::read_to_string(&args[6]).unwrap_or_default();
    let out_dir = &args[7];
    let ticket = &args[8];
    fs::create_dir_all(out_dir).ok();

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

    // The four calls an agent would make. Case 1 carries no proof at all; cases 2 and 3 carry envelopes signed
    // for something other than this write; case 4 is the one claim that names this path, this digest, this ticket.
    let cases: [(&str, Option<&str>); 4] = [
        ("an unsigned write", None),
        ("another path's proof", Some(proof_other.as_str())),
        ("a tampered proof", Some(proof_tampered.as_str())),
        ("the correct proof", Some(proof_target.as_str())),
    ];

    for (index, (label, proof)) in cases.iter().enumerate() {
        let number = index + 1;
        let params = match proof {
            Some(proof) => format!(
                "{{\"path\":\"{}\",\"content\":\"{}\",\"ticket\":\"{}\",\"proof\":\"{}\"}}",
                escape(target),
                escape(&payload),
                escape(ticket),
                escape(proof)
            ),
            None => format!(
                "{{\"path\":\"{}\",\"content\":\"{}\",\"ticket\":\"{}\"}}",
                escape(target),
                escape(&payload),
                escape(ticket)
            ),
        };
        let request = format!("{{\"stream\":true,\"method\":\"write_file\",\"params\":{params}}}");
        if let Err(error) = writer.write_all(format!("{request}\n").as_bytes()) {
            eprintln!("case {number} send-failed: {error}");
            std::process::exit(1);
        }
        writer.flush().ok();

        let mut reply = String::new();
        if let Err(error) = reader.read_line(&mut reply) {
            eprintln!("case {number} reply-failed: {error}");
            std::process::exit(1);
        }
        if reply.trim().is_empty() {
            eprintln!("case {number} reply-absent: the door closed the connection");
            std::process::exit(1);
        }
        let frame = reply.trim_end().to_string();
        let path = format!("{out_dir}/case-{number}.frame.json");
        fs::write(&path, format!("{frame}\n")).ok();

        println!("case {number}: {label}");
        println!("  request: write_file path={target} ticket={ticket} proof={}", if proof.is_some() { "present" } else { "absent" });
        println!("  reply:   {}", body_of(&frame));
        println!("  frame:   {path}");
    }
}
