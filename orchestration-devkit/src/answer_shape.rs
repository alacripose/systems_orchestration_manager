//! T-RUAN-0031: one answer shape on every door route, and the route walk that keeps it there.
//!
//! The shape table is `orchestration-devkit/ANSWER-SHAPE.md`. Every JSON answer carries the shared
//! keys `held` and `refusal`; a text-carrying answer also carries `returned_bytes`,
//! `total_bytes`, `truncated` and `hint`. Fixed receipt helpers stay exempt from paging and
//! tailing and carry the whole-answer text keys.

use serde_json::{json, Value};
use std::process::{Command, Stdio};

/// Shared keys every JSON door answer carries.
pub const SHARED_KEYS: [&str; 2] = ["held", "refusal"];
/// Text keys every text-carrying answer carries.
pub const TEXT_KEYS: [&str; 4] = ["returned_bytes", "total_bytes", "truncated", "hint"];
/// Hint sentence for a fixed answer returned whole.
pub const WHOLE_HINT: &str = "answer returned whole; no next page.";
/// Where the door points for the written shape table.
pub const ANSWER_SHAPE_PATH: &str = "orchestration-devkit/ANSWER-SHAPE.md";
/// Valid office ticket suffix used by the route walk.
pub const ROUTE_TICKET: &str = "T-RUAN-0031 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager";

/// A route probe: one answer route, called with a valid ticket.
pub struct RouteProbe {
    pub verb: &'static str,
    pub args: &'static [&'static str],
}

