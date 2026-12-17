//! Roster-derived family mailbox identities.
use serde::Serialize;
use serde_json::Value;

use crate::envelope::digest_prefixed;

#[derive(Clone, Debug, Serialize)]
pub struct Mailbox {
    pub key: String,
    pub name: String,
    pub address: String,
    pub roster_row: String,
    pub row_digest: String,
}

#[derive(Clone, Debug)]
pub struct Roster {
    pub path: String,
    pub digest: String,
    pub mailboxes: Vec<Mailbox>,
}

/// The mailbox local part is the registered lowercase name; the domain is the family domain.
pub fn address_from_registered_name(name: &str) -> Result<String, String> {
    let local = name.trim().to_lowercase();
    if local.is_empty()
        || !local
            .chars()
            .all(|ch| ch.is_ascii_lowercase() || ch.is_ascii_digit() || ch == '-' || ch == '_')
    {
        return Err("roster-name-malformed".to_string());
    }
    Ok(format!("{local}@family"))
}

pub fn load(roster_path: &str, office_root: &str) -> Result<Roster, String> {
    let bytes = std::fs::read(roster_path).map_err(|_| "roster-file-absent".to_string())?;
    let digest = digest_prefixed(&bytes);
    let document: Value = serde_json::from_slice(&bytes).map_err(|_| "roster-unreadable".to_string())?;
    if document.get("schema").and_then(Value::as_str) != Some("popit.family-roster/1") {
        return Err("roster-schema-refused".to_string());
    }
    let members = document
        .get("members")
        .and_then(Value::as_array)
        .ok_or_else(|| "roster-unreadable".to_string())?;
    let mut mailboxes: Vec<Mailbox> = Vec::new();
    for row in members {
        let key = row
            .get("key")
            .and_then(Value::as_str)
            .unwrap_or("")
            .trim()
            .to_lowercase();
        let name = row
            .get("name")
            .and_then(Value::as_str)
            .unwrap_or("")
            .trim()
            .to_string();
        if key.is_empty() || name.is_empty() {
            return Err("roster-row-mismatch".to_string());
        }
        if key == "buffy" || key == "ala" || name.eq_ignore_ascii_case("Buffy") || name.eq_ignore_ascii_case("Ala") {
            return Err("roster-identity-forbidden".to_string());
        }
        let address = address_from_registered_name(&name)?;
        let local = address.split('@').next().unwrap_or("");
        if local != key {
            return Err("roster-row-mismatch".to_string());
        }
        let row_path = row
            .get("row")
            .and_then(Value::as_str)
            .unwrap_or("")
            .trim()
            .to_string();
        if row_path.is_empty() {
            return Err("roster-row-mismatch".to_string());
        }
        let absolute = format!(
            "{}/{}",
            office_root.trim_end_matches('/'),
            row_path.trim_start_matches('/')
        );
        let row_bytes = std::fs::read(&absolute)
            .map_err(|_| format!("roster-row-unreadable: {row_path}"))?;
        let row_digest = digest_prefixed(&row_bytes);
        if mailboxes.iter().any(|mailbox| mailbox.address == address) {
            return Err("roster-address-duplicate".to_string());
        }
        mailboxes.push(Mailbox {
            key,
            name,
            address,
            roster_row: row_path,
            row_digest,
        });
    }
    if mailboxes.is_empty() {
        return Err("roster-empty".to_string());
    }
    Ok(Roster {
        path: roster_path.to_string(),
        digest,
        mailboxes,
    })
}

impl Roster {
    pub fn by_address(&self, address: &str) -> Option<&Mailbox> {
        let wanted = address.trim().to_lowercase();
        self.mailboxes
            .iter()
            .find(|mailbox| mailbox.address.eq_ignore_ascii_case(&wanted))
    }

    pub fn by_member(&self, member: &str) -> Option<&Mailbox> {
        let wanted = member.trim().to_lowercase();
        self.mailboxes.iter().find(|mailbox| {
            mailbox.key.eq_ignore_ascii_case(&wanted)
                || mailbox.name.eq_ignore_ascii_case(&wanted)
                || mailbox.address.eq_ignore_ascii_case(&wanted)
        })
    }
}
