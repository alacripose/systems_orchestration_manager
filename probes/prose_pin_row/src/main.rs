//! Sign the collision row for `prose-repo-private-invented`.
//!
//! The row is built from probe answers measured with curl on 2026-12-11. The signature is the
//! family's own, exactly as `probes/archive_settle` does it: the claim is the row with sorted
//! keys and no signature fields, `signed_claim_digest` is BLAKE3 over that claim, and there is
//! one Ed25519 signature per family key. Both signatures are verified with the public keys
//! before the row is written.
//!
//!   prose-pin-row sign <commit-that-removes-the-claim>
//!   prose-pin-row verify <path-to-row.jsonl>
//!
//! The row is written to `probes/build/prose-pin-row/row.jsonl`. It reaches `logs/authority/`
//! through the kit's write door, in `probes/prose_pin_row_carry.py`.

use blake3;
use ed25519_dalek::{Signature, Signer, SigningKey, Verifier};
use serde_json::{json, Map, Value};
use std::fs;
use std::path::Path;

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const OUT: &str = "F:/Documents/systems_orchestration_manager/probes/build/prose-pin-row";
const ROW_PATH: &str = "logs/authority/2026-12-11-prose-repo-private-invented.jsonl";
const SPLICE_PATH: &str = "logs/authority/2026-12-11-spliced-sha-in-a-pin.jsonl";

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn unhex(text: &str) -> Vec<u8> {
    (0..text.len() / 2)
        .map(|index| u8::from_str_radix(&text[index * 2..index * 2 + 2], 16).expect("hex pair"))
        .collect()
}

fn key(path: &str) -> SigningKey {
    let text = fs::read_to_string(path).expect("key readable");
    let text = text.trim().to_string();
    let mut seed = [0u8; 32];
    seed.copy_from_slice(&unhex(&text));
    SigningKey::from_bytes(&seed)
}

/// The claim is the row with sorted keys, before the signature fields exist.
fn claim_of(row: &Map<String, Value>) -> String {
    let mut bare = row.clone();
    bare.remove("signers");
    bare.remove("signatures");
    bare.remove("signed_claim_digest");
    serde_json::to_string(&Value::Object(bare)).expect("claim serializes")
}

fn signed(row: Map<String, Value>, key_a: &SigningKey, key_b: &SigningKey) -> Value {
    let claim = claim_of(&row);
    let digest = hex(blake3::hash(claim.as_bytes()).as_bytes());
    let mut row = row;
    row.insert("signers".to_string(), json!([
        hex(key_a.verifying_key().as_bytes()),
        hex(key_b.verifying_key().as_bytes())
    ]));
    row.insert("signatures".to_string(), json!([
        hex(&key_a.sign(claim.as_bytes()).to_bytes()),
        hex(&key_b.sign(claim.as_bytes()).to_bytes())
    ]));
    row.insert("signed_claim_digest".to_string(), Value::String(digest));
    Value::Object(row)
}

fn row_body(removed_by: &str) -> Map<String, Value> {
    let mut row = Map::new();
    row.insert("schema".to_string(), json!("popit.family-collision/1"));
    row.insert("at".to_string(), json!("2026-12-11T13:20:00Z"));
    row.insert("kind".to_string(), json!("collision"));
    row.insert("code".to_string(), json!("prose-repo-private-invented"));
    row.insert("authority".to_string(), json!("agent-claim"));
    row.insert("claim".to_string(), json!(
        "The gate repository is private, so an unauthenticated raw URL returns 404. The checkout \
         action carries the read token."
    ));
    row.insert("claim_written_in".to_string(), json!([
        "deadlock-classic/.github/workflows/ci.yml:60-62 at 74dc149",
        "deadlock-classic/.github/workflows/pages.yml:29-31 at 74dc149"
    ]));
    row.insert("carried_by".to_string(), json!(
        "74dc14972499d0842ae3c48b55a6936817587821 Fetch the private gate by checkout with a read token"
    ));
    row.insert("pin_introduced_by".to_string(), json!([
        "deadlock-classic 89c5233 Pin the whole-register gate 2894c01",
        "office b888346b159757c9045d8bdb9a8fa62d08c7068c Run the pinned gate where blake3 and libxcb are installed"
    ]));
    row.insert("removed_by".to_string(), json!(removed_by));
    row.insert("probe".to_string(), json!({
        "repository_url": "https://github.com/alacripose/prose-fundamentals",
        "repository_status": 200,
        "api_url": "https://api.github.com/repos/alacripose/prose-fundamentals",
        "api_status": 200,
        "private_field": false,
        "visibility": "public",
        "default_branch": "main",
        "commits_line_url": "https://api.github.com/repos/alacripose/prose-fundamentals/commits/2894c011b8fe180ca532de55f8ace4b495471651",
        "commits_line_status": 422,
        "commits_line_message": "No commit found for SHA: 2894c011b8fe180ca532de55f8ace4b495471651",
        "office_commits_line_status": 422,
        "contents_line_old_ref_status": 404,
        "contents_line_new_ref_status": 200,
        "raw_at_main_status": 200,
        "raw_at_pin_status": 200,
        "ls_remote": "725f8c1ba18c7fc797c07eb842c8df91e1efaedc HEAD and refs/heads/main",
        "pin": "725f8c1ba18c7fc797c07eb842c8df91e1efaedc",
        "sha256_of_fetched_bytes": "8bb8eed8415891af859c8e7e8be2db06d66bd20d44674ce7b57d2c8794e05736"
    }));
    row.insert("what_happened".to_string(), json!([
        "A 404 from raw.githubusercontent.com was written into a comment as visibility.",
        "A token, secrets.PROSE_READ_TOKEN, was added to fit that story, in ci.yml and pages.yml.",
        "The ref was never asked whether it is a commit, and the API private field was never read.",
        "The pinned string is 2894c011 joined to the last 32 characters of the parent d38f1e81b8fe180ca532de55f8ace4b495471651, so it is a commit in neither repository.",
        "The digest in every workflow was the CRLF copy of the owner's checkout, 3ccba83e, which a Linux runner cannot reproduce from the LF blob it fetches."
    ]));
    row.insert("instruction".to_string(), json!(
        "A fetch failure is probed part by part: the repository, the API private field, the ref as \
         a commit, the ref with the path, and the digest of the fetched bytes. A status code alone \
         is not a fact about visibility."
    ));
    row.insert("state".to_string(), json!("recorded"));
    row.insert("record".to_string(), json!(ROW_PATH));
    row
}

