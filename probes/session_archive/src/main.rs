//! Read the family session archive, every store, with its WAL.
//!
//! The archive is the Freebuff desktop store set named by `probes/freebuff_store_probe.py` line 3
//! (`~/.config/freebuff-desktop/projects`) and read correctly by `probes/buffy_transcript.py`
//! lines 60-63: copy `desktop-v2.db`, `-wal` and `-shm` together, then open the copy, because a
//! read-only open of the main file does not replay the write-ahead log.
//!
//! Python is not an execution surface in this office, so this performs the same read in Rust. It
//! links the Windows SQLite library that ships with the operating system. It writes copies and
//! exports under `probes/build/archive/` on F:. It changes no store.
//!
//! Modes:
//!   schema            tables and columns for every store
//!   census            stores, threads, messages, user turns, date range
//!   export            one NDJSON per store: every message row, text and tool names
//!   owners <query>    case-insensitive substring search over every text part

use blake3;
use std::ffi::{CStr, CString};
use std::fs;
use std::os::raw::{c_char, c_int, c_void};
use std::path::{Path, PathBuf};

type Db = *mut c_void;
type Stmt = *mut c_void;

#[link(name = "winsqlite3")]
extern "system" {
    fn sqlite3_open_v2(filename: *const c_char, db: *mut Db, flags: c_int, vfs: *const c_char) -> c_int;
    fn sqlite3_close(db: Db) -> c_int;
    fn sqlite3_prepare_v2(db: Db, sql: *const c_char, n: c_int, stmt: *mut Stmt, tail: *mut *const c_char) -> c_int;
    fn sqlite3_step(stmt: Stmt) -> c_int;
    fn sqlite3_column_text(stmt: Stmt, col: c_int) -> *const c_char;
    fn sqlite3_column_int64(stmt: Stmt, col: c_int) -> i64;
    fn sqlite3_column_count(stmt: Stmt) -> c_int;
    fn sqlite3_column_name(stmt: Stmt, col: c_int) -> *const c_char;
    fn sqlite3_finalize(stmt: Stmt) -> c_int;
    fn sqlite3_errmsg(db: Db) -> *const c_char;
    fn sqlite3_busy_timeout(db: Db, ms: c_int) -> c_int;
}

const OPEN_READWRITE: c_int = 2;
const ROW: c_int = 100;

const HOME_ARCHIVE: &str = "C:/Users/ala/.config/freebuff-desktop/projects";
const SCRATCH: &str = "F:/Documents/systems_orchestration_manager/probes/build/archive";

fn text_of(stmt: Stmt, column: c_int) -> String {
    unsafe {
        let pointer = sqlite3_column_text(stmt, column);
        if pointer.is_null() {
            return String::new();
        }
        CStr::from_ptr(pointer).to_string_lossy().to_string()
    }
}

struct Store {
    db: Db,
}

impl Drop for Store {
    fn drop(&mut self) {
        unsafe {
            sqlite3_close(self.db);
        }
    }
}

impl Store {
    fn open(path: &Path) -> Result<Store, String> {
        let name = CString::new(path.to_string_lossy().as_bytes()).map_err(|error| error.to_string())?;
        let mut db: Db = std::ptr::null_mut();
        let code = unsafe { sqlite3_open_v2(name.as_ptr(), &mut db, OPEN_READWRITE, std::ptr::null()) };
        if code != 0 {
            let message = unsafe {
                let pointer = sqlite3_errmsg(db);
                if pointer.is_null() { "open failed".to_string() } else { CStr::from_ptr(pointer).to_string_lossy().to_string() }
            };
            return Err(format!("sqlite-open-failed: {message}"));
        }
        unsafe { sqlite3_busy_timeout(db, 4000) };
        Ok(Store { db })
    }

