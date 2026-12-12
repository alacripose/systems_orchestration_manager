//! The recursive size: one act answers what a disk question used to need by hand.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};
use super::parts::*;
pub fn size(path: &str, ticket: &str) -> Value {
    if ticket.trim().is_empty() || !ticket.contains("@") {
        return refused("life-ticket-absent", "a size is an act and needs a ticket with its project");
    }
    let root = text_of(&PathBuf::from(ROOT));
    let target = if path.is_empty() { PathBuf::from(ROOT) } else if path.contains(":") { PathBuf::from(path) } else { Path::new(ROOT).join(path) };
    let full = text_of(&target);
    if full != root && !full.starts_with(&format!("{root}/")) {
        return refused("size-path-outside", &format!("{full} is outside {root}"));
    }
    if !target.is_dir() {
        return refused("size-path-absent", &format!("{full} is not a directory"));
    }
    let mut bytes = 0u64; let mut files = 0u64; let mut dirs = 0u64;
    let mut names: Vec<String> = Vec::new();
    let mut stack = vec![target.clone()];
    while let Some(p) = stack.pop() {
        if let Ok(es) = std::fs::read_dir(&p) { for e in es.flatten() {
            let m = match e.metadata() { Ok(m) => m, Err(_) => continue };
            if m.is_dir() { dirs += 1; stack.push(e.path()) }
            else { files += 1; bytes += m.len(); names.push(text_of(&e.path())) }
        }}
    }
    names.sort();
    let mut hasher = blake3::Hasher::new();
    for name in &names { hasher.update(name.as_bytes()); }
    let digest = format!("blake3:{}", hasher.finalize().to_hex());
    json!({ "held": true, "refusal": Value::Null, "path": full, "bytes": bytes,
        "files": files, "dirs": dirs, "digest": digest, "ticket": ticket })
}