fn splice_body() -> Map<String, Value> {
    let mut row = Map::new();
    row.insert("schema".to_string(), json!("popit.family-collision/1"));
    row.insert("at".to_string(), json!("2026-12-11T14:00:00Z"));
    row.insert("kind".to_string(), json!("collision"));
    row.insert("code".to_string(), json!("spliced-sha-in-a-pin"));
    row.insert("authority".to_string(), json!("agent-claim"));
    row.insert("spliced".to_string(), json!("2894c011b8fe180ca532de55f8ace4b495471651"));
    row.insert("head_half".to_string(), json!({
        "characters": "the first 8",
        "value": "2894c011",
        "from_commit": "2894c01b98abfa0489852bf8e9549a35e4e08a2d",
        "note": "the real commit begins 2894c01b, so even the head half is one character wrong"
    }));
    row.insert("tail_half".to_string(), json!({
        "characters": "the last 32",
        "value": "b8fe180ca532de55f8ace4b495471651",
        "from_commit": "d38f1e81b8fe180ca532de55f8ace4b495471651",
        "note": "that commit is the parent of 2894c01b"
    }));
    row.insert("carried_in".to_string(), json!([
        {"path": "deadlock-classic/.github/workflows/ci.yml", "introduced_by": "89c5233de12aa673adb1fe585b17ab63b2c742f1", "author": "Deadlock Classic <deadlock-classic@localhost>", "at": "2026-12-11T04:33:41-07:00", "removed_by": "9494a0e78b0a1e7f9f6ce8a204a2106b80a5e8d2"},
        {"path": "deadlock-classic/.github/workflows/pages.yml", "introduced_by": "89c5233de12aa673adb1fe585b17ab63b2c742f1", "author": "Deadlock Classic <deadlock-classic@localhost>", "at": "2026-12-11T04:33:41-07:00", "removed_by": "9494a0e78b0a1e7f9f6ce8a204a2106b80a5e8d2"},
        {"path": "deadlock-classic/.github/workflows/release.yml", "introduced_by": "89c5233de12aa673adb1fe585b17ab63b2c742f1", "author": "Deadlock Classic <deadlock-classic@localhost>", "at": "2026-12-11T04:33:41-07:00", "removed_by": "9494a0e78b0a1e7f9f6ce8a204a2106b80a5e8d2"},
        {"path": "systems_orchestration_manager/.github/workflows/ci.yml", "introduced_by": "0a1447ccb5e8b5d84d39f40199f61c48eb39512d", "author": "alacripose <221770740+alacripose@users.noreply.github.com>", "at": "2026-12-11T04:33:02-07:00", "edited_by": "b888346b159757c9045d8bdb9a8fa62d08c7068c", "removed_by": "e6d29ba11f0337323ef8a7d5cf7d68e37aad3116"},
        {"path": "systems_orchestration_manager/tools/prose_check.py", "introduced_by": "0a1447ccb5e8b5d84d39f40199f61c48eb39512d", "author": "alacripose <221770740+alacripose@users.noreply.github.com>", "at": "2026-12-11T04:33:02-07:00", "removed_by": "e6d29ba11f0337323ef8a7d5cf7d68e37aad3116"}
    ]));
    row.insert("no_checkout".to_string(), json!([
        "github.com/alacripose/prose-fundamentals/commits/2894c011b8fe180ca532de55f8ace4b495471651 answers 422 No commit found for SHA.",
        "github.com/alacripose/systems_orchestration_manager/commits/2894c011b8fe180ca532de55f8ace4b495471651 answers 422 No commit found for SHA.",
        "raw.githubusercontent.com at that ref answers 404, and contents?ref= at that ref answers 404.",
        "actions/checkout could not resolve the ref, so every job that fetched the gate failed before the gate ran."
    ]));
    row.insert("origin".to_string(), json!({
        "commit": "89c5233de12aa673adb1fe585b17ab63b2c742f1",
        "author": "Deadlock Classic <deadlock-classic@localhost>",
        "date": "2026-12-11T04:33:41-07:00",
        "subject": "Pin the whole-register gate 2894c01",
        "mechanism": "the first eight characters of the parent sha were replaced and the last 32 were kept as text",
        "quoted_diff": "-https://raw.githubusercontent.com/alacripose/prose-fundamentals/d38f1e81b8fe180ca532de55f8ace4b495471651/tools/family_prose_gate.py  +https://raw.githubusercontent.com/alacripose/prose-fundamentals/2894c011b8fe180ca532de55f8ace4b495471651/tools/family_prose_gate.py",
        "same_mechanism_in_the_digest": "the digest on the next line changed 3baf13626bab9e9925... to 3ccba83e6bab9e9925..., so the first 8 changed and the tail 6bab9e9925 was kept from the old value",
        "office_copy": "b888346b changed PROSE_PIN from d38f1e81b8fe180ca532de55f8ace4b495471651 to 2894c011b8fe180ca532de55f8ace4b495471651 by the same first-8 replacement"
    }));
    row.insert("instruction".to_string(), json!(
        "A sha is taken whole from git, never by editing its characters. Read it from git rev-parse, \
         from git ls-remote or from the commits API, and paste all 40 characters or none."
    ));
    row.insert("state".to_string(), json!("recorded"));
    row.insert("record".to_string(), json!(SPLICE_PATH));
    row
}