    fn rows(&self, sql: &str) -> Result<Vec<Vec<String>>, String> {
        let query = CString::new(sql).map_err(|error| error.to_string())?;
        let mut stmt: Stmt = std::ptr::null_mut();
        let code = unsafe { sqlite3_prepare_v2(self.db, query.as_ptr(), -1, &mut stmt, std::ptr::null_mut()) };
        if code != 0 {
            let message = unsafe { CStr::from_ptr(sqlite3_errmsg(self.db)).to_string_lossy().to_string() };
            return Err(format!("sqlite-prepare-failed: {message} :: {sql}"));
        }
        let mut out = Vec::new();
        loop {
            let step = unsafe { sqlite3_step(stmt) };
            if step != ROW {
                break;
            }
            let count = unsafe { sqlite3_column_count(stmt) };
            let mut row = Vec::new();
            for index in 0..count {
                row.push(text_of(stmt, index));
            }
            out.push(row);
        }
        unsafe { sqlite3_finalize(stmt) };
        Ok(out)
    }
}

fn scratch_copy(name: &str) -> Result<PathBuf, String> {
    let folder = PathBuf::from(SCRATCH).join(name);
    fs::create_dir_all(&folder).map_err(|error| format!("scratch-unwritable: {error}"))?;
    for suffix in ["desktop-v2.db", "desktop-v2.db-wal", "desktop-v2.db-shm"] {
        let source = PathBuf::from(HOME_ARCHIVE).join(name).join(suffix);
        if source.is_file() {
            let target = folder.join(suffix);
            // Always a fresh copy: a session that is live right now grows its WAL between runs, and a
            // stale copy is the exact failure this reader exists to avoid.
            fs::copy(&source, &target).map_err(|error| format!("copy-failed: {error}"))?;
        }
    }
    Ok(folder.join("desktop-v2.db"))
}

fn stores() -> Vec<String> {
    let mut out = Vec::new();
    if let Ok(entries) = fs::read_dir(HOME_ARCHIVE) {
        for entry in entries.flatten() {
            if entry.path().is_dir() {
                if let Some(name) = entry.file_name().to_str() {
                    out.push(name.to_string());
                }
            }
        }
    }
    out.sort();
    out
}

fn esc(value: &str) -> String {
    let mut out = String::with_capacity(value.len() + 8);
    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => {}
            '\t' => out.push(' '),
            c if (c as u32) < 0x20 => out.push(' '),
            c => out.push(c),
        }
    }
    out
}

fn iso(ms: i64) -> String {
    if ms <= 0 {
        return String::new();
    }
    let seconds = ms / 1000;
    let days = seconds / 86_400;
    let rem = seconds % 86_400;
    let hour = rem / 3600;
    let minute = (rem % 3600) / 60;
    let second = rem % 60;
    // Civil-from-days, days since 1970-01-01.
    let z = days + 719_468;
    let era = z / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = if m <= 2 { y + 1 } else { y };
    format!("{year:04}-{m:02}-{d:02}T{hour:02}:{minute:02}:{second:02}Z")
}

/// Decode one JSON string literal starting at `start` (the index of the opening quote).
fn json_string(chars: &[char], start: usize) -> (String, usize) {
    let mut out = String::new();
    let mut index = start + 1;
    while index < chars.len() {
        let ch = chars[index];
        if ch == '"' {
            return (out, index + 1);
        }
        if ch == '\\' {
            index += 1;
            if index >= chars.len() {
                break;
            }
            match chars[index] {
                'n' => out.push('\n'),
                't' => out.push('\t'),
                'r' => out.push('\r'),
                'b' => out.push('\u{8}'),
                'f' => out.push('\u{c}'),
                'u' => {
                    let hex: String = chars.get(index + 1..index + 5).unwrap_or(&[]).iter().collect();
                    if let Ok(code) = u32::from_str_radix(&hex, 16) {
                        if let Some(decoded) = char::from_u32(code) {
                            out.push(decoded);
                        }
                    }
                    index += 4;
                }
                other => out.push(other),
            }
            index += 1;
            continue;
        }
        out.push(ch);
        index += 1;
    }
    (out, index)
}

