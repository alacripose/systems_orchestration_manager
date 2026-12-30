//! `chat-read`: read one Freebuff thread's turns from the desktop app store, read-only.
//!
//! The desktop app keeps one SQLite database per project at
//! `<USERPROFILE>/.config/freebuff-desktop/projects/<project>/desktop-v2.db`. Its `threads` table
//! holds the thread row and its `messages` table holds the turns; `parts_json` is a JSON array of
//! `text`, `reasoning` and `tool` parts. This route opens every database with
//! `SQLITE_OPEN_READONLY` through the Windows system `winsqlite3.dll`, reads the thread row and
//! its ordered turns, and returns them as text. It never writes, creates, checkpoints or migrates
//! a store, and it makes no mirror of chat text anywhere.
//!
//! A thread executed in the cloud can have a row in `threads` and zero rows in `messages`. That
//! is reported by name, `chat-turns-not-local`, instead of an empty success.
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

/// Turns returned when `--limit` is not given.
pub const DEFAULT_LIMIT: usize = 20;
/// Most turns one read may return; a larger `--limit` is refused with `chat-limit-invalid`.
pub const MAX_LIMIT: usize = 200;
/// Most characters one turn's `text` may carry; the true length stays beside it.
pub const TURN_TEXT_CAP: usize = 200_000;

fn store_root() -> PathBuf {
    if let Ok(path) = std::env::var("DEVKIT_FREEBUFF_STORE") {
        if !path.trim().is_empty() {
            return PathBuf::from(path);
        }
    }
    let home = std::env::var("USERPROFILE")
        .or_else(|_| std::env::var("HOME"))
        .unwrap_or_default();
    PathBuf::from(home).join(".config/freebuff-desktop/projects")
}

/// Normalise a chat id. `cloud:` is accepted as a prefix because some callers spell cloud chats
/// that way; the stored id is the bare value.
pub fn clean_chat_id(raw: &str) -> Result<String, &'static str> {
    let trimmed = raw.trim();
    let bare = trimmed.strip_prefix("cloud:").unwrap_or(trimmed);
    if bare.is_empty() || bare.len() > 80 {
        return Err("chat-id-invalid");
    }
    if !bare.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_' || c == ':') {
        return Err("chat-id-invalid");
    }
    Ok(bare.to_string())
}

fn iso_from_ms(ms: i64) -> String {
    let seconds = if ms >= 0 { ms / 1000 } else { 0 };
    let days = seconds / 86_400;
    let rest = seconds % 86_400;
    let (hour, minute, second) = (rest / 3_600, (rest % 3_600) / 60, rest % 60);
    let z = days + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let mut year = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    if month <= 2 {
        year += 1;
    }
    format!("{year:04}-{month:02}-{day:02}T{hour:02}:{minute:02}:{second:02}Z")
}

/// The text of one turn from `parts_json`. Text parts are included and each tool part is marked
/// by its tool name; reasoning parts are left out. Unknown part kinds are skipped.
pub fn parts_text(parts_json: &str) -> String {
    let parsed: Value = serde_json::from_str(parts_json).unwrap_or(Value::Null);
    let mut out: Vec<String> = Vec::new();
    if let Value::Array(parts) = parsed {
        for part in parts {
            match part.get("kind").and_then(Value::as_str).unwrap_or("") {
                "text" => {
                    if let Some(text) = part.get("text").and_then(Value::as_str) {
                        out.push(text.to_string());
                    }
                }
                "tool" => {
                    if let Some(name) = part.get("toolName").and_then(Value::as_str) {
                        out.push(format!("[tool {name}]"));
                    }
                }
                _ => {}
            }
        }
    }
    out.join("\n")
}

/// Cap one turn's text at `cap` characters. Returns the text to send, the true character length of
/// the whole turn, and whether the cap cut it.
pub fn clip_text(text: &str, cap: usize) -> (String, usize, bool) {
    let true_chars = text.chars().count();
    if true_chars <= cap {
        (text.to_string(), true_chars, false)
    } else {
        (text.chars().take(cap).collect(), true_chars, true)
    }
}

