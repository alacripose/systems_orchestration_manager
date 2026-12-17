//! CLI commands: local store operations, remote HTTPS routes, and selftest.
use std::collections::HashMap;

use serde_json::{json, Value};

use crate::{delivery, routes, store, transport, App, Config};

pub fn flag(flags: &HashMap<String, String>, key: &str) -> String {
    flags.get(key).cloned().unwrap_or_default()
}

pub fn fail(refusal: String) -> ! {
    println!("{}", json!({"held": false, "refusal": refusal}));
    std::process::exit(1)
}

pub fn remote(cfg: &Config, flags: &HashMap<String, String>, command: &str) -> Value {
    if command == "pager" {
        let ca = cfg.cert_path(flags, "ca", "ca.pem");
        let client_cert = cfg.cert_path(flags, "client-cert", "desk-client.pem");
        let client_key = cfg.cert_path(flags, "client-key", "desk-client.key");
        return match transport::https_request(&cfg.url, "GET", "/pager", "", &ca, &client_cert, &client_key) {
            Ok(response) if response.status == 200 => json!({
                "held": true, "service": "family-mail", "status": response.status,
                "bytes": response.body.len(),
                "has_title": response.body.contains("<title>Family Mail</title>"),
                "has_arrival_notices": response.body.contains("Arrival notices"),
                "has_notices_api": response.body.contains("/api/family-mail/notices"),
                "has_send_form": response.body.contains("Send signed mail"),
                "html": response.body,
            }),
            Ok(response) => json!({"held": false, "refusal": format!("pager-http-{}", response.status)}),
            Err(refusal) => json!({"held": false, "refusal": refusal}),
        };
    }
    let (method, path, payload) = match command {
        "addresses" => ("GET", "/api/family-mail/addresses", json!({})),
        "verify" => ("GET", "/api/family-mail/verify", json!({})),
        "send" => ("POST", "/api/family-mail/send", json!({
            "from": flag(flags, "from"), "to": flag(flags, "to"),
            "subject": flag(flags, "subject"), "body": flag(flags, "body")})),
        "receive" => ("POST", "/api/family-mail/receive", json!({"member": flag(flags, "member")})),
        "list" => ("POST", "/api/family-mail/list", json!({"member": flag(flags, "member")})),
        "read" => ("POST", "/api/family-mail/read", json!({"member": flag(flags, "member"), "id": flag(flags, "id")})),
        "notices" => ("POST", "/api/family-mail/notices", json!({"member": flag(flags, "member")})),
        _ => ("GET", "/api/family-mail/addresses", json!({})),
    };
    let body = if method == "POST" { payload.to_string() } else { String::new() };
    let ca = cfg.cert_path(flags, "ca", "ca.pem");
    let client_cert = cfg.cert_path(flags, "client-cert", "desk-client.pem");
    let client_key = cfg.cert_path(flags, "client-key", "desk-client.key");
    match transport::https_request(&cfg.url, method, path, &body, &ca, &client_cert, &client_key) {
        Ok(response) => {
            match serde_json::from_str::<Value>(&response.body) {
                Ok(value) => {
                    if response.status >= 400 || value.get("held") == Some(&json!(false)) {
                        println!("{value}");
                        std::process::exit(2);
                    }
                    value
                }
                Err(_) => fail(format!("route-response-not-json: http {}", response.status)),
            }
        }
        Err(refusal) => fail(refusal),
    }
}

pub fn local(app: &App, flags: &HashMap<String, String>, command: &str) -> Result<Value, String> {
    match command {
        "addresses" => Ok(json!({"roster_digest": app.roster.digest, "roster_path": app.roster.path,
            "addresses": app.roster.mailboxes})),
        "verify" => routes::verify_store(&app.store, &app.roster, &app.keys),
        "send" => delivery::send_mail(&app.store, &app.roster, &app.keys,
            &flag(flags, "from"), &flag(flags, "to"), &flag(flags, "subject"), &flag(flags, "body")),
        "receive" => delivery::receive_for(&app.store, &app.roster, &app.keys, &flag(flags, "member")),
        "list" => routes::list_for(&app.store, &app.roster, &app.keys, &flag(flags, "member")),
        "read" => routes::read_for(&app.store, &app.roster, &app.keys,
            &flag(flags, "member"), &flag(flags, "id")),
        "notices" => routes::notices_for(&app.store, &app.roster, &app.keys, &flag(flags, "member")),
        _ => Err("command-unknown".to_string()),
    }
}

pub fn selftest(app: &App) -> Result<Value, String> {
    if app.store.is_empty() { return Err("store-flag-absent".into()); }
    let sent = delivery::send_mail(&app.store, &app.roster, &app.keys,
        "mira", "tamsin", "Selftest signed mail", "Selftest body: family mail works.")?;
    let id = sent["mail"]["id"].as_str().unwrap_or("").to_string();
    let received = delivery::receive_for(&app.store, &app.roster, &app.keys, "tamsin")?;
    let listed = routes::list_for(&app.store, &app.roster, &app.keys, "tamsin")?;
    let read = routes::read_for(&app.store, &app.roster, &app.keys, "tamsin", &id)?;
    let notices = routes::notices_for(&app.store, &app.roster, &app.keys, "tamsin")?;
    let verified = routes::verify_store(&app.store, &app.roster, &app.keys)?;
    let mut tampered = sent["mail"].clone();
    if let Some(obj) = tampered.as_object_mut() {
        obj.insert("body".into(), json!("Tampered body must be refused."));
        if let Some(claim) = obj.get_mut("envelope").and_then(Value::as_object_mut) {
            claim.insert("claim".into(), json!("tampered"));
        }
    }
    let tampered_mail: store::MailRecord = serde_json::from_value(tampered).map_err(|e| e.to_string())?;
    let tamper_refused = store::verify_mail(&tampered_mail, &app.roster, &app.keys.signers).is_err();
    if !tamper_refused { return Err("selftest-tamper-not-refused".into()); }
    Ok(json!({
        "sent_digest": sent["message_digest"], "id": id,
        "received_count": received["received"].as_array().map(|v| v.len()).unwrap_or(0),
        "listed_count": listed["count"], "read_held": read["mail"]["id"] == id,
        "read_verification": read["verification"]["verification"],
        "unread_notices_after_read": notices["count"],
        "store_verified": verified["verified"].as_array().map(|v| v.len()).unwrap_or(0),
        "tamper_refused": tamper_refused,
    }))
}