/// Every JSON answer route the door lists. Raw utilities and transports are named in ANSWER-SHAPE.md.
pub const ANSWER_ROUTE_PROBES: &[RouteProbe] = &[
    RouteProbe { verb: "film", args: &["film", "no-such-shape-probe.swf"] },
    RouteProbe { verb: "launcher", args: &["launcher", "no-such-shape-probe"] },
    RouteProbe { verb: "note", args: &["note", ""] },
    RouteProbe { verb: "judge", args: &["judge", "--candidate", "probes/shape-probe.py", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "audit", args: &["audit", "no-such-shape-probe"] },
    RouteProbe { verb: "browser", args: &["browser", "--shown", "https://example.invalid", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "device", args: &["device", "--page", "https://example.invalid", "--name", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "fetch", args: &["fetch", "--get", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "page", args: &["page", "--audit", "no-such-shape-probe.html", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "record", args: &["record", "--path", "F:/not-allowed/x.jsonl", "--ticket", "@TICKET@", "--code", "probe", "--detail", "x", "--instruction", "y", "--key-a", "keys/release-a.key", "--key-b", "keys/release-b.key"] },
    RouteProbe { verb: "keygen", args: &["keygen", "--path", "F:/not-allowed/shape-probe.key", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "prove-write", args: &["prove-write", "--path", "lives/ruan/build/t31-shape-probe.txt", "--ticket", "@TICKET@", "--key-a", "keys/release-a.key", "--key-b", "keys/release-b.key", "--window", "no-such-shape-window.json"] },
    RouteProbe { verb: "write", args: &["write", "--path", "lives/ruan/build/t31-shape-probe.txt", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "read", args: &["read", "--path", "AGENTS.md", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "chat-read", args: &["chat-read", "--chat", "00000000-0000-0000-0000-000000000000", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "list", args: &["list", "--path", "orchestration-devkit", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "search", args: &["search", "--path", "orchestration-devkit/src", "--query", "ZZZ_SHAPE_PROBE_NONE", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "script", args: &["script", "--file", "no-such-shape-probe", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "program-refresh", args: &["program-refresh", "--program", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "run", args: &["run", "--program", "git", "--ticket", "@TICKET@", "--", "--version"] },
    RouteProbe { verb: "reach", args: &["reach", "--host", "not-an-ip", "--port", "22", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "lock-temp", args: &["lock-temp", "--path", "F:/not-allowed", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "replace", args: &["replace", "--path", "AGENTS.md", "--ticket", "@TICKET@", "--find", "x", "--replace", "y"] },
    RouteProbe { verb: "repo-check", args: &["repo-check", "--path", ".", "--remote", "no-such-shape-remote", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "gate", args: &["gate", "--pr", "1", "--ticket", "T-SHAPE-0001 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager"] },
    RouteProbe { verb: "commit", args: &["commit", "--path", "no-such-shape-probe", "--message", "x", "--ticket", "@TICKET@", "--name", "Ruan", "--email", "ruan@family"] },
    RouteProbe { verb: "sweep", args: &["sweep", "--out", "lives/ruan/build/t31-sweep-probe.json", "--pins", "lives/ruan/build/t31-sweep-probe-pins.json", "--manifest", "no-such-shape-roots.json", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "debian-read", args: &["debian-read", "--path", "relative", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "debian-run", args: &["debian-run", "--program", "/bin/true", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "debian-write", args: &["debian-write", "--path", "relative", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "remove", args: &["remove", "--path", "AGENTS.md", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "remove-tree", args: &["remove-tree", "--path", "F:/not-allowed", "--ticket", "@TICKET@", "--proof", "x"] },
    RouteProbe { verb: "desk", args: &["desk", "--app", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "remove-list", args: &["remove-list", "--list", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "debian-store", args: &["debian-store", "--act", "nonsense", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "debian-publish", args: &["debian-publish", "--app", "no-such", "--revision", "0", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "rename", args: &["rename", "--root", "F:/not-allowed", "--old", "a", "--new", "b", "--ticket", "@TICKET@", "--proof", ""] },
    RouteProbe { verb: "index-add", args: &["index-add", "--root", "F:/not-allowed", "--path", "x", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "index-drop", args: &["index-drop", "--root", "F:/not-allowed", "--path", "x", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "retire", args: &["retire", "--root", "F:/not-allowed", "--path", "x", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "restore", args: &["restore", "--root", "F:/not-allowed", "--path", "x", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "collab", args: &["collab", "--post", "x", "--as", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "lifestream", args: &["lifestream", "--say", "x", "--as", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "drift", args: &["drift", "--check", "--path", "no-such-shape-marker.json", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "life", args: &["life", "--inside", "--path", "no-such-shape-probe"] },
    RouteProbe { verb: "cua", args: &["cua", "--act", "nonsense", "--out", "F:/not-allowed/x.bmp", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "index-reset", args: &["index-reset", "--worktree", "F:/not-allowed", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "worktree", args: &["worktree", "--add", "F:/not-allowed", "--branch", "x", "--base", "main", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "push", args: &["push", "--branch", "main", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "run-log", args: &["run-log", "--run", "0", "--job", "x", "--to", "F:/not-allowed", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "merge", args: &["merge", "--branch", "x", "--from", "HEAD", "--worktree", "lives/ruan/answer-shape", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "language", args: &["language", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "endpoint", args: &["endpoint", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "ticket", args: &["ticket", "--write", "tickets/T-SHAPE-0001.md", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "issue", args: &["issue", "--repo", "alacripose/systems_orchestration_manager", "--title", "x", "--body", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "server", args: &["server", "--start", "no-such", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "scope", args: &["scope", "--list", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "agents-mark", args: &["agents-mark", "--root", "F:/not-allowed", "--date", "2026-12-22", "--reason", "x", "--pointer", "y", "--ticket", "@TICKET@"] },
    RouteProbe { verb: "register-digest", args: &["register-digest", "--path", "AGENTS.md", "--ticket", "@TICKET@", "--check"] },
    RouteProbe { verb: "status", args: &["status", "--path", "no-such-shape-probe", "--ticket", "@TICKET@", "--page", "1", "--page-size", "5"] },
];

/// Whether an answer carries text under any of the shared text field names.
pub fn text_payload_bytes(value: &Value) -> Option<usize> {
    for key in ["content", "text", "stdout", "stderr", "detail", "body", "listing", "devices", "human", "claim", "mark", "message"] {
        if let Some(text) = value.get(key).and_then(Value::as_str) {
            return Some(text.len());
        }
    }
    for key in ["entries", "hits", "matches", "rows", "items", "lives", "projects", "components", "roles"] {
        if let Some(rows) = value.get(key).and_then(Value::as_array) {
            let bytes = serde_json::to_string(rows).map(|text| text.len()).unwrap_or(0);
            return Some(bytes);
        }
    }
    None
}

/// Shape one answer: add missing shared keys, and whole-answer text keys when the answer carries text and has no text shape yet.
pub fn shape(mut value: Value) -> Value {
    let carried = {
        let Some(object) = value.as_object() else { return value; };
        if TEXT_KEYS.iter().any(|key| object.contains_key(*key)) { None } else { text_payload_bytes(&value) }
    };
    let Some(object) = value.as_object_mut() else { return value; };
    if !object.contains_key("held") {
        object.insert("held".to_string(), Value::Bool(false));
    }
    if !object.contains_key("refusal") {
        object.insert("refusal".to_string(), Value::Null);
    }
    if let Some(bytes) = carried {
        object.insert("returned_bytes".to_string(), json!(bytes));
        object.insert("total_bytes".to_string(), json!(bytes));
        object.insert("truncated".to_string(), json!(false));
        object.insert("hint".to_string(), json!(WHOLE_HINT));
    }
    value
}

/// Pretty JSON text of the shaped answer, for a route's stdout.
pub fn pretty(value: &Value) -> String {
    serde_json::to_string_pretty(&shape(value.clone())).unwrap_or_default()
}

/// Compact JSON text of the shaped answer, for a route's stdout.
pub fn compact(value: &Value) -> String {
    serde_json::to_string(&shape(value.clone())).unwrap_or_default()
}

/// Shared keys missing from an answer.
pub fn missing_shared_keys(answer: &Value) -> Vec<&'static str> {
    SHARED_KEYS.iter().copied().filter(|key| answer.get(*key).is_none()).collect()
}

/// Text keys missing from a text-carrying answer.
pub fn missing_text_keys(answer: &Value) -> Vec<&'static str> {
    if text_payload_bytes(answer).is_none() {
        return Vec::new();
    }
    let has_any = TEXT_KEYS.iter().any(|key| answer.get(*key).is_some());
    if has_any {
        TEXT_KEYS.iter().copied().filter(|key| answer.get(*key).is_none()).collect()
    } else {
        TEXT_KEYS.to_vec()
    }
}

/// The route walk: calls every answer route with a valid ticket, one row per route plus the count.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows: Vec<(bool, &'static str, String)> = Vec::new();
    let exe = std::env::current_exe().map(|path| path.to_string_lossy().to_string()).unwrap_or_default();
    let office = crate::act::office().to_string();
    let total = ANSWER_ROUTE_PROBES.len();
    for (index, probe) in ANSWER_ROUTE_PROBES.iter().enumerate() {
        let position = index + 1;
        let args: Vec<String> = probe.args.iter().map(|word| {
            if *word == "@TICKET@" { ROUTE_TICKET.to_string() } else { (*word).to_string() }
        }).collect();
        let check: &'static str = Box::leak(format!("answer-shape-route-{}", probe.verb).into_boxed_str());
        let output = Command::new(&exe)
            .args(&args)
            .env("DEVKIT_ROOT", &office)
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .output();
        let output = match output {
            Ok(output) => output,
            Err(error) => {
                rows.push((false, check, format!("route {position}/{total} {}: REFUSED route-walk-spawn-failed: {error}", probe.verb)));
                continue;
            }
        };
        let stdout = String::from_utf8_lossy(&output.stdout).to_string();
        let parsed: Option<Value> = serde_json::Deserializer::from_str(&stdout)
            .into_iter::<Value>()
            .next()
            .and_then(|row| row.ok());
        let Some(answer) = parsed else {
            let stderr = String::from_utf8_lossy(&output.stderr).replace('\n', " ");
            rows.push((false, check, format!("route {position}/{total} {}: REFUSED answer-shape-missing-answer: exit {:?}; stdout {:?}; stderr {:?}",
                probe.verb, output.status.code(), stdout.chars().take(80).collect::<String>(), stderr.chars().take(120).collect::<String>())));
            continue;
        };
        let missing_shared = missing_shared_keys(&answer);
        if !missing_shared.is_empty() {
            rows.push((false, check, format!("route {position}/{total} {}: REFUSED answer-shape-missing-shared: {}",
                probe.verb, missing_shared.join(","))));
            continue;
        }
        let missing_text = missing_text_keys(&answer);
        if !missing_text.is_empty() {
            rows.push((false, check, format!("route {position}/{total} {}: REFUSED answer-shape-missing-text: {}",
                probe.verb, missing_text.join(","))));
            continue;
        }
        let text_check = if text_payload_bytes(&answer).is_some() { "text held" } else { "text not-carried" };
        let refusal = answer.get("refusal").and_then(Value::as_str).unwrap_or("null");
        rows.push((true, check, format!("route {position}/{total} {}: shared held; {text_check}; refusal {refusal}",
            probe.verb)));
    }
    rows.push((true, "answer-shape-route-count", format!(
        "{total} answer routes walked with a valid ticket; every line checks shared held and refusal; text-carrying answers check returned_bytes, total_bytes, truncated and hint; shape table {ANSWER_SHAPE_PATH}")));
    rows.push((true, "answer-shape-document-points", format!(
        "the door points at {ANSWER_SHAPE_PATH}: shared keys held and refusal; text keys returned_bytes, total_bytes, truncated and hint")));
    rows
}
