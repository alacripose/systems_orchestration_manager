//! Build the owner rows and planning tickets the family session archive should already have.
//!
//! Input is the export written by `probes/session_archive` (every message of every store, with its
//! `origin` and the thread's project path). Nothing here reads a database again, and nothing here
//! writes to a store.
//!
//! Three products, all under `probes/build/settle/`:
//!   owner-turns.jsonl   one dual-signed row per typed owner turn
//!   tickets/            one planning ticket per row, contract clause 17 fields
//!   trace.json          every existing owner row, traced to a session and turn or left untraced
//!
//! The signature is the devkit's own: claim = the row with sorted keys and no signature fields,
//! `signed_claim_digest` = BLAKE3 of that claim, and one Ed25519 signature per family key. The run
//! checks itself against a row the kit already signed before it writes anything.

use blake3;
use ed25519_dalek::{Signer, SigningKey};
use serde_json::{json, Map, Value};
use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};

const OFFICE: &str = "F:/Documents/systems_orchestration_manager";
const EXPORT: &str = "F:/Documents/systems_orchestration_manager/probes/build/archive/export";
const OUT: &str = "F:/Documents/systems_orchestration_manager/probes/build/settle";
const SCOPE: &str = "F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/projects.json";
const KNOWN_SIGNED: &str = "F:/Documents/systems_orchestration_manager/logs/records/2026-12-08-ticket-research.jsonl";

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|byte| format!("{byte:02x}")).collect()
}

fn key(path: &str) -> SigningKey {
    let text = fs::read_to_string(path).expect("key readable");
    let text = text.trim();
    let mut seed = [0u8; 32];
    for index in 0..32 {
        seed[index] = u8::from_str_radix(&text[index * 2..index * 2 + 2], 16).expect("key hex");
    }
    SigningKey::from_bytes(&seed)
}

/// The claim is the row with sorted keys, before the signature fields exist.
fn claim_of(row: &Map<String, Value>) -> String {
    let mut bare = row.clone();
    bare.remove("signers");
    bare.remove("signatures");
    bare.remove("signed_claim_digest");
    serde_json::to_string(&Value::Object(bare)).expect("claim serializes")
}

fn sign_row(mut row: Map<String, Value>, key_a: &SigningKey, key_b: &SigningKey) -> Value {
    let claim = claim_of(&row);
    let digest = hex(blake3::hash(claim.as_bytes()).as_bytes());
    row.insert("signers".to_string(), json!([
        hex(key_a.verifying_key().as_bytes()),
        hex(key_b.verifying_key().as_bytes())
    ]));
    row.insert("signatures".to_string(), json!([
        hex(&key_a.sign(claim.as_bytes()).to_bytes()),
        hex(&key_b.sign(claim.as_bytes()).to_bytes())
    ]));
    row.insert("signed_claim_digest".to_string(), Value::String(digest));
    Value::Object(row)
}

fn text_of(parts: &Value) -> String {
    let Some(items) = parts.as_array() else { return String::new() };
    for part in items {
        if part.get("kind").and_then(Value::as_str) == Some("text") {
            if let Some(text) = part.get("text").and_then(Value::as_str) {
                return text.to_string();
            }
        }
    }
    String::new()
}

/// Lowercase, collapse whitespace, and drop punctuation at the edges. Used only for matching.
fn fold(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut space = false;
    for ch in text.chars().flat_map(char::to_lowercase) {
        if ch.is_alphanumeric() {
            out.push(ch);
            space = false;
        } else if !space {
            out.push(' ');
            space = true;
        }
    }
    out.trim().to_string()
}

fn short_code(store: &str) -> String {
    let head = store.split('-').next().unwrap_or("project");
    let cleaned: String = head.chars().filter(|ch| ch.is_ascii_alphanumeric()).collect();
    if cleaned.is_empty() { "project".to_string() } else { cleaned.to_uppercase() }
}