/// Queue one commons row for this read and try a same-run flush. The row is queued under the
/// acting civilian exactly as every other door act does.
pub fn note_read(root: &Path, ticket: &str, chat: &str, answer: &Value) -> Value {
    let actor = crate::outbox::resolve_actor(root, ticket, "chat-read");
    let state_override = std::env::var("DEVKIT_OUTBOX_STATE").unwrap_or_default();
    let account_override = std::env::var("DEVKIT_OUTBOX_ACCOUNT").unwrap_or_default();
    let result = if answer.get("held").and_then(Value::as_bool) == Some(true) { "read" } else { "refused" };
    let refusal = answer.get("refusal").and_then(Value::as_str).unwrap_or("none");
    let turns = answer.get("turn_count").and_then(Value::as_u64).unwrap_or(0);
    let time = crate::utc_now_iso();
    let act = format!("chat-read result {result} refusal {refusal} ticket {ticket} chat {chat} turns {turns} at {time}");
    let row_id = crate::outbox::new_row_id("chat-read");
    let queued = crate::outbox::enqueue(root, &actor, &act, &row_id, &state_override);
    let row = queued.get("row").cloned().unwrap_or(Value::Null);
    let queued_ok = queued.get("held").and_then(Value::as_bool) == Some(true);
    let flush = if queued_ok {
        crate::outbox::flush_row(root, 5, &state_override, &account_override, &row_id)
    } else {
        json!({
            "held": false,
            "refusal": "outbox-row-not-queued",
            "detail": "the commons row was not queued, so no flush ran",
        })
    };
    json!({
        "held": queued_ok,
        "actor": actor,
        "row_id": row.get("row_id").cloned().unwrap_or(Value::String(row_id)),
        "row_time": row.get("time").cloned().unwrap_or(Value::Null),
        "state": queued.get("state").cloned().unwrap_or(Value::Null),
        "flush": flush,
    })
}

#[cfg(windows)]
mod sqlite {
    use super::*;
    use std::ffi::c_void;

    #[link(name = "kernel32")]
    extern "system" {
        fn LoadLibraryW(name: *const u16) -> *mut c_void;
        fn GetProcAddress(module: *mut c_void, name: *const u8) -> *mut c_void;
    }

    type OpenV2 = unsafe extern "C" fn(*const u8, *mut *mut c_void, i32, *const u8) -> i32;
    type Prepare = unsafe extern "C" fn(*mut c_void, *const u8, i32, *mut *mut c_void, *mut *const u8) -> i32;
    type Step = unsafe extern "C" fn(*mut c_void) -> i32;
    type ColumnText = unsafe extern "C" fn(*mut c_void, i32) -> *const u8;
    type ColumnInt64 = unsafe extern "C" fn(*mut c_void, i32) -> i64;
    type Finalize = unsafe extern "C" fn(*mut c_void) -> i32;
    type Close = unsafe extern "C" fn(*mut c_void) -> i32;
    type ErrMsg = unsafe extern "C" fn(*mut c_void) -> *const u8;

    struct Api {
        open_v2: OpenV2,
        prepare: Prepare,
        step: Step,
        column_text: ColumnText,
        column_int64: ColumnInt64,
        finalize: Finalize,
        close: Close,
        errmsg: ErrMsg,
    }

    fn wide(text: &str) -> Vec<u16> {
        text.encode_utf16().chain(std::iter::once(0)).collect()
    }

    fn symbol(module: *mut c_void, name: &str) -> Result<*mut c_void, String> {
        let mut with_nul = name.as_bytes().to_vec();
        with_nul.push(0);
        let address = unsafe { GetProcAddress(module, with_nul.as_ptr()) };
        if address.is_null() {
            Err(format!("winsqlite3 symbol absent: {name}"))
        } else {
            Ok(address)
        }
    }

    fn api() -> Result<Api, String> {
        let name = wide("winsqlite3.dll");
        let module = unsafe { LoadLibraryW(name.as_ptr()) };
        if module.is_null() {
            return Err("winsqlite3.dll could not be loaded".to_string());
        }
        unsafe fn take<T: Copy>(module: *mut c_void, name: &str) -> Result<T, String> {
            let address = symbol(module, name)?;
            Ok(std::mem::transmute_copy(&address))
        }
        Ok(Api {
            open_v2: unsafe { take(module, "sqlite3_open_v2")? },
            prepare: unsafe { take(module, "sqlite3_prepare_v2")? },
            step: unsafe { take(module, "sqlite3_step")? },
            column_text: unsafe { take(module, "sqlite3_column_text")? },
            column_int64: unsafe { take(module, "sqlite3_column_int64")? },
            finalize: unsafe { take(module, "sqlite3_finalize")? },
            close: unsafe { take(module, "sqlite3_close")? },
            errmsg: unsafe { take(module, "sqlite3_errmsg")? },
        })
    }