/// Every `kind` value in a parts array, deduplicated in order.
fn part_kinds(parts: &str) -> String {
    let chars: Vec<char> = parts.chars().collect();
    let mut kinds: Vec<String> = Vec::new();
    let mut index = 0usize;
    while index + 8 < chars.len() {
        if chars[index] == '"' && chars[index + 1..].starts_with(&['k', 'i', 'n', 'd', '"', ':', '"']) {
            let (kind, next) = json_string(&chars, index + 7);
            if !kind.is_empty() && !kinds.contains(&kind) {
                kinds.push(kind);
            }
            index = next;
            continue;
        }
        index += 1;
    }
    kinds.join(",")
}

/// The text of the first text part, whole. Escapes are decoded, so the bytes are the owner's words.
fn first_text(parts: &str) -> String {
    let chars: Vec<char> = parts.chars().collect();
    let mut index = 0usize;
    while index + 8 < chars.len() {
        if chars[index] == '"' && chars[index + 1..].starts_with(&['k', 'i', 'n', 'd', '"', ':', '"']) {
            let (kind, next) = json_string(&chars, index + 7);
            if kind == "text" {
                let mut probe = next;
                while probe + 7 < chars.len() {
                    if chars[probe] == '"' && chars[probe + 1..].starts_with(&['t', 'e', 'x', 't', '"', ':', '"']) {
                        let (text, _) = json_string(&chars, probe + 7);
                        return text;
                    }
                    probe += 1;
                }
            }
            index = next;
            continue;
        }
        index += 1;
    }
    String::new()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mode = args.first().map(String::as_str).unwrap_or("census");
    let names = stores();
    fs::create_dir_all(SCRATCH).ok();

    match mode {
        "schema" => {
            for name in &names {
                let Ok(path) = scratch_copy(name) else { continue };
                let Ok(store) = Store::open(&path) else { continue };
                let tables = store.rows("select name, sql from sqlite_master where type='table' order by name").unwrap_or_default();
                println!("== {name}");
                for row in tables {
                    let sql = row.get(1).cloned().unwrap_or_default();
                    println!("  {} :: {}", row.first().cloned().unwrap_or_default(), sql.chars().take(1600).collect::<String>());
                }
            }
        }
        "census" => {
            let mut stores_total = 0usize;
            let mut threads_total = 0i64;
            let mut messages_total = 0i64;
            let mut user_total = 0i64;
            let mut earliest = i64::MAX;
            let mut latest = 0i64;
            let mut rows_out = Vec::new();
            for name in &names {
                let Ok(path) = scratch_copy(name) else {
                    rows_out.push(format!("{{\"store\":\"{}\",\"state\":\"copy-failed\"}}", esc(name)));
                    continue;
                };
                let Ok(store) = Store::open(&path) else {
                    rows_out.push(format!("{{\"store\":\"{}\",\"state\":\"open-failed\"}}", esc(name)));
                    continue;
                };
                let count = |sql: &str| -> i64 {
                    store.rows(sql).ok().and_then(|rows| rows.first().and_then(|row| row.first().cloned())).and_then(|value| value.parse().ok()).unwrap_or(0)
                };
                let threads = count("select count(*) from threads");
                let messages = count("select count(*) from messages");
                let users = count("select count(*) from messages where role='user'");
                let low = count("select coalesce(min(ts),0) from messages");
                let high = count("select coalesce(max(ts),0) from messages");
                if messages > 0 {
                    earliest = earliest.min(low);
                    latest = latest.max(high);
                }
                stores_total += 1;
                threads_total += threads;
                messages_total += messages;
                user_total += users;
                rows_out.push(format!(
                    "{{\"store\":\"{}\",\"threads\":{},\"messages\":{},\"user_messages\":{},\"first\":\"{}\",\"last\":\"{}\"}}",
                    esc(name), threads, messages, users, iso(low), iso(high)
                ));
            }
            println!("{{\"schema\":\"popit.session-archive-census/1\",\"stores\":{stores_total},\"threads\":{threads_total},\"messages\":{messages_total},\"user_messages\":{user_total},\"first\":\"{}\",\"last\":\"{}\",\"rows\":[{}]}}",
                iso(if earliest == i64::MAX { 0 } else { earliest }), iso(latest), rows_out.join(","));
        }
        "export" => {
            let folder = PathBuf::from(SCRATCH).join("export");
            fs::create_dir_all(&folder).ok();
            let mut total = 0usize;
            for name in &names {
                let Ok(path) = scratch_copy(name) else { continue };
                let Ok(store) = Store::open(&path) else { continue };
                let Ok(rows) = store.rows(
                    "select m.seq, m.thread_id, m.role, m.ts, m.parts_json, coalesce(t.title,''), \
                     coalesce(m.origin,''), m.steering, coalesce(t.project_path,'') \
                     from messages m left join threads t on t.id = m.thread_id order by m.seq",
                ) else { continue };
                let mut body = String::new();
                for row in &rows {
                    let seq = row.first().cloned().unwrap_or_default();
                    let thread = row.get(1).cloned().unwrap_or_default();
                    let role = row.get(2).cloned().unwrap_or_default();
                    let ts = row.get(3).cloned().unwrap_or_default().parse::<i64>().unwrap_or(0);
                    let parts = row.get(4).cloned().unwrap_or_default();
                    let title = row.get(5).cloned().unwrap_or_default();
                    let origin = row.get(6).cloned().unwrap_or_default();
                    let steering = row.get(7).cloned().unwrap_or_default();
                    let project = row.get(8).cloned().unwrap_or_default();
                    let digest = format!("blake3:{}", blake3::hash(parts.as_bytes()).to_hex());
                    body.push_str(&format!(
                        "{{\"store\":\"{}\",\"seq\":{},\"thread\":\"{}\",\"role\":\"{}\",\"ts\":{},\"at\":\"{}\",\"title\":\"{}\",\"origin\":\"{}\",\"steering\":{},\"project\":\"{}\",\"parts_digest\":\"{}\",\"parts\":\"{}\"}}\n",
                        esc(name), seq, esc(&thread), esc(&role), ts, iso(ts), esc(&title), esc(&origin), if steering == "1" { 1 } else { 0 }, esc(&project), digest, esc(&parts)
                    ));
                    total += 1;
                }
                let file = folder.join(format!("{name}.jsonl"));
                fs::write(&file, body).ok();
                println!("{} rows {}", name, rows.len());
            }
            println!("total {total}");
        }
        "samples" => {
            // Ten typed user turns and six program-sent ones, text part only, so the origin rule can
            // be checked against the words rather than assumed.
            let mut typed = 0usize;
            let mut sent = 0usize;
            for name in &names {
                let Ok(path) = scratch_copy(name) else { continue };
                let Ok(store) = Store::open(&path) else { continue };
                let Ok(rows) = store.rows(
                    "select seq, coalesce(origin,'-'), ts, parts_json from messages where role='user' order by seq",
                ) else { continue };
                for row in rows {
                    let origin = row.get(1).cloned().unwrap_or_default();
                    let parts = row.get(3).cloned().unwrap_or_default();
                    let at = row.get(2).cloned().unwrap_or_default();
                    let text = first_text(&parts);
                    if text.is_empty() {
                        continue;
                    }
                    if origin == "-" && typed < 10 {
                        typed += 1;
                        println!("[typed {}] {} seq={} at={} :: {}", typed, name, row.first().cloned().unwrap_or_default(), iso(at.parse().unwrap_or(0)), text.chars().take(300).collect::<String>());
                    }
                    if !origin.is_empty() && origin != "-" && sent < 6 {
                        sent += 1;
                        println!("[program {}] {} seq={} origin={} :: {}", sent, name, row.first().cloned().unwrap_or_default(), origin, text.chars().take(300).collect::<String>());
                    }
                }
            }
        }
        "parts" => {
            let mut counts: std::collections::BTreeMap<String, usize> = std::collections::BTreeMap::new();
            for name in &names {
                let Ok(path) = scratch_copy(name) else { continue };
                let Ok(store) = Store::open(&path) else { continue };
                let Ok(rows) = store.rows("select coalesce(origin,'-'), parts_json from messages where role='user'") else { continue };
                for row in rows {
                    let origin = row.first().cloned().unwrap_or_default();
                    let parts = row.get(1).cloned().unwrap_or_default();
                    let key = format!("origin={origin} parts={}", part_kinds(&parts));
                    *counts.entry(key).or_insert(0) += 1;
                }
            }
            for (key, value) in counts {
                println!("{value:6} {key}");
            }
        }
        "origins" => {
            let mut total = 0i64;
            for name in &names {
                let Ok(path) = scratch_copy(name) else { continue };
                let Ok(store) = Store::open(&path) else { continue };
                let Ok(rows) = store.rows(
                    "select role, coalesce(origin,'-'), steering, count(*), min(ts), max(ts) \
                     from messages group by role, origin, steering order by count(*) desc",
                ) else { continue };
                println!("== {name}");
                for row in rows {
                    let count = row.get(3).cloned().unwrap_or_default().parse::<i64>().unwrap_or(0);
                    total += count;
                    println!(
                        "   role={} origin={} steering={} count={} {} .. {}",
                        row.first().cloned().unwrap_or_default(),
                        row.get(1).cloned().unwrap_or_default(),
                        row.get(2).cloned().unwrap_or_default(),
                        count,
                        iso(row.get(4).cloned().unwrap_or_default().parse().unwrap_or(0)),
                        iso(row.get(5).cloned().unwrap_or_default().parse().unwrap_or(0))
                    );
                }
            }
            println!("total {total}");
        }
        "turn" => {
            // Print one message whole by store and seq: turn <store> <seq>
            let name = args.get(1).cloned().unwrap_or_default();
            let seq = args.get(2).cloned().unwrap_or_default();
            let Ok(path) = scratch_copy(&name) else { return };
            let Ok(store) = Store::open(&path) else { return };
            let sql = format!(
                "select m.seq, m.thread_id, m.role, coalesce(m.origin,'-'), m.steering, m.ts, coalesce(t.title,''), m.parts_json \
                 from messages m left join threads t on t.id=m.thread_id where m.seq={seq}"
            );
            if let Ok(rows) = store.rows(&sql) {
                for row in rows {
                    println!("store={name} seq={} thread={} role={} origin={} steering={} at={} title={}",
                        row.first().cloned().unwrap_or_default(), row.get(1).cloned().unwrap_or_default(),
                        row.get(2).cloned().unwrap_or_default(), row.get(3).cloned().unwrap_or_default(),
                        row.get(4).cloned().unwrap_or_default(),
                        iso(row.get(5).cloned().unwrap_or_default().parse().unwrap_or(0)),
                        row.get(6).cloned().unwrap_or_default());
                    println!("parts: {}", row.get(7).cloned().unwrap_or_default());
                }
            }
        }
        "owners" => {
            let needle = args.get(1).cloned().unwrap_or_default().to_lowercase();
            if needle.is_empty() {
                eprintln!("usage: session-archive owners <substring>");
                return;
            }
            for name in &names {
                let Ok(path) = scratch_copy(name) else { continue };
                let Ok(store) = Store::open(&path) else { continue };
                let Ok(rows) = store.rows(
                    "select m.seq, m.thread_id, m.role, m.ts, m.parts_json from messages m order by m.seq",
                ) else { continue };
                for row in rows {
                    let parts = row.get(4).cloned().unwrap_or_default();
                    if parts.to_lowercase().contains(&needle) {
                        println!(
                            "{} seq={} thread={} role={} at={} head={}",
                            name,
                            row.first().cloned().unwrap_or_default(),
                            row.get(1).cloned().unwrap_or_default(),
                            row.get(2).cloned().unwrap_or_default(),
                            iso(row.get(3).cloned().unwrap_or_default().parse().unwrap_or(0)),
                            parts.chars().take(200).collect::<String>()
                        );
                    }
                }
            }
        }
        other => eprintln!("unknown mode {other}"),
    }
}