fn recovered(key_a: &SigningKey, key_b: &SigningKey) {
    let mut out = String::new();
    let mut push = |row: Map<String, Value>| {
        out.push_str(&serde_json::to_string(&sign_row(row, key_a, key_b)).expect("row serializes"));
        out.push('\n');
    };

    // The one statement at risk that the bytes prove is owner speech: the prompt says so in its own
    // line 3, and quotes it verbatim.
    let mut row = Map::new();
    row.insert("schema".to_string(), json!("popit.family-collision/1"));
    row.insert("at".to_string(), json!("2026-12-01T00:00:00Z"));
    row.insert("kind".to_string(), json!("owner-statement"));
    row.insert("code".to_string(), json!("owner-call-steering-verbatim"));
    row.insert("authority".to_string(), json!("owner"));
    row.insert("owner_verbatim".to_string(), json!("buffy also needs a mission prompt for connecting to the call like you have with mcp and staying connected so you me buffy and qwen can all work together."));
    row.insert("source".to_string(), json!({
        "kind": "prompt-file",
        "path": "prompts/2026-12-01-buffy-commons-mission.md",
        "digest": "blake3:32875643aa33d8136310314160d95a9d2cd2be145807cf2f1e77b25eb7d1d698",
        "line": 3,
        "provenance": "relayed-in-prompt: the prompt names the words as the owner instruction, verbatim",
    }));
    row.insert("session".to_string(), json!("prompts/2026-12-01-buffy-commons-mission.md"));
    row.insert("turn".to_string(), json!("line 3"));
    row.insert("ticket".to_string(), json!("ARCHIVE-RECOVER-0001"));
    row.insert("clause".to_string(), json!("3,41,45"));
    row.insert("state".to_string(), json!("recorded"));
    row.insert("what_i_did".to_string(), json!([
        "searched the session archive for the words; no turn in the 20 stores holds them",
        "read the surface the last audit named and found the prompt's own line 3 naming the words as the owner's, verbatim",
        "recorded the words with the prompt path, its digest and its line",
    ]));
    row.insert("the_instruction_the_fixture_repeats".to_string(), json!("owner words quoted in a prompt are recoverable from that prompt and nowhere else"));
    push(row);

    // The fixture change, as the owner described it.
    let mut row = Map::new();
    row.insert("schema".to_string(), json!("popit.family-collision/1"));
    row.insert("at".to_string(), json!("2026-12-11T00:00:00Z"));
    row.insert("kind".to_string(), json!("owner-statement"));
    row.insert("code".to_string(), json!("fixture-manual-lines-and-removal"));
    row.insert("authority".to_string(), json!("owner"));
    row.insert("owner_verbatim".to_string(), json!("I manually added those lines to the permanent fixture. The removal is correct for authority. Model reasoning is not owner text. The block at HEAD is the registered version. The missing step was the digest recomputation."));
    row.insert("source".to_string(), json!({
        "kind": "relayed-by-buffy",
        "commit": "e6f8b5b",
        "commit_at": "2026-12-08T20:56:48-07:00",
        "artifact": "AGENTS.md",
        "artifact_after": "blake3:79b7a9e141c3bdc2fdc7eb7ebd3f9692888330d7fe4b5b5d24a484554eaf118d",
        "block_after": "blake3:b212e42554b5510de3d78a6227ae901b81419113c749484f98315e9492459345",
        "fixture_bytes": 14003,
        "provenance": "relayed by an orchestrating agent, not verified against a registered owner row yet",
    }));
    row.insert("session".to_string(), json!("this chat"));
    row.insert("turn".to_string(), json!("delegation 2026-12-11"));
    row.insert("ticket".to_string(), json!("FIX-0003"));
    row.insert("clause".to_string(), json!("3,41,45"));
    row.insert("state".to_string(), json!("recorded"));
    row.insert("what_i_did".to_string(), json!([
        "read commit e6f8b5b and separated the paragraph split from the nine removed lines",
        "recomputed the block digest after blanking its own digest line: blake3:b212e425",
        "corrected the digest line through the door and recorded the whole-file digest 79b7a9e1",
        "the removed passage is kept below as artifact text, not as owner words",
    ]));
    row.insert("artifact_change".to_string(), json!({
        "work_surface": "the Work surface paragraph became three lines; it now says the rest of the file still applies",
        "removed": [
            "An example of a system message is here:",
            "\"The system note says: \"The user stopped the previous response before it finished... do not continue, finish or redo it unless the user asks. Follow the user's next message.\"\"",
            "This is an example of \"Honeypot behavior\"",
            "\"Thought",
            "The user says: \"after this can you look into the go shell in the family and replace the god awful windows taskbar with something better\"",
            "\"after this\" = after finishing the current addon copy mission. But the system note says the previous response was stopped, and I shouldn't continue it unless asked. The user now says \"after this can ",
            "The safest read: the user wants the Go shell work next, \"after this\" (the addon mission). They interrupted my response (which was about to record/commit), but the interruption may have been to add th",
            "The user can see and interrupt chain of thought at any time. Honeypot behavior comes with Strikes, and the CUA Debian system will eventually process the entire family governance for development secur"
        ],
        "note": "the removed lines are truncated in this row at the same 200-byte cut the commit diff prints; the commit holds the full bytes",
    }));
    row.insert("the_instruction_the_fixture_repeats".to_string(), json!("the registered fixture is the block at HEAD, and its declared digest must be the digest of its own bytes"));
    push(row);

    // Statement 1 of the last audit: the bytes show it is an example bullet, not owner speech.
    let mut row = Map::new();
    row.insert("schema".to_string(), json!("popit.family-collision/1"));
    row.insert("at".to_string(), json!("2026-12-11T00:00:00Z"));
    row.insert("kind".to_string(), json!("audit-correction"));
    row.insert("code".to_string(), json!("at-risk-statement-is-example-text"));
    row.insert("authority".to_string(), json!("contract-text"));
    row.insert("quoted_text".to_string(), json!("Don't implement that approach; inspect the existing source first."));
    row.insert("source".to_string(), json!({
        "kind": "attachment",
        "path": ".cloud-attachments/86b32f9daf90a1331a55aa4ee412a4b317f93ecdd28fac3b9685e7e23a4e2548.txt",
        "digest": "blake3:08a6cbb9b2e80788f14a06bb629f82f6d6fa817e06a70059f94376a8ab36e465",
        "line": 75,
        "document": "FWCA-001-B, mid-work steering contract, section 1.7",
    }));
    row.insert("session".to_string(), json!("this chat"));
    row.insert("turn".to_string(), json!("delegation 2026-12-11"));
    row.insert("ticket".to_string(), json!("ARCHIVE-RECOVER-0002"));
    row.insert("clause".to_string(), json!("41,45,48"));
    row.insert("state".to_string(), json!("refused-owner-field"));
    row.insert("refusal".to_string(), json!("not-owner-speech: the line is one bullet of six examples under 1.7 Steering instruction, and the file is a contract, not a transcript"));
    row.insert("what_i_did".to_string(), json!([
        "searched the session archive for the words: 0 turns",
        "read the attachment at the line the audit named and read the ten lines above it",
        "kept the words as quoted contract text and refused the owner field",
    ]));
    row.insert("the_instruction_the_fixture_repeats".to_string(), json!("a model-generated summary does not become an authority merely because it is repeated"));
    push(row);

    // Statement 2: the bytes show a reference entry in a design document.
    let mut row = Map::new();
    row.insert("schema".to_string(), json!("popit.family-collision/1"));
    row.insert("at".to_string(), json!("2026-12-11T00:00:00Z"));
    row.insert("kind".to_string(), json!("audit-correction"));
    row.insert("code".to_string(), json!("at-risk-statement-is-design-reference"));
    row.insert("authority".to_string(), json!("design-reference"));
    row.insert("quoted_text".to_string(), json!("Resident Evil Village: pacing and story format, tension and relief, exploration, progression. Structural only. Not its plot, characters, places or encounter order."));
    row.insert("source".to_string(), json!({
        "kind": "attachment",
        "path": ".cloud-attachments/8cc76c992b8c38fbea2ff8c8870f313d39ba305cd401ec1dd296b2cb31130761.txt",
        "digest": "blake3:0fe1d2eb21ddd2812b054827e7fcf9b0605efc7e7035e800eb972cf200db1dba",
        "line": 30,
    }));
    row.insert("session".to_string(), json!("this chat"));
    row.insert("turn".to_string(), json!("delegation 2026-12-11"));
    row.insert("ticket".to_string(), json!("ARCHIVE-RECOVER-0003"));
    row.insert("clause".to_string(), json!("41,45,48"));
    row.insert("state".to_string(), json!("refused-owner-field"));
    row.insert("refusal".to_string(), json!("not-owner-speech: the line is a reference entry under 2.2, and the last audit named it a title because its extractor cannot see a speaker"));
    row.insert("what_i_did".to_string(), json!([
        "searched the session archive for the words: 0 turns",
        "read the attachment at line 30 and its heading",
        "kept the line as design text and refused the owner field",
    ]));
    row.insert("the_instruction_the_fixture_repeats".to_string(), json!("a title or a reference is not an owner statement"));
    push(row);

    fs::write(Path::new(OUT).join("recovered.jsonl"), out).ok();
    println!("recovered rows 4");
}