    fn err(api: &Api, db: *mut c_void) -> String {
        unsafe {
            let pointer = (api.errmsg)(db);
            if pointer.is_null() {
                "sqlite error".to_string()
            } else {
                std::ffi::CStr::from_ptr(pointer as *const std::ffi::c_char).to_string_lossy().to_string()
            }
        }
    }

    pub struct Row {
        pub seq: i64,
        pub role: String,
        pub origin: String,
        pub ts: i64,
        pub parts: String,
    }

    pub struct ThreadRow {
        pub id: String,
        pub project_path: String,
        pub title: String,
        pub status: String,
        pub execution_target: String,
    }

    fn col_text(api: &Api, stmt: *mut c_void, index: i32) -> String {
        unsafe {
            let pointer = (api.column_text)(stmt, index);
            if pointer.is_null() {
                String::new()
            } else {
                std::ffi::CStr::from_ptr(pointer as *const std::ffi::c_char).to_string_lossy().to_string()
            }
        }
    }

    /// Open one database read-only and read the thread row and its ordered turns. Returns
    /// `Ok(None)` when this database does not hold the thread.
    pub fn read_db(path: &Path, chat: &str) -> Result<Option<(ThreadRow, Vec<Row>)>, String> {
        let api = api()?;
        let mut file = path.to_string_lossy().as_bytes().to_vec();
        file.push(0);
        let mut db: *mut c_void = std::ptr::null_mut();
        let flags = 0x0000_0001; // SQLITE_OPEN_READONLY
        let opened = unsafe { (api.open_v2)(file.as_ptr(), &mut db, flags, std::ptr::null()) };
        if opened != 0 {
            let detail = err(&api, db);
            if !db.is_null() {
                unsafe { (api.close)(db) };
            }
            return Err(detail);
        }
        let mut thread: Option<ThreadRow> = None;
        let mut sql = format!(
            "SELECT id, project_path, title, status, execution_target FROM threads WHERE id = '{chat}' LIMIT 1"
        ).into_bytes();
        sql.push(0);
        let mut stmt: *mut c_void = std::ptr::null_mut();
        let rc = unsafe { (api.prepare)(db, sql.as_ptr(), -1, &mut stmt, std::ptr::null_mut()) };
        if rc == 0 && !stmt.is_null() {
            let step = unsafe { (api.step)(stmt) };
            if step == 100 {
                thread = Some(ThreadRow {
                    id: col_text(&api, stmt, 0),
                    project_path: col_text(&api, stmt, 1),
                    title: col_text(&api, stmt, 2),
                    status: col_text(&api, stmt, 3),
                    execution_target: col_text(&api, stmt, 4),
                });
            }
            unsafe { (api.finalize)(stmt) };
        } else if !stmt.is_null() {
            unsafe { (api.finalize)(stmt) };
        }
        let Some(thread) = thread else {
            unsafe { (api.close)(db) };
            return Ok(None);
        };
        let mut rows: Vec<Row> = Vec::new();
        let mut sql = format!(
            "SELECT seq, role, COALESCE(origin, ''), ts, parts_json FROM messages WHERE thread_id = '{chat}' ORDER BY seq ASC"
        ).into_bytes();
        sql.push(0);
        let mut stmt: *mut c_void = std::ptr::null_mut();
        let rc = unsafe { (api.prepare)(db, sql.as_ptr(), -1, &mut stmt, std::ptr::null_mut()) };
        if rc != 0 {
            let detail = err(&api, db);
            if !stmt.is_null() {
                unsafe { (api.finalize)(stmt) };
            }
            unsafe { (api.close)(db) };
            return Err(detail);
        }
        loop {
            let step = unsafe { (api.step)(stmt) };
            if step == 100 {
                rows.push(Row {
                    seq: unsafe { (api.column_int64)(stmt, 0) },
                    role: col_text(&api, stmt, 1),
                    origin: col_text(&api, stmt, 2),
                    ts: unsafe { (api.column_int64)(stmt, 3) },
                    parts: col_text(&api, stmt, 4),
                });
            } else {
                break;
            }
        }
        unsafe {
            (api.finalize)(stmt);
            (api.close)(db);
        }
        Ok(Some((thread, rows)))
    }
}