fn verify(path: &Path, key_a: &SigningKey, key_b: &SigningKey) -> bool {
    let text = fs::read_to_string(path).expect("row readable");
    let row: Map<String, Value> = serde_json::from_str(text.trim()).expect("row parses");
    let claim = claim_of(&row);
    let digest = hex(blake3::hash(claim.as_bytes()).as_bytes());
    let recorded = row.get("signed_claim_digest").and_then(Value::as_str).unwrap_or("");
    let signers = row.get("signers").and_then(Value::as_array).cloned().unwrap_or_default();
    let signatures = row.get("signatures").and_then(Value::as_array).cloned().unwrap_or_default();
    let mut ok = digest == recorded && signers.len() == 2 && signatures.len() == 2;
    if ok {
        for (index, signing_key) in [key_a, key_b].iter().enumerate() {
            let public = signers[index].as_str().unwrap_or("");
            let raw = unhex(signatures[index].as_str().unwrap_or(""));
            let signature = Signature::from_slice(&raw).expect("signature bytes");
            ok &= public == hex(signing_key.verifying_key().as_bytes());
            ok &= signing_key.verifying_key().verify(claim.as_bytes(), &signature).is_ok();
        }
    }
    println!("signed_claim_digest {digest}");
    println!("signers {signers:?}");
    println!("verified {ok}");
    ok
}

fn main() {
    let key_a = key(&format!("{OFFICE}/keys/release-a.key"));
    let key_b = key(&format!("{OFFICE}/keys/release-b.key"));
    let mode = std::env::args().nth(1).unwrap_or_default();
    if mode == "verify" {
        let path = std::env::args().nth(2).expect("a path to verify");
        let ok = verify(Path::new(&path), &key_a, &key_b);
        std::process::exit(if ok { 0 } else { 1 });
    }
    if mode == "splice" {
        let value = signed(splice_body(), &key_a, &key_b);
        fs::create_dir_all(OUT).expect("output folder");
        let path = Path::new(OUT).join("splice-row.jsonl");
        fs::write(&path, format!("{value}\n")).expect("row written");
        println!("row {path:?}");
        let ok = verify(&path, &key_a, &key_b);
        std::process::exit(if ok { 0 } else { 1 });
    }
    let removed_by = std::env::args().nth(2).unwrap_or_else(|| "uncommitted".to_string());
    let value = signed(row_body(&removed_by), &key_a, &key_b);
    fs::create_dir_all(OUT).expect("output folder");
    let path = Path::new(OUT).join("row.jsonl");
    fs::write(&path, format!("{value}\n")).expect("row written");
    println!("row {path:?}");
    let ok = verify(&path, &key_a, &key_b);
    std::process::exit(if ok { 0 } else { 1 });
}
