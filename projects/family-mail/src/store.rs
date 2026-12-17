//! Signed family mail records, store parsing and verification.
use std::io::Write;
use std::path::Path;

use ed25519_dalek::SigningKey;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};

use crate::envelope::{self, Envelope};
use crate::roster::Roster;

pub const MAIL_SCHEMA: &str = "popit.family-mail/1";
pub const RECEIPT_SCHEMA: &str = "popit.family-mail-receipt/1";

#[derive(Clone)]
pub struct FamilyKeys {
    pub key_a: SigningKey,
    pub key_b: SigningKey,
    pub signers: Vec<String>,
}

impl FamilyKeys {
    pub fn load(keys_dir: &str) -> Result<Self, String> {
        let base = keys_dir.trim_end_matches('/');
        let key_a = envelope::signing_key(&format!("{base}/release-a.key"))?;
        let key_b = envelope::signing_key(&format!("{base}/release-b.key"))?;
        let signers = vec![envelope::public_hex(&key_a), envelope::public_hex(&key_b)];
        Ok(Self { key_a, key_b, signers })
    }

    pub fn sign(&self, claim: &str) -> Envelope {
        envelope::sign(claim, &self.key_a, &self.key_b)
    }
}

fn mail_tag() -> String {
    "mail".to_string()
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct MailRecord {
    #[serde(default = "mail_tag")]
    pub record: String,
    pub schema: String,
    pub id: String,
    pub from: String,
    pub to: String,
    pub subject: String,
    pub body: String,
    pub sent_at: String,
    pub message_digest: String,
    pub envelope: Envelope,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Receipt {
    pub record: String,
    pub schema: String,
    pub kind: String,
    pub message_id: String,
    pub member: String,
    pub address: String,
    pub at: String,
    pub message_digest: String,
}

pub fn claim_value(id: &str, from: &str, to: &str, subject: &str, body: &str, sent_at: &str) -> Value {
    json!({
        "id": id,
        "from": from,
        "to": to,
        "subject": subject,
        "body": body,
        "sent_at": sent_at,
    })
}

pub fn new_id(from: &str, to: &str, subject: &str, body: &str, sent_at: &str) -> String {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|elapsed| elapsed.as_nanos())
        .unwrap_or(0);
    let seed = format!("{from}|{to}|{subject}|{body}|{sent_at}|{nanos}");
    format!("msg-{}", &envelope::digest_hex(seed.as_bytes())[..16])
}

pub fn refusal_detail(code: &str, detail: impl Into<String>) -> String {
    format!("{code}: {}", detail.into())
}

pub fn append_line(path: &str, value: &Value) -> Result<(), String> {
    if let Some(parent) = Path::new(path).parent() {
        if !parent.as_os_str().is_empty() {
            std::fs::create_dir_all(parent).map_err(|error| {
                refusal_detail("mail-store-unwritable", format!("{path}: {error}"))
            })?;
        }
    }
    let mut file = std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(path)
        .map_err(|error| refusal_detail("mail-store-unwritable", format!("{path}: {error}")))?;
    let line = serde_json::to_string(value).map_err(|error| error.to_string())?;
    file.write_all(line.as_bytes())
        .and_then(|_| file.write_all(b"\n"))
        .and_then(|_| file.flush())
        .map_err(|error| refusal_detail("mail-store-write-failed", format!("{path}: {error}")))
}

fn read_lines(path: &str) -> Result<Vec<Value>, String> {
    if !Path::new(path).exists() {
        return Ok(Vec::new());
    }
    let text = std::fs::read_to_string(path)
        .map_err(|error| refusal_detail("mail-store-unreadable", format!("{path}: {error}")))?;
    let mut rows = Vec::new();
    for (index, line) in text.lines().enumerate() {
        if line.trim().is_empty() {
            continue;
        }
        let value: Value = serde_json::from_str(line).map_err(|error| {
            refusal_detail("mail-store-malformed", format!("{path}:{}: {error}", index + 1))
        })?;
        rows.push(value);
    }
    Ok(rows)
}

pub fn load_store(path: &str) -> Result<(Vec<MailRecord>, Vec<Receipt>), String> {
    let rows = read_lines(path)?;
    let mut mail = Vec::new();
    let mut receipts = Vec::new();
    for row in rows {
        let kind = row.get("record").and_then(Value::as_str).unwrap_or("");
        match kind {
            "mail" => mail.push(
                serde_json::from_value(row)
                    .map_err(|error| refusal_detail("mail-store-malformed", error.to_string()))?,
            ),
            "receipt" => receipts.push(
                serde_json::from_value(row)
                    .map_err(|error| refusal_detail("mail-store-malformed", error.to_string()))?,
            ),
            other => {
                return Err(refusal_detail(
                    "mail-store-record-unknown",
                    format!("{other:?} in {path}"),
                ))
            }
        }
    }
    Ok((mail, receipts))
}

pub fn verify_mail(mail: &MailRecord, roster: &Roster, family_signers: &[String]) -> Result<Value, String> {
    if mail.record != "mail" || mail.schema != MAIL_SCHEMA {
        return Err("mail-schema-refused".to_string());
    }
    let from = roster
        .by_address(&mail.from)
        .ok_or_else(|| "mail-sender-not-registered".to_string())?;
    let to = roster
        .by_address(&mail.to)
        .ok_or_else(|| "mail-recipient-not-registered".to_string())?;
    if mail.from.eq_ignore_ascii_case(&mail.to) {
        return Err("mail-self-addressed-refused".to_string());
    }
    let claim = serde_json::to_string(&claim_value(
        &mail.id,
        &mail.from,
        &mail.to,
        &mail.subject,
        &mail.body,
        &mail.sent_at,
    ))
    .map_err(|error| error.to_string())?;
    if claim != mail.envelope.claim {
        return Err("mail-claim-mismatch".to_string());
    }
    let digest = envelope::digest_prefixed(mail.envelope.claim.as_bytes());
    if digest != mail.message_digest {
        return Err("mail-digest-mismatch".to_string());
    }
    let verified = envelope::verify_for_family(&mail.envelope, family_signers)
        .map_err(str::to_string)?;
    Ok(json!({
        "claimed_digest": mail.envelope.digest,
        "message_digest": mail.message_digest,
        "verification": verified,
        "from": from.address,
        "from_row": from.roster_row,
        "to": to.address,
        "to_row": to.roster_row,
        "signers": mail.envelope.signers,
        "signatures": mail.envelope.signatures,
    }))
}
