//! T-SABLE-0094: the door shell route for a civilian's own cursor session.
//! One named action, no command string: `read` or `list` through act, then a
//! Basement Chat commons row under the caller's own account and key.

use serde_json::{json, Value};
use std::path::PathBuf;

fn canonical_actor(agent: &str) -> Option<String> {
    let root = PathBuf::from(crate::act::office());
    let text = std::fs::read_to_string(root.join("orchestration-devkit").join("roster.json")).ok()?;
    let roster: Value = serde_json::from_str(&text).ok()?;
    let wanted = agent.trim().to_lowercase();
    if wanted.is_empty() {
        return None;
    }
    let entries = roster
        .get("members")
        .and_then(|v| v.as_array())
        .or_else(|| roster.as_array())?;
    for entry in entries {
        let key = entry.get("key").and_then(|v| v.as_str()).unwrap_or("");
        let name = entry.get("name").and_then(|v| v.as_str()).unwrap_or("");
        if key.to_lowercase() == wanted || name.to_lowercase() == wanted {
            return Some(if key.is_empty() { name.to_lowercase() } else { key.to_lowercase() });
        }
    }
    None
}

pub fn run(agent: &str, action: &str, path: &str, ticket: &str) -> Value {
    let root = PathBuf::from(crate::act::office());
    if ticket.trim().is_empty() {
        return json!({ "held": false, "route": "shell", "refusal": "act-not-ticketed",
            "detail": "shell is an act and needs a ticket" });
    }
    if path.trim().is_empty() {
        return json!({ "held": false, "route": "shell", "refusal": "shell-path-required",
            "detail": "shell needs a path for the named action", "ticket": ticket });
    }
    let actor = match canonical_actor(agent) {
        Some(found) => found,
        None => return json!({ "held": false, "route": "shell", "refusal": "shell-actor-unknown",
            "detail": format!("'{agent}' is not a civilian key or name in the roster"),
            "ticket": ticket }),
    };
    let verb = match action.trim() {
        "read" => "read",
        "list" => "list",
        other => return json!({ "held": false, "route": "shell", "refusal": "shell-action-unknown",
            "detail": format!("shell action '{other}' is not one of: read, list"),
            "agent": actor, "ticket": ticket }),
    };
    let result = if verb == "read" {
        crate::act::read(path, ticket)
    } else {
        crate::act::list(path, ticket)
    };
    let action_held = result.get("held").and_then(|v| v.as_bool()) == Some(true);
    let outcome = if action_held {
        "held".to_string()
    } else {
        result.get("refusal").and_then(|v| v.as_str()).unwrap_or("refused").to_string()
    };
    let ticket_id = ticket.split_whitespace().next().unwrap_or(ticket);
    let row_act = format!("door shell action {} path {} ticket {} result {}", verb, path, ticket_id, outcome);
    let row_id = crate::outbox::new_row_id("shell");
    let queued = crate::outbox::enqueue(&root, &actor, &row_act, &row_id, "");
    let queued_ok = queued.get("held").and_then(|v| v.as_bool()) == Some(true);
    let flush = if queued_ok {
        crate::outbox::flush_row(&root, 8, "", "", &row_id)
    } else {
        json!({ "held": false, "refusal": "not-queued" })
    };
    let landed = flush.get("held").and_then(|v| v.as_bool()) == Some(true)
        && flush.get("sent").and_then(|v| v.as_u64()).unwrap_or(0) >= 1;
    json!({
        "held": action_held && queued_ok && landed,
        "route": "shell",
        "agent": actor,
        "action": verb,
        "path": path,
        "action_held": action_held,
        "result": result,
        "commons": {
            "account": format!("private/commons/{}.json", actor),
            "row_id": row_id,
            "act": row_act,
            "queued": queued,
            "flush": flush,
            "landed": landed,
        },
        "ticket": ticket
    })
}
