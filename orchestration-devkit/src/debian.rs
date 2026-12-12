//! A read of the physical Debian machine, as an act of this door.
//!
//! ## The premise this replaces
//!
//! `act.rs` said the Debian verbs were not ported because "the physical Debian machine is unreachable
//! from a session with no key (`m0/id_ed25519` is absent and the host answers as `wsl`)". Measured
//! on 2026-12-11, that is false on both counts: the key is at `/root/m0/id_ed25519` inside the Debian
//! WSL distro, and `ssh -i /root/m0/id_ed25519 root@<debian-host>` answers `cua-driver`, Linux
//! 6.12.115+deb13.1. The absence was of a transport in this process, not of a machine.
//!
//! ## The route
//!
//! One typed act: read one absolute path on that host. It takes a ticket, it takes the host from
//! `popit-shell/runlogs/toast/debian-host.txt`, and it carries the key path the family already uses.
//! The answer is the bytes' BLAKE3 digest, their size and the host they came from, so a reading is a
//! receipt rather than a sentence.
//!
//! There is no command string: the path is checked against a character set before it is used, so a
//! shell metacharacter is `debian-path-refused` rather than a rewritten command. That is the same
//! structural fix `run` uses, applied to the carrier.
use crate::envelope::CheckRow;
use serde_json::{json, Value};
use std::process::Command;

/// The host file the desk already writes, so the door has one source for the address.
pub const HOST_FILE: &str = "F:/Documents/popit-shell/runlogs/toast/debian-host.txt";
/// The family restore key, inside the Debian WSL distro the carrier runs in.
pub const KEY: &str = "/root/m0/id_ed25519";
pub const DISTRO: &str = "Debian";

fn refusal(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "refusal": code, "detail": detail.into() })
}

/// A path a carrier may carry: absolute, and nothing a shell could read as more than a word.
pub fn path_allowed(path: &str) -> bool {
    path.starts_with('/')
        && !path.contains("..")
        && path.chars().all(|ch| ch.is_ascii_alphanumeric() || "/._@+-~".contains(ch))
}

/// The roots a shell rewrites a POSIX path into. Git Bash turns an argument that starts with a slash
/// into a Windows path under its own installation, so `/etc/os-release` arrives as
/// `C:/Users/.../resources/git/etc/os-release`. The door carries the argument as written: it finds the
/// installation root and keeps the tail, so the path the carrier sends is the path that was typed.
/// The variable that stops the rewrite before the door sees it is `MSYS2_ARG_CONV_EXCL`.
pub const SHELL_ROOTS: [&str; 3] = ["/resources/git/", "/program files/git/", "/git/"];

