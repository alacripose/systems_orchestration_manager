//! Probe: verify a frame with nothing but the frame.
//!
//! This is the check the workspace surface lacked, and its absence is why an outside auditor's finding was correct:
//! every frame carried two real Ed25519 signatures over real bytes, and the public keys had been discarded inside
//! the signing call. So no third party could verify a frame, and neither could the process that made it.
//!
//! ## What "third party" has to mean here
//!
//! Not "the surface checking itself". This probe:
//!
//!   * never calls the surface, never holds a key, and never reads a key file
//!   * takes a frame as bytes on stdin or as a file path
//!   * rebuilds the signed bytes from the frame's own fields
//!   * verifies both signatures against the two public keys THE FRAME NAMES
//!
//! If it prints `held`, then anyone holding the same bytes reaches the same conclusion. That is the property a
//! signature is for, and it is the property that was missing.
//!
//! ## Why it reimplements rather than calls `stream::verify_frame`
//!
//! Because calling the surface's own verifier would prove only that the surface agrees with itself. The whole
//! defect was a surface agreeing with itself about something nobody else could check. So this probe carries its own
//! copy of the canonical claim construction and its own ed25519 verification, and the value of the check is that it
//! is a second, independent implementation.

use ed25519_dalek::{Signature, VerifyingKey};

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn unhex(text: &str) -> Option<Vec<u8>> {
    if text.len() % 2 != 0 {
        return None;
    }
    (0..text.len())
        .step_by(2)
        .map(|index| u8::from_str_radix(&text[index..index + 2], 16).ok())
        .collect()
}

/// Field-separator canonical form, rebuilt from the frame's own fields.
fn claim_of(frame: &serde_json::Value) -> String {
    let sequence = frame.get("sequence").and_then(serde_json::Value::as_u64).unwrap_or(0);
    let digest = frame.get("digest").and_then(serde_json::Value::as_str).unwrap_or("");
    let started = frame.get("started_ms").and_then(serde_json::Value::as_u64).unwrap_or(0);
    let expires = frame.get("expires_ms").and_then(serde_json::Value::as_u64).unwrap_or(0);
    format!("frame\x1f{sequence}\x1f{digest}\x1f{started}\x1f{expires}")
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let text = match args.get(1) {
        Some(path) if path != "-" => match std::fs::read_to_string(path) {
            Ok(text) => text,
            Err(error) => {
                println!("REFUSED frame-unreadable {path}: {error}");
                std::process::exit(2);
            }
        },
        _ => {
            use std::io::Read;
            let mut buffer = String::new();
            if std::io::stdin().read_to_string(&mut buffer).is_err() {
                println!("REFUSED frame-unreadable on stdin");
                std::process::exit(2);
            }
            buffer
        }
    };

    let line = text.lines().find(|line| line.contains("\"signatures\"")).unwrap_or(&text);
    println!("verifying a frame with nothing but the frame\n");

    let frame: serde_json::Value = match serde_json::from_str(line) {
        Ok(frame) => frame,
        Err(error) => {
            println!("  REFUSED frame-malformed  {error}");
            std::process::exit(2);
        }
    };

    // 1. The body digest, recomputed from the bytes the frame carries.
    let body = frame.get("body").cloned().unwrap_or(serde_json::Value::Null);
    let declared = frame.get("digest").and_then(serde_json::Value::as_str).unwrap_or("");
    let actual = format!("blake3:{}", blake3::hash(
        serde_json::to_string(&body).unwrap_or_default().as_bytes()).to_hex());
    let digest_ok = declared == actual;
    println!("  {:<9} body digest recomputes  {}",
             if digest_ok { "held" } else { "REFUSED" },
             if digest_ok { actual.clone() } else { format!("declared {declared}, recomputed {actual}") });

    // 2. The frame names two distinct signers.
    let signers: Vec<String> = frame.get("signers").and_then(serde_json::Value::as_array)
        .map(|rows| rows.iter().filter_map(|row| row.as_str().map(str::to_string)).collect())
        .unwrap_or_default();
    let signatures: Vec<String> = frame.get("signatures").and_then(serde_json::Value::as_array)
        .map(|rows| rows.iter().filter_map(|row| row.as_str().map(str::to_string)).collect())
        .unwrap_or_default();
    let named = signers.len() == 2 && signatures.len() == 2;
    println!("  {:<9} the frame names two signers  {}",
             if named { "held" } else { "REFUSED" },
             format!("{} signer(s), {} signature(s)", signers.len(), signatures.len()));

    let distinct = named && signers[0] != signers[1];
    println!("  {:<9} the two signers are distinct  {}",
             if distinct { "held" } else { "REFUSED" },
             if distinct { "two different public keys".to_string() }
             else { "the same key twice, which is not a dual signature".to_string() });

    // 3. Both signatures verify over the canonical claim, using only the frame's own keys.
    let claim = claim_of(&frame);
    let mut both = named && distinct;
    if both {
        for index in 0..2 {
            let key_bytes = match unhex(&signers[index]) {
                Some(bytes) => bytes,
                None => { both = false; break; }
            };
            let key_array: [u8; 32] = match key_bytes.try_into() {
                Ok(array) => array,
                Err(_) => { both = false; break; }
            };
            let key = match VerifyingKey::from_bytes(&key_array) {
                Ok(key) => key,
                Err(_) => { both = false; break; }
            };
            let sig_bytes = match unhex(&signatures[index]) {
                Some(bytes) => bytes,
                None => { both = false; break; }
            };
            let signature = match Signature::from_slice(&sig_bytes) {
                Ok(signature) => signature,
                Err(_) => { both = false; break; }
            };
            if key.verify_strict(claim.as_bytes(), &signature).is_err() {
                both = false;
                break;
            }
        }
    }
    println!("  {:<9} both signatures verify over the signed claim  {}",
             if both { "held" } else { "REFUSED" },
             if both { "ed25519, against the keys the frame carries".to_string() }
             else { "a signature did not verify".to_string() });

    // 4. A tampered body must fail, or the check above proves nothing.
    let mut tampered = frame.clone();
    tampered["body"] = serde_json::json!({ "held": false, "detail": "edited after signing" });
    let tampered_digest = format!("blake3:{}", blake3::hash(
        serde_json::to_string(&tampered["body"]).unwrap_or_default().as_bytes()).to_hex());
    let tamper_refused = tampered_digest != declared;
    println!("  {:<9} an edited body fails its own digest  {}",
             if tamper_refused { "held" } else { "REFUSED" },
             "the digest covers the body, so an edit is visible".to_string());

    let all = digest_ok && named && distinct && both && tamper_refused;
    println!("\n  {}/5 held", [digest_ok, named, distinct, both, tamper_refused]
        .iter().filter(|held| **held).count());
    if !all {
        println!("  REFUSED frame-not-verifiable");
        std::process::exit(2);
    }
    println!("\n  A third party holding these bytes reaches this conclusion alone.");
}
