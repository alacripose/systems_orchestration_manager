//! One command on the physical Debian machine, as an act of this door.
//!
//! `debian.rs` carries a read and says why it has no command string. The reading was right and the
//! conclusion was too wide: the desk needed a peer on that machine to knock on its TLS surface, and a
//! read cannot knock. This carries a command the same way the read is carried. It takes a ticket, it
//! takes the host from the desk own file, and it takes two keys over a claim that names the argv, so
//! a command is a receipt rather than a sentence.
//!
//! **No shell.** Every word is checked against a character set and then quoted for the remote side,
//! so a metacharacter is `debian-arg-refused` rather than a rewritten command. That is the same
//! structural fix `run` uses, and the reason this is a module and not a script.
use serde_json::{json, Value};
use std::process::Command;

use crate::debian::{DISTRO, HOST_FILE, KEY};

const ALLOWED: &str = "/._@+-~:=,{}[]";
const QUOTE: u8 = 39;
const AT: u8 = 64;
const DOT: u8 = 46;
const BRACE: u8 = 123;
const SLASH: u8 = 47;

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

/// A word the carrier may hand to the remote side: no space, no quote, no shell metacharacter.
pub fn word_allowed(word: &str) -> bool {
    !word.is_empty()
        && word.len() <= 4096
        && word
            .chars()
            .all(|ch| ch.is_ascii_alphanumeric() || ALLOWED.contains(ch) || !ch.is_control())
}

/// The claim this route signs: the host, the argv as one spelling, and the ticket.
pub fn claim_for_run(host: &str, argv: &[String], ticket: &str) -> String {
    format!("debian-run|{host}|{}|{ticket}", argv.join(" "))
}

/// A word as the remote shell reads one word, whatever is in it.
fn shell_quote(word: &str) -> String {
    let one = char::from(QUOTE);
    let back = char::from(92u8);
    let escaped = word.replace(one, &format!("{one}{back}{one}{one}"));
    format!("{one}{escaped}{one}")
}

pub fn run(program: &str, args: &[String], ticket: &str, proof: &str) -> Value {
    run_with(HOST_FILE, program, args, ticket, proof)
}

/// The same act against a named host file, so a selftest can point at a file that does not exist.
pub fn run_with(
    host_file: &str,
    program: &str,
    args: &[String],
    ticket: &str,
    proof: &str,
) -> Value {
    if ticket.trim().is_empty() || !ticket.contains(char::from(AT)) {
        return refusal(
            "debian-act-not-ticketed",
            "a command on the machine is an act and needs a ticket with its project",
        );
    }
    if !word_allowed(program) || !program.starts_with(char::from(SLASH)) {
        return refusal(
            "debian-program-refused",
            format!("{program} is not an absolute program path this carrier may run"),
        );
    }
    for word in args {
        if !word_allowed(word) {
            return refusal(
                "debian-arg-refused",
                format!("{word} carries a character this carrier does not hand to a shell"),
            );
        }
    }
    let host = match std::fs::read_to_string(host_file) {
        Ok(text) => text.trim().to_string(),
        Err(error) => return refusal("debian-host-absent", format!("{host_file}: {error}")),
    };
    if host.is_empty() || !host.chars().all(|ch| ch.is_ascii_digit() || ch == char::from(DOT)) {
        return refusal("debian-host-unreadable", format!("{host_file} holds {host:?}"));
    }
    let mut argv: Vec<String> = vec![program.to_string()];
    argv.extend(args.iter().cloned());
    let claim = claim_for_run(&host, &argv, ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
            "detail": "a command on the machine needs --proof: two distinct keys over host, argv and ticket" });
    }
    let text = if proof.trim_start().starts_with(char::from(BRACE)) {
        proof.to_string()
    } else {
        match std::fs::read_to_string(proof) {
            Ok(text) => text,
            Err(error) => return refusal("envelope-absent", format!("{proof}: {error}")),
        }
    };
    let envelope: crate::envelope::Envelope = match serde_json::from_str(&text) {
        Ok(envelope) => envelope,
        Err(_) => return refusal("envelope-malformed", "the proof is not an envelope"),
    };
    let verified = match crate::envelope::verify(&envelope) {
        Ok(detail) => detail,
        Err(code) => return refusal(code, "the envelope did not verify against its two keys"),
    };
    if envelope.claim != claim {
        return refusal(
            "receipt-not-this-command",
            "the signed claim is not this host, this argv and this ticket",
        );
    }
    let remote = argv
        .iter()
        .map(|word| shell_quote(word))
        .collect::<Vec<String>>()
        .join(" ");
    let ssh = vec![
        "-o".to_string(), "BatchMode=yes".to_string(),
        "-o".to_string(), "StrictHostKeyChecking=accept-new".to_string(),
        "-o".to_string(), "ConnectTimeout=10".to_string(),
        "-i".to_string(), KEY.to_string(),
        format!("root@{host}"),
        remote,
    ];
    let started = std::time::Instant::now();
    let output = match Command::new("wsl.exe")
        .args(["-d", DISTRO, "-u", "root", "--", "/usr/bin/ssh"])
        .args(&ssh)
        .output()
    {
        Ok(output) => output,
        Err(error) => return refusal("debian-transport-failed", format!("wsl.exe: {error}")),
    };
    let millis = started.elapsed().as_millis() as u64;
    let stdout = String::from_utf8_lossy(&output.stdout).to_string();
    let stderr = String::from_utf8_lossy(&output.stderr).to_string();
    json!({
        "held": true,
        "refusal": Value::Null,
        "host": host,
        "key": KEY,
        "transport": format!("wsl.exe -d {DISTRO} -u root -- ssh root@{host}"),
        "argv": argv,
        "exit": output.status.code(),
        "millis": millis,
        "stdout": stdout,
        "stderr": stderr,
        "stdout_digest": format!("blake3:{}", blake3::hash(stdout.as_bytes()).to_hex()),
        "claim": claim,
        "verified": verified,
        "ticket": ticket,
    })
}
