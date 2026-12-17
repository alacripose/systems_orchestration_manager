//! List, read, notice and verify routes over the signed family mail store.
use std::path::Path;

use serde_json::{json, Value};

use crate::delivery::{has_receipt, mailbox};
use crate::envelope;
use crate::roster::Roster;
use crate::store::{self, FamilyKeys, MailRecord, Receipt, RECEIPT_SCHEMA};

fn add_receipt(
    store_path: &str, receipts: &mut Vec<Receipt>, kind: &str,
    mailbox: &crate::roster::Mailbox, mail: &MailRecord,
) -> Result<Option<Receipt>, String> {
    if has_receipt(receipts, kind, &mail.id, &mailbox.address) { return Ok(None); }
    let receipt = Receipt {
        record: "receipt".into(), schema: RECEIPT_SCHEMA.into(), kind: kind.into(),
        message_id: mail.id.clone(), member: mailbox.key.clone(), address: mailbox.address.clone(),
        at: envelope::utc_now_iso(), message_digest: mail.message_digest.clone(),
    };
    store::append_line(store_path, &serde_json::to_value(&receipt).map_err(|e| e.to_string())?)?;
    receipts.push(receipt.clone());
    Ok(Some(receipt))
}

pub fn list_for(
    store_path: &str, roster: &Roster, keys: &FamilyKeys, member: &str,
) -> Result<Value, String> {
    let boxed = mailbox(roster, member)?;
    let (mails, receipts) = store::load_store(store_path)?;
    let mut messages = Vec::new();
    for mail in mails.into_iter().filter(|mail| mail.to.eq_ignore_ascii_case(&boxed.address)) {
        let verified = store::verify_mail(&mail, roster, &keys.signers)?;
        messages.push(json!({
            "id": mail.id, "from": mail.from, "to": mail.to, "subject": mail.subject,
            "sent_at": mail.sent_at, "message_digest": mail.message_digest,
            "received": has_receipt(&receipts, "received", &mail.id, &boxed.address),
            "read": has_receipt(&receipts, "read", &mail.id, &boxed.address),
            "verification": verified["verification"],
        }));
    }
    Ok(json!({"member": boxed.key, "address": boxed.address, "count": messages.len(), "messages": messages}))
}

pub fn read_for(
    store_path: &str, roster: &Roster, keys: &FamilyKeys, member: &str, id: &str,
) -> Result<Value, String> {
    let boxed = mailbox(roster, member)?;
    let (mails, mut receipts) = store::load_store(store_path)?;
    let mail = mails.into_iter().find(|mail| mail.id == id).ok_or_else(|| "mail-absent".to_string())?;
    if !mail.to.eq_ignore_ascii_case(&boxed.address) {
        return Err("mail-not-addressed-to-member".into());
    }
    let verified = store::verify_mail(&mail, roster, &keys.signers)?;
    let mut new_receipts: Vec<Receipt> = Vec::new();
    if let Some(receipt) = add_receipt(store_path, &mut receipts, "received", boxed, &mail)? {
        new_receipts.push(receipt);
    }
    if let Some(receipt) = add_receipt(store_path, &mut receipts, "read", boxed, &mail)? {
        new_receipts.push(receipt);
    }
    Ok(json!({"member": boxed.key, "address": boxed.address, "mail": mail,
        "verification": verified, "new_receipts": new_receipts}))
}

pub fn notices_for(
    store_path: &str, roster: &Roster, keys: &FamilyKeys, member: &str,
) -> Result<Value, String> {
    let listed = list_for(store_path, roster, keys, member)?;
    let unread: Vec<Value> = listed["messages"].as_array().cloned().unwrap_or_default()
        .into_iter().filter(|row| row["read"].as_bool() != Some(true)).collect();
    Ok(json!({"member": listed["member"], "address": listed["address"], "count": unread.len(), "notices": unread}))
}

pub fn verify_store(store_path: &str, roster: &Roster, keys: &FamilyKeys) -> Result<Value, String> {
    let (mails, receipts) = store::load_store(store_path)?;
    let mut rows = Vec::new();
    for mail in &mails {
        let verified = store::verify_mail(mail, roster, &keys.signers)?;
        rows.push(json!({
            "id": mail.id, "message_digest": mail.message_digest,
            "verification": verified["verification"],
            "envelope_digest": format!("blake3:{}", mail.envelope.digest),
        }));
    }
    let file_digest = if Path::new(store_path).exists() {
        let bytes = std::fs::read(store_path)
            .map_err(|error| store::refusal_detail("mail-store-unreadable", error.to_string()))?;
        envelope::digest_prefixed(&bytes)
    } else { "absent".to_string() };
    Ok(json!({"store": store_path, "store_digest": file_digest,
        "mail_count": mails.len(), "receipt_count": receipts.len(), "verified": rows,
        "roster_digest": roster.digest, "signers": keys.signers}))
}