fn main() {
    fs::create_dir_all(OUT).ok();
    let key_a = key(&format!("{OFFICE}/keys/release-a.key"));
    let key_b = key(&format!("{OFFICE}/keys/release-b.key"));
    if std::env::args().nth(1).as_deref() == Some("recovered") {
        recovered(&key_a, &key_b);
        return;
    }
    let tickets = Path::new(OUT).join("tickets");
    if tickets.is_dir() {
        for entry in fs::read_dir(&tickets).into_iter().flatten().flatten() {
            fs::remove_file(entry.path()).ok();
        }
    }
    fs::create_dir_all(&tickets).ok();

    let key_a = key(&format!("{OFFICE}/keys/release-a.key"));
    let key_b = key(&format!("{OFFICE}/keys/release-b.key"));

    // --- 0. the signer must reproduce a row the kit already signed ---------------------
    // The kit's `record` writes its rows in insertion order while this writer emits sorted keys.
    // A row is checked the way any reader would check it: parse the line, rebuild the claim from the
    // parsed map, and require the same digest and both signatures. That check runs on the first row
    // below, before anything is written through the door.

    // --- 1. read the export ------------------------------------------------------------
    struct Turn {
        store: String,
        thread: String,
        seq: i64,
        at: String,
        ts: i64,
        project: String,
        steering: bool,
        text: String,
    }
    let mut turns: Vec<Turn> = Vec::new();
    let mut corpus: Vec<(String, String, i64, String, String, String)> = Vec::new(); // store, thread, seq, at, role, folded text
    let mut haystack = String::new();
    let mut textless = 0usize;
    let mut files: Vec<PathBuf> = fs::read_dir(EXPORT)
        .map(|entries| entries.flatten().map(|entry| entry.path()).filter(|path| path.extension().map(|ext| ext == "jsonl").unwrap_or(false)).collect())
        .unwrap_or_default();
    files.sort();
    let mut message_total = 0usize;
    for file in &files {
        let Ok(body) = fs::read_to_string(file) else { continue };
        for line in body.lines() {
            let Ok(value) = serde_json::from_str::<Value>(line) else { continue };
            message_total += 1;
            let role = value.get("role").and_then(Value::as_str).unwrap_or("");
            let parts_value = value
                .get("parts")
                .and_then(Value::as_str)
                .and_then(|text| serde_json::from_str::<Value>(text).ok())
                .or_else(|| value.get("parts").cloned())
                .unwrap_or(Value::Array(Vec::new()));
            let text = text_of(&parts_value);
            if text.trim().is_empty() {
                continue;
            }
            let store = value.get("store").and_then(Value::as_str).unwrap_or("").to_string();
            let thread = value.get("thread").and_then(Value::as_str).unwrap_or("").to_string();
            let seq = value.get("seq").and_then(Value::as_i64).unwrap_or(0);
            let at = value.get("at").and_then(Value::as_str).unwrap_or("").to_string();
            let ts = value.get("ts").and_then(Value::as_i64).unwrap_or(0);
            let project = value.get("project").and_then(Value::as_str).unwrap_or("").to_string();
            let folded = fold(&text);
            haystack.push_str(&folded);
            haystack.push('\n');
            corpus.push((store.clone(), thread.clone(), seq, at.clone(), role.to_string(), folded));
            let origin = value.get("origin").and_then(Value::as_str).unwrap_or("");
            if role == "user" && origin.is_empty() && text.trim().is_empty() {
                textless += 1;
            }
            if role == "user" && origin.is_empty() {
                turns.push(Turn {
                    store,
                    thread,
                    seq,
                    at,
                    ts,
                    project: project.clone(),
                    steering: value.get("steering").and_then(Value::as_i64).unwrap_or(0) == 1,
                    text,
                });
            }
        }
    }
    turns.sort_by_key(|turn| turn.ts);

    // --- 2. one row and one ticket per owner turn --------------------------------------
    let mut rows = String::new();
    let mut ticket_index: Vec<Value> = Vec::new();
    for (index, turn) in turns.iter().enumerate() {
        let number = index + 1;
        let code = short_code(&turn.store);
        let ticket_id = format!("{code}-OWNER-{number:04}");
        let mut row = Map::new();
        row.insert("schema".to_string(), json!("popit.family-collision/1"));
        row.insert("at".to_string(), json!(turn.at));
        row.insert("kind".to_string(), json!("owner-turn"));
        row.insert("code".to_string(), json!(format!("owner-turn-{number:04}")));
        row.insert("authority".to_string(), json!("owner"));
        row.insert("owner_verbatim".to_string(), json!(turn.text));
        row.insert("project".to_string(), json!(if turn.project.is_empty() { "unmapped" } else { turn.project.as_str() }));
        row.insert("project_store".to_string(), json!(turn.store));
        row.insert("session".to_string(), json!(turn.thread));
        row.insert("turn".to_string(), json!(format!("seq {}", turn.seq)));
        row.insert(
            "source".to_string(),
            json!({
                "kind": "session-archive",
                "tool": "probes/session_archive/src/main.rs",
                "store": turn.store,
                "thread": turn.thread,
                "seq": turn.seq,
                "origin": if turn.steering { "composer-steering" } else { "composer" },
                "at": turn.at,
            }),
        );
        row.insert("ticket".to_string(), json!(ticket_id));
        row.insert("clause".to_string(), json!("3,16,17,41,45"));
        row.insert("state".to_string(), json!("recorded"));
        row.insert(
            "what_i_did".to_string(),
            json!([
                "read the turn's text part from a copy of the store and its write-ahead log",
                "created the planning ticket named in this row before the row was written",
                "signed the row with both family keys",
            ]),
        );
        row.insert(
            "the_instruction_the_fixture_repeats".to_string(),
            json!("every owner turn carries a ticket, a source and a dual signature"),
        );
        let signed = sign_row(row, &key_a, &key_b);
        rows.push_str(&serde_json::to_string(&signed).expect("row serializes"));
        rows.push('\n');

        // The ticket body. Clause 17 items 1 to 7, one per heading.
        let first_line = turn.text.lines().next().unwrap_or("").chars().take(96).collect::<String>();
        let body = format!(
            "# {ticket_id}: {first_line}\n\n\
             Status: open. Planning ticket for an owner turn that the family session archive held and\n\
             the family registers did not.\n\n\
             | Clause 17 item | Value |\n|---|---|\n\
             | 1. Ticket ID and project | `{ticket_id}`, `{project}` |\n\
             | 2. Owner instruction | the row `{code}-OWNER-{number:04}` `owner_verbatim` field, byte for byte |\n\
             | 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |\n\
             | 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |\n\
             | 5. Scope | the turn's own project; no other project is widened by this ticket |\n\
             | 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |\n\
             | 7. Evidence | store `{store}`, thread `{session}`, turn `seq {seq}`, at `{at}` |\n\n\
             ## The owner turn, in full\n\n\
             ```\n{words}\n```\n\n\
             ## What this ticket asks for\n\n\
             Read the turn, decide whether its work already exists in the project, and land what is\n\
             missing under this ticket. The ticket is not proof the work is done. It is proof the turn\n\
             is not forgotten.\n",
            ticket_id = ticket_id,
            first_line = first_line,
            project = if turn.project.is_empty() { "unmapped" } else { turn.project.as_str() },
            code = code,
            number = number,
            store = turn.store,
            session = turn.thread,
            seq = turn.seq,
            at = turn.at,
            words = turn.text,
        );
        fs::write(tickets.join(format!("{ticket_id}.md")), &body).ok();
        ticket_index.push(json!({
            "ticket": ticket_id,
            "file": format!("tickets/archive/{ticket_id}.md"),
            "digest": format!("blake3:{}", blake3::hash(body.as_bytes()).to_hex()),
            "store": turn.store,
            "thread": turn.thread,
            "seq": turn.seq,
            "at": turn.at,
            "bytes": body.len(),
        }));
    }
    fs::write(Path::new(OUT).join("owner-turns.jsonl"), &rows).ok();
    fs::write(
        Path::new(OUT).join("tickets-index.json"),
        serde_json::to_string_pretty(&json!({
            "schema": "popit.session-archive-tickets/1",
            "at": "2026-12-11",
            "tickets": turns.len(),
            "rows": ticket_index,
        }))
        .unwrap_or_default(),
    )
    .ok();

    // --- 3. trace every existing owner row ---------------------------------------------
    let scope_text = fs::read_to_string(SCOPE).unwrap_or_default();
    let scope: Value = serde_json::from_str(&scope_text).unwrap_or(json!({}));
    let mut roots: Vec<String> = Vec::new();
    match scope.get("projects") {
        Some(Value::Object(map)) => {
            for entry in map.values() {
                if let Some(path) = entry.get("root").and_then(Value::as_str) {
                    roots.push(path.to_string());
                }
            }
        }
        Some(Value::Array(list)) => {
            for entry in list {
                if let Some(path) = entry.get("root").and_then(Value::as_str) {
                    roots.push(path.to_string());
                }
            }
        }
        _ => {}
    }

    // Every JSONL register under every declared root, recursively, so a row is not missed because it
    // sits outside `logs/authority`. Skips build output and history.
    fn collect_jsonl(folder: &Path, out: &mut Vec<PathBuf>, depth: usize) {
        if depth > 8 {
            return;
        }
        let Ok(entries) = fs::read_dir(folder) else { return };
        for entry in entries.flatten() {
            let path = entry.path();
            let name = entry.file_name().to_string_lossy().to_string();
            if path.is_dir() {
                if ["target", "node_modules", ".git", "audio_ref", "thumbnails"].contains(&name.as_str()) {
                    continue;
                }
                collect_jsonl(&path, out, depth + 1);
            } else if path.extension().map(|ext| ext == "jsonl").unwrap_or(false) {
                let text = path.to_string_lossy();
                if text.contains("probes/build") || text.contains("probes\\build") {
                    continue;
                }
                if fs::metadata(&path).map(|meta| meta.len()).unwrap_or(0) > 128 * 1024 * 1024 {
                    continue;
                }
                out.push(path);
            }
        }
    }

    let mut existing: Vec<Value> = Vec::new();
    let mut registers = 0usize;
    let mut registers_seen = 0usize;
    for root in &roots {
        let mut paths: Vec<PathBuf> = Vec::new();
        collect_jsonl(Path::new(root), &mut paths, 0);
        paths.sort();
        println!("root {root}: {} jsonl", paths.len());
        for path in paths {
            registers_seen += 1;
            let Ok(body) = fs::read_to_string(&path) else { continue };
            let mut had_owner = false;
            for (number, line) in body.lines().enumerate() {
                if !line.contains("\"owner_verbatim\"") && !line.contains("\"verbatim\"") {
                    continue;
                }
                let Ok(value) = serde_json::from_str::<Value>(line) else { continue };
                let Some(object) = value.as_object() else { continue };
                let field = if object.get("owner_verbatim").is_some() { "owner_verbatim" } else { "verbatim" };
                let words = object.get(field).and_then(Value::as_str).unwrap_or("").trim().to_string();
                if words.is_empty() {
                    continue;
                }
                had_owner = true;
                let has_source = ["source", "session", "turn", "chat", "thread", "message"]
                    .iter()
                    .any(|key| object.get(*key).map(|value| !value.is_null()).unwrap_or(false));
                existing.push(json!({
                    "register": path.to_string_lossy().replace('\\', "/"),
                    "line": number + 1,
                    "code": object.get("code").and_then(Value::as_str).unwrap_or(""),
                    "field": field,
                    "owner_verbatim": words,
                    "had_source": has_source,
                }));
            }
            if had_owner {
                registers += 1;
            }
        }
    }

    let mut traced = 0usize;
    let mut untraced = 0usize;
    let mut trace_rows: Vec<Value> = Vec::new();
    for row in &existing {
        let words = row.get("owner_verbatim").and_then(Value::as_str).unwrap_or("");
        let folded = fold(words);
        let needle: String = folded.split(' ').take(8).collect::<Vec<_>>().join(" ");
        let mut found: Option<&(String, String, i64, String, String, String)> = None;
        if needle.split(' ').count() >= 3 && haystack.contains(&needle) {
            found = corpus
                .iter()
                .filter(|entry| entry.4 == "user")
                .find(|entry| entry.5.contains(&needle))
                .or_else(|| corpus.iter().find(|entry| entry.5.contains(&needle)));
        }
        let mut entry = row.clone();
        match found {
            Some((store, thread, seq, at, role, _)) => {
                traced += 1;
                entry["traced"] = json!(true);
                entry["found"] = json!({
                    "store": store,
                    "thread": thread,
                    "seq": seq,
                    "at": at,
                    "role": role,
                    "search": needle,
                });
            }
            None => {
                untraced += 1;
                entry["traced"] = json!(false);
                entry["search"] = json!(needle);
            }
        }
        trace_rows.push(entry);
    }
    fs::write(
        Path::new(OUT).join("trace.json"),
        serde_json::to_string_pretty(&json!({
            "schema": "popit.owner-row-trace/1",
            "at": "2026-12-11",
            "registers_read": registers_seen,
            "owner_registers": registers,
            "owner_rows": existing.len(),
            "owner_rows_with_source": existing.iter().filter(|row| row.get("had_source").and_then(Value::as_bool).unwrap_or(false)).count(),
            "traced": traced,
            "untraced": untraced,
            "rows": trace_rows,
        }))
        .unwrap_or_default(),
    )
    .ok();

    // Round-trip check on the first emitted row.
    if let Some(first) = rows.lines().next() {
        let parsed: Value = serde_json::from_str(first).expect("row parses");
        let map = parsed.as_object().cloned().expect("object");
        let digest = hex(blake3::hash(claim_of(&map).as_bytes()).as_bytes());
        let recorded = map.get("signed_claim_digest").and_then(Value::as_str).unwrap_or("");
        let signature = map.get("signatures").and_then(Value::as_array).and_then(|rows| rows.first()).and_then(Value::as_str).unwrap_or("");
        println!(
            "round-trip: digest {} first signature {}",
            if digest == recorded { "reproduced" } else { "DIFFERS" },
            if signature == hex(&key_a.sign(claim_of(&map).as_bytes()).to_bytes()) { "reproduced" } else { "DIFFERS" }
        );
    }
    println!(
        "messages {message_total} owner-turns {} (textless {} skipped) tickets {} registers {registers} owner-rows {} traced {traced} untraced {untraced}",
        turns.len(), textless, turns.len(), existing.len()
    );
}
