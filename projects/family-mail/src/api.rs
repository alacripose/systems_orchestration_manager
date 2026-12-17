//! Route dispatch for the family mail API and pager page.
use std::collections::HashMap;

use serde_json::{json, Map, Value};

use crate::{delivery, pager, routes, App};

fn query_map(query: &str) -> HashMap<String, String> {
    let mut map = HashMap::new();
    for pair in query.split('&').filter(|p| !p.is_empty()) {
        if let Some((key, value)) = pair.split_once('=') {
            map.insert(key.to_string(), value.replace("%40", "@").replace("%20", " "));
        }
    }
    map
}

fn text_field(body: &Value, query: &HashMap<String, String>, key: &str) -> String {
    body.get(key).and_then(Value::as_str).map(str::to_string)
        .or_else(|| query.get(key).cloned()).unwrap_or_default()
}

fn merged(mut result: Value) -> Value {
    let mut map = Map::new();
    map.insert("held".into(), json!(true));
    map.insert("service".into(), json!("family-mail"));
    if let Value::Object(inner) = result.take() {
        for (key, value) in inner { map.insert(key, value); }
    }
    Value::Object(map)
}

fn ok(result: Result<Value, String>) -> (u16, &'static str, String) {
    match result {
        Ok(value) => (200, "application/json", merged(value).to_string()),
        Err(refusal) => (400, "application/json", json!({"held": false, "refusal": refusal}).to_string()),
    }
}

pub fn dispatch(app: &App, method: &str, target: &str, raw_body: &str) -> (u16, &'static str, String) {
    let (path, query) = match target.split_once('?') {
        Some((path, query)) => (path, query_map(query)),
        None => (target, HashMap::new()),
    };
    let body: Value = if raw_body.trim().is_empty() { json!({}) }
        else { serde_json::from_str(raw_body).unwrap_or_else(|_| json!({})) };
    if matches!(path, "/" | "/mail" | "/pager" | "/index.html") {
        return (200, "text/html; charset=utf-8", pager::HTML.to_string());
    }
    let _guard = match app.lock.lock() { Ok(g) => g, Err(_) => return ok(Err("mail-lock-poisoned".into())) };
    match (method, path) {
        ("GET", "/health") => (200, "application/json", json!({
            "held": true, "service": "family-mail", "route": "health", "tls": "family-certs",
            "roster_digest": app.roster.digest, "addresses": app.roster.mailboxes.len(),
            "store": app.store,
        }).to_string()),
        ("GET", "/api/family-mail/addresses") => ok(Ok(json!({
            "roster_digest": app.roster.digest, "roster_path": app.roster.path,
            "addresses": app.roster.mailboxes,
        }))),
        ("GET", "/api/family-mail/verify") => ok(routes::verify_store(&app.store, &app.roster, &app.keys)),
        ("POST", "/api/family-mail/send") => {
            let from = text_field(&body, &query, "from");
            let to = text_field(&body, &query, "to");
            let subject = text_field(&body, &query, "subject");
            let text = text_field(&body, &query, "body");
            ok(delivery::send_mail(&app.store, &app.roster, &app.keys, &from, &to, &subject, &text))
        }
        ("POST", "/api/family-mail/receive") => {
            let member = text_field(&body, &query, "member");
            ok(delivery::receive_for(&app.store, &app.roster, &app.keys, &member))
        }
        ("POST", "/api/family-mail/list") | ("GET", "/api/family-mail/list") => {
            let member = text_field(&body, &query, "member");
            ok(routes::list_for(&app.store, &app.roster, &app.keys, &member))
        }
        ("POST", "/api/family-mail/read") | ("GET", "/api/family-mail/read") => {
            let member = text_field(&body, &query, "member");
            let id = text_field(&body, &query, "id");
            ok(routes::read_for(&app.store, &app.roster, &app.keys, &member, &id))
        }
        ("POST", "/api/family-mail/notices") | ("GET", "/api/family-mail/notices") => {
            let member = text_field(&body, &query, "member");
            ok(routes::notices_for(&app.store, &app.roster, &app.keys, &member))
        }
        _ => (404, "application/json", json!({"held": false, "refusal": "route-not-found", "path": path}).to_string()),
    }
}
