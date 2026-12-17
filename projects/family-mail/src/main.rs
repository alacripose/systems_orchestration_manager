//! Family-internal civilian mail provider: signed store, TLS routes, pager, CLI.
mod api;
mod commands;
mod delivery;
mod envelope;
mod pager;
mod roster;
mod routes;
mod server;
mod store;
mod transport;

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use serde_json::json;

use crate::store::FamilyKeys;

pub struct App {
    pub store: String,
    pub roster: roster::Roster,
    pub keys: FamilyKeys,
    pub lock: Mutex<()>,
}

pub struct Config {
    pub store: String,
    pub roster_path: String,
    pub office: String,
    pub keys_dir: String,
    pub certs_dir: String,
    pub addr: String,
    pub port: u16,
    pub url: String,
}

impl Config {
    pub fn from_flags(flags: &HashMap<String, String>) -> Self {
        let office = flags.get("office").cloned()
            .unwrap_or_else(|| "F:/Documents/systems_orchestration_manager".to_string());
        let keys_dir = flags.get("keys").cloned().unwrap_or_else(|| format!("{office}/keys"));
        let certs_dir = flags.get("certs").cloned().unwrap_or_else(|| format!("{keys_dir}/certs"));
        let roster_path = flags.get("roster").cloned()
            .unwrap_or_else(|| format!("{office}/orchestration-devkit/roster.json"));
        let store = flags.get("store").cloned().unwrap_or_default();
        let addr = flags.get("addr").cloned().unwrap_or_else(|| "127.0.0.1".to_string());
        let port = flags.get("port").and_then(|v| v.parse().ok()).unwrap_or(8743u16);
        let url = flags.get("url").cloned().unwrap_or_default();
        Config { store, roster_path, office, keys_dir, certs_dir, addr, port, url }
    }

    pub fn cert_path(&self, flags: &HashMap<String, String>, flag: &str, file: &str) -> String {
        flags.get(flag).cloned().unwrap_or_else(|| format!("{}/{file}", self.certs_dir))
    }
}

fn build_app(cfg: &Config) -> App {
    let roster = match roster::load(&cfg.roster_path, &cfg.office) {
        Ok(roster) => roster,
        Err(refusal) => commands::fail(refusal),
    };
    let keys = match FamilyKeys::load(&cfg.keys_dir) {
        Ok(keys) => keys,
        Err(refusal) => commands::fail(refusal),
    };
    App { store: cfg.store.clone(), roster, keys, lock: Mutex::new(()) }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut flags: HashMap<String, String> = HashMap::new();
    let mut command = String::new();
    let mut index = 0;
    while index < args.len() {
        let arg = &args[index];
        if let Some(key) = arg.strip_prefix("--") {
            let value = args.get(index + 1).cloned().unwrap_or_default();
            flags.insert(key.to_string(), value);
            index += 2;
        } else {
            if command.is_empty() { command = arg.clone(); }
            index += 1;
        }
    }
    let cfg = Config::from_flags(&flags);
    if command.is_empty() || command == "help" {
        println!("{}", json!({
            "service": "family-mail",
            "usage": "family-mail [--store path] [--roster path] [--office path] [--keys dir] [--certs dir] [--url https://host:port] <addresses|send|receive|list|read|notices|verify|serve|selftest> [--from name --to name --subject text --body text --member name --id msg-id]"
        }));
        return;
    }
    if command == "serve" {
        if cfg.store.is_empty() { commands::fail("store-flag-absent".into()); }
        let app = Arc::new(build_app(&cfg));
        let cert = cfg.cert_path(&flags, "cert", "desktop.pem");
        let key = cfg.cert_path(&flags, "key", "desktop.key");
        let ca = cfg.cert_path(&flags, "ca", "ca.pem");
        if let Err(refusal) = server::serve(app, &cfg.addr, cfg.port, &cert, &key, &ca) {
            commands::fail(refusal);
        }
        return;
    }
    if !cfg.url.is_empty() && command != "selftest" {
        let value = commands::remote(&cfg, &flags, &command);
        println!("{value}");
        return;
    }
    if cfg.store.is_empty() { commands::fail("store-flag-absent".into()); }
    let app = build_app(&cfg);
    let result = if command == "selftest" { commands::selftest(&app) }
        else { commands::local(&app, &flags, &command) };
    match result {
        Ok(value) => {
            let mut merged = json!({"held": true, "service": "family-mail"});
            if let (Some(target), serde_json::Value::Object(inner)) = (merged.as_object_mut(), value) {
                for (key, val) in inner { target.insert(key, val); }
            }
            println!("{merged}");
        }
        Err(refusal) => commands::fail(refusal),
    }
}
