//! Send and receive over the signed family mail store.
use serde_json::{json, Value};

use crate::envelope;
use crate::roster::{Mailbox, Roster};
use crate::store::{self, FamilyKeys, MailRecord, Receipt, MAIL_SCHEMA, RECEIPT_SCHEMA};

pub fn send_mail(
    store_path: &str, roster: &Roster, keys: &FamilyKeys,
    from: &str, to: &str, subject: &str, body: &str,
) -> Result<Value, String> {
    let from_box = roster.by_address(from).or_else(|| roster.by_member(from))
        .ok_or_else(|| "mail-sender-not-registered".to_string())?;
    let to_box = roster.by_address(to).or_else(|| roster.by_member(to))
        .ok_or_else(|| "mail-recipient-not-registered".to_string())?;
    if from_box.address == to_box.address { return Err("mail-self-addressed-refused".into()); }
    if subject.trim().is_empty() { return Err("mail-subject-absent".into()); }
    if body.is_empty() { return Err("mail-body-absent".into()); }
    if body.len() > 65_536 { return Err("mail-body-too-large".into()); }
    let sent_at = envelope::utc_now_iso();
    let id = store::new_id(&from_box.address, &to_box.address, subject, body, &sent_at);
    let claim = serde_json::to_string(&store::claim_value(
        &id, &from_box.address, &to_box.address, subject, body, &sent_at,
    )).map_err(|e| e.to_string())?;
    let signed = keys.sign(&claim);
    let message_digest = envelope::digest_prefixed(signed.claim.as_bytes());
    let mail = MailRecord {
        record: "mail".into(), schema: MAIL_SCHEMA.into(), id,
        from: from_box.address.clone(), to: to_box.address.clone(),
        subject: subject.to_string(), body: body.to_string(), sent_at,
        message_digest: message_digest.clone(), envelope: signed,
    };
    let verified = store::verify_mail(&mail, roster, &keys.signers)?;
    store::append_line(store_path, &serde_json::to_value(&mail).map_err(|e| e.to_string())?)?;
    Ok(json!({
        "mail": mail, "verification": verified, "message_digest": message_digest,
        "envelope_digest": format!("blake3:{}", mail.envelope.digest),
        "from_mailbox": from_box, "to_mailbox": to_box,
        "signers": mail.envelope.signers, "signatures": mail.envelope.signatures,
    }))
}

pub fn has_receipt(receipts: &[Receipt], kind: &str, message_id: &str, address: &str) -> bool {
    receipts.iter().any(|row| row.kind == kind && row.message_id == message_id
        && row.address.eq_ignore_ascii_case(address))
}

fn add_receipt(
    store_path: &str, receipts: &mut Vec<Receipt>, kind: &str,
    mailbox: &Mailbox, mail: &MailRecord,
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

pub fn mailbox<'a>(roster: &'a Roster, member: &str) -> Result<&'a Mailbox, String> {
    roster.by_member(member).ok_or_else(|| { let _ = member; "mail-member-not-registered".to_string() })
}

pub fn receive_for(
    store_path: &str, roster: &Roster, keys: &FamilyKeys, member: &str,
) -> Result<Value, String> {
    let boxed = mailbox(roster, member)?;
    let (mails, mut receipts) = store::load_store(store_path)?;
    let mut received = Vec::new();
    let mut new_receipts = Vec::new();
    for mail in mails.into_iter().filter(|mail| mail.to.eq_ignore_ascii_case(&boxed.address)) {
        let verified = store::verify_mail(&mail, roster, &keys.signers)?;
        let already = has_receipt(&receipts, "received", &mail.id, &boxed.address);
        if let Some(receipt) = add_receipt(store_path, &mut receipts, "received", boxed, &mail)? {
            new_receipts.push(receipt);
        }
        received.push(json!({
            "id": mail.id, "from": mail.from, "to": mail.to, "subject": mail.subject,
            "sent_at": mail.sent_at, "message_digest": mail.message_digest,
            "already_received": already, "verification": verified["verification"],
        }));
    }
    Ok(json!({
        "member": boxed.key, "address": boxed.address,
        "received": received, "new_receipts": new_receipts,
    }))
}