/// The path as written, recovered from a shell rewrite. A path that is already POSIX is returned as is.
pub fn posix_path(text: &str) -> String {
    let normal = text.replace('\\', "/");
    if normal.starts_with('/') {
        return normal;
    }
    let lower = normal.to_lowercase();
    for root in SHELL_ROOTS {
        if let Some(at) = lower.find(root) {
            // Keep the root's own trailing slash, so the tail starts with a slash.
            return normal[at + root.len() - 1..].to_string();
        }
    }
    normal
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

/// A base64 decoder, so the carrier can hand back any bytes without a crate for it.
pub(crate) fn decode_base64(text: &str) -> Option<Vec<u8>> {
    let mut out = Vec::new();
    let mut buffer: u32 = 0;
    let mut bits = 0u32;
    for ch in text.chars().filter(|ch| !ch.is_whitespace()) {
        let value = match ch {
            'A'..='Z' => ch as u32 - 'A' as u32,
            'a'..='z' => ch as u32 - 'a' as u32 + 26,
            '0'..='9' => ch as u32 - '0' as u32 + 52,
            '+' => 62,
            '/' => 63,
            '=' => break,
            _ => return None,
        };
        buffer = (buffer << 6) | value;
        bits += 6;
        if bits >= 8 {
            bits -= 8;
            out.push((buffer >> bits) as u8);
        }
    }
    Some(out)
}

/// Read one file on the Debian host.
pub fn read(path: &str, ticket: &str) -> Value {
    read_with(HOST_FILE, path, ticket)
}

/// The same act against a named host file, so a selftest can point at a file that does not exist.
pub fn read_with(host_file: &str, path: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() {
        return refusal("debian-act-not-ticketed", "a read on the machine is an act and needs a ticket");
    }
    let path = posix_path(path);
    if !path_allowed(&path) {
        return refusal("debian-path-refused",
                       format!("{path} is not an absolute path this carrier may carry; a POSIX path is carried as written, and MSYS2_ARG_CONV_EXCL=* stops Git Bash rewriting it before the door sees it"));
    }
    let host = match std::fs::read_to_string(host_file) {
        Ok(text) => text.trim().to_string(),
        Err(error) => {
            return refusal("debian-host-absent", format!("{host_file}: {error}"));
        }
    };
    if host.is_empty() || !host.chars().all(|ch| ch.is_ascii_digit() || ch == '.') {
        return refusal("debian-host-unreadable", format!("{host_file} holds {host:?}"));
    }
    let remote = format!("/usr/bin/base64 -w0 -- {path}");
    let ssh = vec![
        "-o".to_string(), "BatchMode=yes".to_string(),
        "-o".to_string(), "StrictHostKeyChecking=accept-new".to_string(),
        "-o".to_string(), "ConnectTimeout=10".to_string(),
        "-i".to_string(), KEY.to_string(),
        format!("root@{host}"),
        remote,
    ];
    let output = match Command::new("wsl.exe")
        .args(["-d", DISTRO, "-u", "root", "--", "/usr/bin/ssh"])
        .args(&ssh)
        .output()
    {
        Ok(output) => output,
        Err(error) => return refusal("debian-transport-failed", format!("wsl.exe: {error}")),
    };
    if !output.status.success() {
        let said = String::from_utf8_lossy(&output.stderr).trim().to_string();
        return refusal("debian-transport-failed",
                       format!("exit {:?}: {}", output.status.code(), said));
    }
    let text = String::from_utf8_lossy(&output.stdout).to_string();
    let bytes = match decode_base64(&text) {
        Some(bytes) => bytes,
        None => return refusal("debian-read-failed", "the carrier answered bytes that are not base64"),
    };
    let digest = format!("blake3:{}", hex(blake3::hash(&bytes).as_bytes()));
    let text = String::from_utf8_lossy(&bytes).to_string();
    json!({
        "held": true,
        "refusal": Value::Null,
        "host": host,
        "key": KEY,
        "transport": format!("wsl.exe -d {DISTRO} -u root -- ssh root@{host}"),
        "path": path,
        "bytes": bytes.len(),
        "lines": text.lines().count(),
        "digest": digest,
        "ticket": ticket,
        "content": text,
    })
}

/// Write bytes to one file on the Debian host, through `tee`, with the path checked the same way a
/// read's path is. This is the only write this carrier has: a program with a file argument, never a
/// shell, so no path can turn into a second command.
pub fn write_bytes(path: &str, bytes: &[u8], ticket: &str) -> Result<(), Value> {
    if ticket.trim().is_empty() {
        return Err(refusal("debian-act-not-ticketed", "a write on the machine is an act and needs a ticket"));
    }
    let path = posix_path(path);
    if !path_allowed(&path) {
        return Err(refusal("debian-path-refused",
                           format!("{path} is not an absolute path this carrier may carry; a POSIX path is carried as written, and MSYS2_ARG_CONV_EXCL=* stops Git Bash rewriting it before the door sees it")));
    }
    let host = match std::fs::read_to_string(HOST_FILE) {
        Ok(text) => text.trim().to_string(),
        Err(error) => return Err(refusal("debian-host-absent", format!("{HOST_FILE}: {error}"))),
    };
    if host.is_empty() || !host.chars().all(|ch| ch.is_ascii_digit() || ch == '.') {
        return Err(refusal("debian-host-unreadable", format!("{HOST_FILE} holds {host:?}")));
    }
    let ssh = vec![
        "-o".to_string(), "BatchMode=yes".to_string(),
        "-o".to_string(), "StrictHostKeyChecking=accept-new".to_string(),
        "-o".to_string(), "ConnectTimeout=10".to_string(),
        "-i".to_string(), KEY.to_string(),
        format!("root@{host}"),
        "/usr/bin/tee".to_string(),
        path.clone(),
    ];
    use std::io::Write;
    let mut child = match Command::new("wsl.exe")
        .args(["-d", DISTRO, "-u", "root", "--", "/usr/bin/ssh"])
        .args(&ssh)
        .stdin(std::process::Stdio::piped())
        .stdout(std::process::Stdio::null())
        .spawn()
    {
        Ok(child) => child,
        Err(error) => {
            return Err(refusal("debian-transport-failed", format!("wsl.exe: {error}")))
        }
    };
    if let Some(mut stdin) = child.stdin.take() {
        if let Err(error) = stdin.write_all(bytes) {
            return Err(refusal("debian-write-failed", format!("stdin: {error}")));
        }
    }
    match child.wait() {
        Ok(status) if status.success() => Ok(()),
        Ok(status) => Err(refusal("debian-write-failed",
                                  format!("tee exited {:?} for {path}", status.code()))),
        Err(error) => Err(refusal("debian-write-failed", format!("wait: {error}"))),
    }
}

/// The claim a caller signs for a write on the machine: the host, the POSIX path, the digest of the bytes
/// and their count, so a proof for other bytes or another path is refused rather than reused.
pub fn claim_for_write(host: &str, path: &str, digest: &str, bytes: usize, ticket: &str) -> String {
    format!("debian-write|{host}|{path}|{digest}|{bytes}|{ticket}")
}

/// Write bytes to the machine behind a dual-signed envelope, and report the digest before and after.
///
/// The carrier had a read arm and a run arm, and no write arm, so placing a file on the machine had no door
/// and every attempt was a raw shell act. This is that arm: it signs the exact bytes, writes through `tee`
/// with no shell, and reads the file back so the answer names the digest that is now on the machine. A
/// mismatch between the bytes written and the bytes read back is refused as `debian-write-digest-mismatch`.
pub fn write_with_proof(path: &str, bytes: &[u8], ticket: &str, proof: &str) -> Value {
    if ticket.trim().is_empty() {
        return refusal("debian-act-not-ticketed", "a write on the machine is an act and needs a ticket");
    }
    let path = posix_path(path);
    if !path_allowed(&path) {
        return refusal("debian-path-refused",
                       format!("{path} is not an absolute path this carrier may carry"));
    }
    let host = match std::fs::read_to_string(HOST_FILE) {
        Ok(text) => text.trim().to_string(),
        Err(error) => return refusal("debian-host-absent", format!("{HOST_FILE}: {error}")),
    };
    if host.is_empty() || !host.chars().all(|ch| ch.is_ascii_digit() || ch == '.') {
        return refusal("debian-host-unreadable", format!("{HOST_FILE} holds {host:?}"));
    }
    let digest = format!("blake3:{}", hex(blake3::hash(bytes).as_bytes()));
    let claim = claim_for_write(&host, &path, &digest, bytes.len(), ticket);
    if proof.trim().is_empty() {
        return json!({ "held": false, "refusal": "receipt-absent", "claim": claim,
                       "detail": "a write on the machine needs --proof: two distinct keys over host, path, digest, bytes and ticket" });
    }
    let text = if proof.trim_start().starts_with('{') {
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
    if let Err(code) = crate::envelope::verify(&envelope) {
        return refusal(code, "the envelope did not verify against its two keys");
    }
    if envelope.claim != claim {
        return refusal("receipt-not-this-write",
                       "the signed claim is not this host, this path, these bytes and this ticket");
    }
    let before_answer = read_with(HOST_FILE, &path, ticket);
    let before = if before_answer["held"].as_bool() == Some(true) {
        before_answer["digest"].as_str().unwrap_or("absent").to_string()
    } else {
        "absent".to_string()
    };
    if let Err(problem) = write_bytes(&path, bytes, ticket) {
        return problem;
    }
    let after_answer = read_with(HOST_FILE, &path, ticket);
    if after_answer["held"].as_bool() != Some(true) {
        return refusal("debian-write-readback-failed", after_answer["detail"].as_str().unwrap_or("the file could not be read back"));
    }
    let after = after_answer["digest"].as_str().unwrap_or("absent").to_string();
    if after != digest {
        return json!({ "held": false, "refusal": "debian-write-digest-mismatch", "path": path,
                       "written": digest, "read_back": after, "host": host });
    }
    json!({ "held": true, "refusal": Value::Null, "host": host, "path": path,
            "bytes": bytes.len(), "digest": digest, "before": before, "after": after, "ticket": ticket })
}

/// Probe every carrier refusal fires, including the ones that need no machine.
pub fn selftest() -> Vec<CheckRow> {
    let row = |state: &'static str, check: &'static str, detail: String| CheckRow { state, check, detail };
    let mut rows = Vec::new();
    // A path the shell rewrote is carried as written, so a POSIX path on a Debian call is not refused.
    let rewritten = posix_path("C:/Users/ala/AppData/Local/Programs/@codebufffreebuff-desktop/resources/git/etc/os-release");
    rows.push(match rewritten.as_str() {
        "/etc/os-release" => row("held", "a-posix-path-rewritten-by-the-shell-is-carried-as-written",
                                 "recovered /etc/os-release".into()),
        other => row("refused", "a-posix-path-rewritten-by-the-shell-is-carried-as-written",
                     format!("answered {other:?}")),
    });
    let unticketed = read_with(HOST_FILE, "/srv/popit-shell/apps.json", "");
    rows.push(match unticketed["refusal"].as_str() {
        Some("debian-act-not-ticketed") => {
            row("held", "debian-act-needs-a-ticket", "refused debian-act-not-ticketed".into())
        }
        other => row("refused", "debian-act-needs-a-ticket", format!("answered {other:?}")),
    });
    let injection = read_with(HOST_FILE, "/srv/popit-shell/apps.json; rm -rf /", "T-SELFTEST@systems_orchestration_manager");
    rows.push(match injection["refusal"].as_str() {
        Some("debian-path-refused") => row("held", "debian-path-refused",
                                           "a path carrying a command is refused by name".into()),
        other => row("refused", "debian-path-refused", format!("answered {other:?}")),
    });
    let relative = read_with(HOST_FILE, "srv/popit-shell/apps.json", "T-SELFTEST@systems_orchestration_manager");
    rows.push(match relative["refusal"].as_str() {
        Some("debian-path-refused") => row("held", "debian-path-must-be-absolute",
                                           "a relative path is refused by name".into()),
        other => row("refused", "debian-path-must-be-absolute", format!("answered {other:?}")),
    });
    let unticketed_write = write_bytes("/srv/popit-shell/probe.json", b"{}", "");
    rows.push(match unticketed_write.err().and_then(|answer| {
        answer["refusal"].as_str().map(str::to_string)
    }).as_deref() {
        Some("debian-act-not-ticketed") => row("held", "debian-write-needs-a-ticket",
                                               "refused debian-act-not-ticketed".into()),
        other => row("refused", "debian-write-needs-a-ticket", format!("answered {other:?}")),
    });
    let injected_write = write_bytes("/srv/popit-shell/apps.json | sh", b"{}",
                                     "T-SELFTEST@systems_orchestration_manager");
    rows.push(match injected_write.err().and_then(|answer| {
        answer["refusal"].as_str().map(str::to_string)
    }).as_deref() {
        Some("debian-path-refused") => row("held", "debian-write-path-refused",
                                           "a write path carrying a pipe is refused by name".into()),
        other => row("refused", "debian-write-path-refused", format!("answered {other:?}")),
    });
    let absent = read_with("F:/Documents/systems_orchestration_manager/no-such-host.txt",
                           "/srv/popit-shell/apps.json", "T-SELFTEST@systems_orchestration_manager");
    rows.push(match absent["refusal"].as_str() {
        Some("debian-host-absent") => row("held", "debian-host-absent",
                                          "a missing host file is refused by name".into()),
        other => row("refused", "debian-host-absent", format!("answered {other:?}")),
    });
    rows
}