#[cfg(not(windows))]
mod sqlite {
    use super::*;
    pub struct Row {
        pub seq: i64,
        pub role: String,
        pub origin: String,
        pub ts: i64,
        pub parts: String,
    }
    pub struct ThreadRow {
        pub id: String,
        pub project_path: String,
        pub title: String,
        pub status: String,
        pub execution_target: String,
    }
    pub fn read_db(_path: &Path, _chat: &str) -> Result<Option<(ThreadRow, Vec<Row>)>, String> {
        Err("winsqlite3 is Windows-only".to_string())
    }
}

fn store_files(root: &Path) -> Vec<PathBuf> {
    let mut files: Vec<PathBuf> = Vec::new();
    let Ok(entries) = std::fs::read_dir(root) else {
        return files;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            let db = path.join("desktop-v2.db");
            if db.is_file() {
                files.push(db);
            }
        }
    }
    files.sort();
    files
}

/// Read one chat id from the desktop store. Read-only on every database. Returns `limit` turns
/// starting at `offset`; each turn's text is capped at `TURN_TEXT_CAP` characters.
pub fn read(raw_chat: &str, ticket: &str, limit: usize, offset: usize) -> Value {
    if limit > MAX_LIMIT {
        return json!({
            "held": false,
            "refusal": "chat-limit-invalid",
            "route": "chat-read",
            "chat": raw_chat,
            "limit": limit,
            "max_limit": MAX_LIMIT,
            "detail": "--limit must be from 1 to 200",
        });
    }
    let chat = match clean_chat_id(raw_chat) {
        Ok(id) => id,
        Err(refusal) => {
            return json!({
                "held": false,
                "refusal": refusal,
                "route": "chat-read",
                "chat": raw_chat,
                "detail": "a chat id holds letters, digits, '-', '_' or ':' only, up to 80 characters",
            });
        }
    };
    let root = store_root();
    let files = store_files(&root);
    if files.is_empty() {
        return json!({
            "held": false,
            "refusal": "chat-store-absent",
            "route": "chat-read",
            "chat": chat,
            "store_root": root.display().to_string(),
            "detail": "no desktop store was found under the Freebuff desktop projects folder",
        });
    }
    let mut scanned = 0usize;
    let mut errors: Vec<String> = Vec::new();
    for path in &files {
        scanned += 1;
        let found = match sqlite::read_db(path, &chat) {
            Ok(found) => found,
            Err(detail) => {
                errors.push(format!("{}: {detail}", path.display()));
                continue;
            }
        };
        let Some((thread, rows)) = found else { continue; };
        if rows.is_empty() {
            return json!({
                "held": false,
                "refusal": "chat-turns-not-local",
                "route": "chat-read",
                "chat": chat,
                "title": thread.title,
                "project_path": thread.project_path,
                "status": thread.status,
                "execution_target": thread.execution_target,
                "store": path.display().to_string(),
                "turn_count": 0,
                "returned_count": 0,
                "offset": offset,
                "limit": limit,
                "turns": [],
                "text": "",
                "detail": "the desktop store holds the thread row and no turn rows; cloud-executed threads keep their turns on the cloud account, not in this local store",
                "ticket": ticket,
            });
        }
        let total_turns = rows.len();
        let mut turns: Vec<Value> = Vec::new();
        let mut transcript: Vec<String> = Vec::new();
        let mut any_truncated = false;
        for row in rows.iter().skip(offset).take(limit) {
            let full = parts_text(&row.parts);
            let (text, true_chars, clipped) = clip_text(&full, TURN_TEXT_CAP);
            any_truncated |= clipped;
            transcript.push(format!("[{} {}] {}", row.seq, row.role, text));
            turns.push(json!({
                "seq": row.seq,
                "role": row.role,
                "origin": row.origin,
                "at": iso_from_ms(row.ts),
                "chars": true_chars,
                "returned_chars": text.chars().count(),
                "truncated": clipped,
                "text": text,
            }));
        }
        let returned_count = turns.len();
        return json!({
            "held": true,
            "refusal": Value::Null,
            "route": "chat-read",
            "chat": chat,
            "title": thread.title,
            "project_path": thread.project_path,
            "status": thread.status,
            "execution_target": thread.execution_target,
            "store": path.display().to_string(),
            "turn_count": total_turns,
            "returned_count": returned_count,
            "offset": offset,
            "limit": limit,
            "turn_text_cap": TURN_TEXT_CAP,
            "turns_truncated": any_truncated,
            "turns": turns,
            "text": transcript.join("\n"),
            "ticket": ticket,
            "at": crate::utc_now_iso(),
        });
    }
    json!({
        "held": false,
        "refusal": "chat-not-found",
        "route": "chat-read",
        "chat": chat,
        "store_root": root.display().to_string(),
        "stores_scanned": scanned,
        "store_errors": errors,
        "detail": "no desktop store holds a thread row with this chat id",
        "ticket": ticket,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_chat_id_is_checked_before_any_open() {
        assert_eq!(clean_chat_id(" 1fb42ce4-712b-4db5-adc7-54ad44ae2c29 "), Ok("1fb42ce4-712b-4db5-adc7-54ad44ae2c29".to_string()));
        assert_eq!(clean_chat_id("cloud:1fb42ce4-712b-4db5-adc7-54ad44ae2c29"), Ok("1fb42ce4-712b-4db5-adc7-54ad44ae2c29".to_string()));
        assert_eq!(clean_chat_id(""), Err("chat-id-invalid"));
        assert_eq!(clean_chat_id("x' OR 1=1"), Err("chat-id-invalid"));
    }

    #[test]
    fn parts_text_reads_text_and_tool_names_without_reasoning() {
        let parts = r#"[
            {"kind":"text","text":"hello"},
            {"kind":"reasoning","text":"thinking"},
            {"kind":"tool","toolName":"read_file","input":{}},
            {"kind":"other","text":"skipped"}
        ]"#;
        assert_eq!(parts_text(parts), "hello\n[tool read_file]");
        assert_eq!(parts_text("not json"), "");
    }

    #[test]
    fn clip_text_caps_and_keeps_the_true_length() {
        let long = "a".repeat(TURN_TEXT_CAP + 7);
        let (text, true_chars, clipped) = clip_text(&long, TURN_TEXT_CAP);
        assert!(clipped);
        assert_eq!(true_chars, TURN_TEXT_CAP + 7);
        assert_eq!(text.chars().count(), TURN_TEXT_CAP);
        let (same, len, cut) = clip_text("short", TURN_TEXT_CAP);
        assert_eq!((same.as_str(), len, cut), ("short", 5, false));
    }

    #[test]
    fn an_unknown_id_is_refused_on_real_store_when_present() {
        let root = store_root();
        if !root.is_dir() {
            return;
        }
        let answer = read("00000000-0000-0000-0000-000000000000", "T-BUFFY-0054", DEFAULT_LIMIT, 0);
        assert_eq!(answer["held"].as_bool(), Some(false));
        assert!(matches!(answer["refusal"].as_str(), Some("chat-not-found") | Some("chat-store-absent")));
    }

    #[test]
    fn a_limit_above_the_cap_is_refused_before_any_open() {
        let answer = read("1fb42ce4-712b-4db5-adc7-54ad44ae2c29", "T-BUFFY-0054", MAX_LIMIT + 1, 0);
        assert_eq!(answer["held"].as_bool(), Some(false));
        assert_eq!(answer["refusal"].as_str(), Some("chat-limit-invalid"));
        assert_eq!(answer["max_limit"].as_u64(), Some(MAX_LIMIT as u64));
        assert_eq!(MAX_LIMIT, 200);
        assert_eq!(DEFAULT_LIMIT, 20);
    }

    #[test]
    fn iso_from_ms_is_utc() {
        assert_eq!(iso_from_ms(0), "1970-01-01T00:00:00Z");
    }
}
