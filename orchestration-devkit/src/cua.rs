//! A screen act as an act of this door: headless, with a receipt.
//!
//! The door opens no window. `cua --act shot` reads the machine's visible surface through the desktop
//! device context, writes one image into the declared project and answers with its digest, its size
//! and the ticket that asked for it. A driver can then see what the machine shows without a viewer, a
//! screenshot tool or a temp file, which is what lets a driver take work over instead of a subagent
//! doing it by hand.
//!
//! `cua --act page` runs one kept page-act probe through the declared `cua-gater.exe` program. It takes
//! the probe name, ticket and proof; the probe file declares the page, the moves, the frames and the
//! receipt. The door checks the proof, refuses a headed or on-screen plan before launch, stops the run
//! at the bounded limit, and records a row for every call. A page that is not readable or a browser
//! that shows a window is refused with the page act's own names.
//!
//! Every refusal is named: `cua-act-unknown`, `cua-out-absent`, `cua-screen-failed`,
//! `cua-image-too-large`, `window-refused`, `page-act-failed`, `run-timed-out`, and
//! `life-path-outside` from the life guard when a life is named.

use serde_json::{json, Value};
use std::path::{Path, PathBuf};

/// The largest image a receipt will carry, so a wrong call cannot fill the disk.
const MAX_BYTES: usize = 64 * 1024 * 1024;

pub fn refused(code: &str, detail: impl Into<String>) -> Value {
    json!({ "held": false, "code": code, "refusal": code, "detail": detail.into() })
}

#[cfg(windows)]
mod win {
    use std::ffi::c_void;
    #[link(name = "user32")]
    extern "system" {
        pub fn GetDC(hwnd: *mut c_void) -> *mut c_void;
        pub fn ReleaseDC(hwnd: *mut c_void, hdc: *mut c_void) -> i32;
        pub fn GetSystemMetrics(index: i32) -> i32;
    }
    #[link(name = "gdi32")]
    extern "system" {
        pub fn CreateCompatibleDC(hdc: *mut c_void) -> *mut c_void;
        pub fn CreateCompatibleBitmap(hdc: *mut c_void, width: i32, height: i32) -> *mut c_void;
        pub fn SelectObject(hdc: *mut c_void, object: *mut c_void) -> *mut c_void;
        pub fn BitBlt(dst: *mut c_void, x: i32, y: i32, w: i32, h: i32, src: *mut c_void,
                      sx: i32, sy: i32, rop: u32) -> i32;
        pub fn GetDIBits(hdc: *mut c_void, bitmap: *mut c_void, start: u32, lines: u32,
                         bits: *mut c_void, info: *mut BitmapInfo, usage: u32) -> i32;
        pub fn DeleteObject(object: *mut c_void) -> i32;
        pub fn DeleteDC(hdc: *mut c_void) -> i32;
    }
    #[repr(C)]
    pub struct BitmapInfoHeader {
        pub size: u32,
        pub width: i32,
        pub height: i32,
        pub planes: u16,
        pub bit_count: u16,
        pub compression: u32,
        pub size_image: u32,
        pub x_pels: i32,
        pub y_pels: i32,
        pub colors_used: u32,
        pub colors_important: u32,
    }
    #[repr(C)]
    pub struct BitmapInfo {
        pub header: BitmapInfoHeader,
        pub colors: [u32; 3],
    }
}

/// Read the visible desktop once. Returns the width, the height and the pixels top-down in BGR.
#[cfg(windows)]
fn grab() -> Result<(i32, i32, Vec<u8>), String> {
    const SM_CXSCREEN: i32 = 0;
    const SM_CYSCREEN: i32 = 1;
    const SRCCOPY: u32 = 0x00CC_0020;
    const DIB_RGB_COLORS: u32 = 0;
    unsafe {
        let width = win::GetSystemMetrics(SM_CXSCREEN);
        let height = win::GetSystemMetrics(SM_CYSCREEN);
        if width <= 0 || height <= 0 {
            return Err(format!("the screen reports {width} by {height}"));
        }
        let screen = win::GetDC(std::ptr::null_mut());
        if screen.is_null() {
            return Err("GetDC returned no device context".to_string());
        }
        let memory = win::CreateCompatibleDC(screen);
        let bitmap = win::CreateCompatibleBitmap(screen, width, height);
        if memory.is_null() || bitmap.is_null() {
            win::ReleaseDC(std::ptr::null_mut(), screen);
            return Err("the device context or the bitmap could not be made".to_string());
        }
        let previous = win::SelectObject(memory, bitmap);
        let copied = win::BitBlt(memory, 0, 0, width, height, screen, 0, 0, SRCCOPY);
        let stride = ((width * 3 + 3) / 4) * 4;
        let mut pixels = vec![0u8; (stride * height) as usize];
        let mut info = win::BitmapInfo {
            header: win::BitmapInfoHeader {
                size: std::mem::size_of::<win::BitmapInfoHeader>() as u32,
                width,
                height: -height,
                planes: 1,
                bit_count: 24,
                compression: 0,
                size_image: pixels.len() as u32,
                x_pels: 0,
                y_pels: 0,
                colors_used: 0,
                colors_important: 0,
            },
            colors: [0; 3],
        };
        let lines = win::GetDIBits(memory, bitmap, 0, height as u32,
                                   pixels.as_mut_ptr() as *mut std::ffi::c_void,
                                   &mut info, DIB_RGB_COLORS);
        win::SelectObject(memory, previous);
        win::DeleteObject(bitmap);
        win::DeleteDC(memory);
        win::ReleaseDC(std::ptr::null_mut(), screen);
        if copied == 0 {
            return Err("BitBlt copied nothing".to_string());
        }
        if lines == 0 {
            return Err("GetDIBits read no lines".to_string());
        }
        Ok((width, height, pixels))
    }
}

#[cfg(not(windows))]
fn grab() -> Result<(i32, i32, Vec<u8>), String> {
    Err("this door is built for Windows; there is no other screen route here".to_string())
}

/// A 24-bit BMP: a file header, a bitmap info header and the rows as they came.
fn bmp(width: i32, height: i32, pixels: &[u8]) -> Vec<u8> {
    let stride = ((width * 3 + 3) / 4) * 4;
    let size = stride * height;
    let mut out = Vec::with_capacity(54 + size as usize);
    out.extend_from_slice(b"BM");
    out.extend_from_slice(&(54u32 + size as u32).to_le_bytes());
    out.extend_from_slice(&0u16.to_le_bytes());
    out.extend_from_slice(&0u16.to_le_bytes());
    out.extend_from_slice(&54u32.to_le_bytes());
    out.extend_from_slice(&40u32.to_le_bytes());
    out.extend_from_slice(&width.to_le_bytes());
    out.extend_from_slice(&height.to_le_bytes());
    out.extend_from_slice(&1u16.to_le_bytes());
    out.extend_from_slice(&24u16.to_le_bytes());
    out.extend_from_slice(&0u32.to_le_bytes());
    out.extend_from_slice(&(size as u32).to_le_bytes());
    out.extend_from_slice(&2835i32.to_le_bytes());
    out.extend_from_slice(&2835i32.to_le_bytes());
    out.extend_from_slice(&0u32.to_le_bytes());
    out.extend_from_slice(&0u32.to_le_bytes());
    out.extend_from_slice(pixels);
    out
}

/// The page act target from T-BUFFY-0046: a page run should report under 3000 ms.
pub const PAGE_TARGET_MS: u64 = 3000;
/// The door stops a page act that runs past this limit, so a stuck browser cannot hold the route.
pub const PAGE_TIMEOUT_MS: u64 = 120_000;
const PAGE_PROGRAM: &str = "cua-gater.exe";

/// The only probes the door's page route may run. A name outside this list is refused before any probe
/// declaration is read or any browser starts.
const PAGE_PROBES: &[&str] = &["page_act", "page_act_missing", "page_act_warm"];

/// One screen act. `--act shot` reads the screen; `--act page` has its own function below.
pub fn act(kind: &str, out: &str, ticket: &str) -> Value {
    if kind != "shot" {
        return refused("cua-act-unknown", format!("{kind} is not a screen act; the acts are: shot, page"));
    }
    if out.trim().is_empty() {
        return refused("cua-out-absent", "a screen act writes one image; name it with --out");
    }
    // Absolute is not enough. The image is an artifact of this project, so it lies under the declared
    // root; a path outside every root is refused here and never reaches the screen.
    let project = crate::act::office().replace('\\', "/");
    let spelling = out.replace('\\', "/");
    if !Path::new(out).is_absolute() || !spelling.starts_with(&project) {
        return refused("cua-out-absent", format!("{out}: the image path must be inside {project}"));
    }
    let started = std::time::Instant::now();
    let (width, height, pixels) = match grab() {
        Ok(shot) => shot,
        Err(detail) => return refused("cua-screen-failed", detail),
    };
    let bytes = bmp(width, height, &pixels);
    if bytes.len() > MAX_BYTES {
        return refused("cua-image-too-large", format!("{} bytes is over the ceiling", bytes.len()));
    }
    let digest = format!("blake3:{}", blake3::hash(&bytes).to_hex());
    if let Some(parent) = Path::new(out).parent() {
        if !parent.as_os_str().is_empty() {
            if let Err(error) = std::fs::create_dir_all(parent) {
                return refused("cua-out-absent", format!("{}: {error}", parent.display()));
            }
        }
    }
    let written = match std::fs::write(out, &bytes) {
        Ok(()) => bytes.len(),
        Err(error) => return refused("cua-out-absent", format!("{out}: {error}")),
    };
    json!({
        "held": true,
        "refusal": Value::Null,
        "act": kind,
        "out": out,
        "bytes": written,
        "digest": digest,
        "width": width,
        "height": height,
        "ticket": ticket,
        "window_opened": false,
        "took_ms": started.elapsed().as_millis() as u64,
    })
}

/// Read the JSON block of a kept probe under `probes/`, the same declaration `cua-gater` performs.
fn probe_declaration(office: &str, probe: &str) -> Result<Value, String> {
    if probe.is_empty() || probe.len() > 64
        || !probe.chars().all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-')
    {
        return Err(format!("probe name {probe:?} holds letters, digits, '_' or '-' only"));
    }
    let path = Path::new(office).join("probes").join(format!("{probe}.rs"));
    let text = std::fs::read_to_string(&path)
        .map_err(|error| format!("{}: {error}", path.display()))?;
    let marker = "/* probe";
    let start = text.match_indices(marker)
        .find(|(index, _)| *index == 0 || text.as_bytes()[index - 1] == b'\n')
        .map(|(index, _)| index + marker.len())
        .ok_or_else(|| format!("{} has no /* probe block", path.display()))?;
    let end = text[start..].find("*/")
        .map(|offset| start + offset)
        .ok_or_else(|| format!("{} has an open probe block", path.display()))?;
    serde_json::from_str::<Value>(text[start..end].trim())
        .map_err(|error| format!("{} probe block is not JSON: {error}", path.display()))
}

/// Resolve a path inside the office root, refusing any escape by name.
fn inside_office(office: &str, raw: &str) -> Result<PathBuf, String> {
    let base = Path::new(office);
    let joined = if Path::new(raw).is_absolute() { PathBuf::from(raw) } else { base.join(raw) };
    let mut parts: Vec<std::ffi::OsString> = Vec::new();
    for component in joined.components() {
        match component {
            std::path::Component::ParentDir => { parts.pop(); }
            std::path::Component::CurDir => {}
            other => parts.push(other.as_os_str().to_os_string()),
        }
    }
    let clean: PathBuf = parts.into_iter().collect();
    let clean_text = clean.to_string_lossy().replace('\\', "/").to_lowercase();
    let office_text = base.to_string_lossy().replace('\\', "/").trim_end_matches('/').to_lowercase();
    if !clean_text.starts_with(&(office_text + "/")) {
        return Err(format!("{raw} is outside the office root {office}"));
    }
    Ok(clean)
}

/// One page act through the declared `cua-gater.exe` program. The probe file declares the page, the moves,
/// the frames and the receipt. The door guards the call, bounds it and records a row.
pub fn page(probe: &str, ticket: &str, proof: &str) -> Value {
    let office = crate::act::office().to_string();
    let probe = if probe.trim().is_empty() { "page_act" } else { probe.trim() };
    let claim = format!("cua-page|{probe}|{ticket}");
    let rows = Path::new(&office).join("logs/records/cua-page-rows.jsonl");
    let finish = |answer: Value, mut row: Value| -> Value {
        row["held"] = answer["held"].clone();
        row["refusal"] = answer["refusal"].clone();
        crate::append_record_row(&rows, &row);
        answer
    };
    let base_row = |refusal: Option<&str>| -> Value {
        json!({
            "at": crate::utc_now_iso(), "route": "cua", "act": "page", "probe": probe,
            "ticket": ticket, "claim": claim, "held": refusal.is_none(), "refusal": refusal,
        })
    };
    if !PAGE_PROBES.contains(&probe) {
        let detail = format!("probe {probe} is not in the named page-act list ({})", PAGE_PROBES.join(", "));
        let answer = refused("cua-page-probe-refused", detail.clone());
        let mut row = base_row(Some("cua-page-probe-refused"));
        row["detail"] = json!(detail);
        return finish(answer, row);
    }
    if let Some(refusal) = crate::routes::judge_proof(&claim, ticket, proof) {
        let code = refusal["refusal"].as_str().unwrap_or("receipt-absent").to_string();
        let mut row = base_row(Some(&code));
        row["detail"] = refusal["detail"].clone();
        return finish(refusal, row);
    }
    let declaration = match probe_declaration(&office, probe) {
        Ok(value) => value,
        Err(detail) => {
            let answer = refused("cua-page-probe-refused", detail.clone());
            let mut row = base_row(Some("cua-page-probe-refused"));
            row["detail"] = json!(detail);
            return finish(answer, row);
        }
    };
    let plan = match declaration.get("page") {
        Some(value) if value.is_object() => value,
        _ => {
            let answer = refused("cua-page-probe-malformed", format!("probe {probe} carries no page object"));
            let mut row = base_row(Some("cua-page-probe-malformed"));
            row["detail"] = json!(format!("probe {probe} carries no page object"));
            return finish(answer, row);
        }
    };
    let warm_flag = plan.get("warm_profile").and_then(Value::as_bool) == Some(true);
    if probe == "page_act_warm" {
        let office_text = office.replace('\\', "/").trim_end_matches('/').to_string();
        let profile_raw = plan.get("profile_path").and_then(Value::as_str).unwrap_or("").replace('\\', "/");
        let profile_text = if Path::new(&profile_raw).is_absolute() {
            profile_raw
        } else {
            format!("{office_text}/{profile_raw}")
        };
        let lives_prefix = format!("{office_text}/lives/");
        if !warm_flag || !profile_text.starts_with(&lives_prefix) {
            let detail = format!("probe page_act_warm needs warm_profile true and profile_path under {lives_prefix}");
            let answer = refused("cua-page-probe-malformed", detail.clone());
            let mut row = base_row(Some("cua-page-probe-malformed"));
            row["detail"] = json!(detail);
            return finish(answer, row);
        }
    } else if warm_flag {
        let detail = format!("probe {probe} may not keep a browser profile; only page_act_warm may");
        let answer = refused("cua-page-probe-malformed", detail.clone());
        let mut row = base_row(Some("cua-page-probe-malformed"));
        row["detail"] = json!(detail);
        return finish(answer, row);
    }
    if plan.get("headed").and_then(Value::as_bool) == Some(true)
        || plan.get("on_screen").and_then(Value::as_bool) == Some(true)
        || plan.get("click_lock").and_then(Value::as_bool) == Some(true)
    {
        let detail = "headed, on-screen, click-lock requested; every page act is headless and no visible window may exist".to_string();
        let answer = refused("window-refused", detail.clone());
        let mut row = base_row(Some("window-refused"));
        row["detail"] = json!(detail);
        return finish(answer, row);
    }
    let page_raw = plan.get("url").and_then(Value::as_str).unwrap_or("").to_string();
    if page_raw.trim().is_empty() {
        let detail = format!("probe {probe} names no page");
        let answer = refused("page-act-failed", detail.clone());
        let mut row = base_row(Some("page-act-failed"));
        row["detail"] = json!(detail);
        return finish(answer, row);
    }
    if !page_raw.starts_with("file:") && !page_raw.starts_with("http://") && !page_raw.starts_with("https://") {
        let page_path = match inside_office(&office, &page_raw) {
            Ok(path) => path,
            Err(detail) => {
                let answer = refused("page-act-failed", detail.clone());
                let mut row = base_row(Some("page-act-failed"));
                row["detail"] = json!(detail);
                return finish(answer, row);
            }
        };
        if !page_path.is_file() {
            let detail = format!("page {} is not readable", page_path.display());
            let answer = refused("page-act-failed", detail.clone());
            let mut row = base_row(Some("page-act-failed"));
            row["detail"] = json!(detail);
            return finish(answer, row);
        }
    }
    let receipt_raw = plan.get("receipt").and_then(Value::as_str).unwrap_or("").to_string();
    if receipt_raw.trim().is_empty() {
        let detail = format!("probe {probe} names no receipt path");
        let answer = refused("cua-page-probe-malformed", detail.clone());
        let mut row = base_row(Some("cua-page-probe-malformed"));
        row["detail"] = json!(detail);
        return finish(answer, row);
    }
    let receipt_path = match inside_office(&office, &receipt_raw) {
        Ok(path) => path,
        Err(detail) => {
            let answer = refused("cua-page-receipt-refused", detail.clone());
            let mut row = base_row(Some("cua-page-receipt-refused"));
            row["detail"] = json!(detail);
            return finish(answer, row);
        }
    };
    let started = std::time::SystemTime::now();
    let run = crate::act::run_with_timeout(
        PAGE_PROGRAM,
        &["probe".to_string(), "--root".to_string(), office.replace('\\', "/"),
          "--probe".to_string(), probe.to_string(), "--ticket".to_string(), ticket.to_string()],
        ticket,
        Some(PAGE_TIMEOUT_MS),
    );
    let fresh = receipt_path.metadata().ok()
        .and_then(|meta| meta.modified().ok())
        .map(|modified| modified + std::time::Duration::from_secs(1) >= started)
        .unwrap_or(false);
    let receipt_bytes = std::fs::read(&receipt_path).ok();
    let receipt_digest = receipt_bytes.as_ref().map(|bytes| format!("blake3:{}", blake3::hash(bytes).to_hex()));
    let receipt_value = receipt_bytes.as_ref()
        .and_then(|bytes| serde_json::from_slice::<Value>(bytes).ok());
    if run["held"].as_bool() != Some(true) {
        let run_refusal = run["refusal"].as_str().unwrap_or("run-failed").to_string();
        let stdout_text = run["stdout"].as_str().unwrap_or("");
        let mut code = run_refusal.clone();
        let mut detail = run["detail"].as_str().unwrap_or("").to_string();
        if run_refusal == "run-timed-out" {
            code = "run-timed-out".to_string();
            detail = format!("cua-gater page act ran past {PAGE_TIMEOUT_MS} ms and was stopped by the door");
        } else if let Some(line) = stdout_text.lines().find(|line| line.trim_start().starts_with("refused ")) {
            let words: Vec<&str> = line.split_whitespace().collect();
            if words.len() >= 2 { code = words[1].to_string(); }
            if words.len() > 2 { detail = words[2..].join(" "); }
        } else if detail.is_empty() {
            detail = format!("cua-gater exited with {}: {}", run["exit"], run["stderr_tail"].as_str().unwrap_or(""));
        }
        let mut answer = refused(&code, detail.clone());
        answer["route"] = json!("cua");
        answer["act"] = json!("page");
        answer["probe"] = json!(probe);
        answer["claim"] = json!(claim);
        answer["ticket"] = json!(ticket);
        answer["program"] = json!("cua-gater.exe");
        answer["receipt"] = json!(receipt_raw);
        if fresh {
            if let Some(digest) = &receipt_digest { answer["receipt_digest"] = json!(digest); }
        }
        if let Some(value) = &receipt_value {
            answer["windows_visible"] = value["windows_visible"].clone();
            answer["windows_total"] = value["windows_total"].clone();
            answer["all_held"] = value["verdict"]["all_held"].clone();
        }
        let mut row = base_row(Some(&code));
        row["detail"] = json!(detail);
        row["receipt"] = json!(receipt_raw);
        if fresh {
            if let Some(value) = &receipt_value {
                row["windows_visible"] = value["windows_visible"].clone();
                row["windows_total"] = value["windows_total"].clone();
                row["elapsed_ms"] = value["elapsed_ms"].clone();
                row["all_held"] = value["verdict"]["all_held"].clone();
            }
        }
        return finish(answer, row);
    }
    let bytes = match receipt_bytes {
        Some(bytes) => bytes,
        None => {
            let detail = format!("receipt {} is unreadable after the run", receipt_path.display());
            let answer = refused("cua-page-receipt-absent", detail.clone());
            let mut row = base_row(Some("cua-page-receipt-absent"));
            row["detail"] = json!(detail);
            return finish(answer, row);
        }
    };
    if !fresh {
        let detail = format!("receipt {} was not written by this run", receipt_path.display());
        let answer = refused("cua-page-receipt-stale", detail.clone());
        let mut row = base_row(Some("cua-page-receipt-stale"));
        row["detail"] = json!(detail);
        return finish(answer, row);
    }
    let value: Value = match serde_json::from_slice(&bytes) {
        Ok(value) => value,
        Err(error) => {
            let detail = format!("receipt {} is not JSON: {error}", receipt_path.display());
            let answer = refused("cua-page-receipt-malformed", detail.clone());
            let mut row = base_row(Some("cua-page-receipt-malformed"));
            row["detail"] = json!(detail);
            return finish(answer, row);
        }
    };
    let digest = format!("blake3:{}", blake3::hash(&bytes).to_hex());
    let verdict = value.get("verdict").cloned().unwrap_or(Value::Null);
    let moves_sent = value.get("moves_sent").and_then(Value::as_u64).unwrap_or(0);
    let halos = value.get("halos").and_then(Value::as_array).map(|rows| rows.len() as u64).unwrap_or(0);
    let page_acted = moves_sent > 0
        && halos == moves_sent
        && verdict.get("halo_equals_page_pointer").and_then(Value::as_bool) == Some(true)
        && verdict.get("frames_streamed").and_then(Value::as_bool) == Some(true);
    let elapsed_ms = value.get("elapsed_ms").and_then(Value::as_u64).unwrap_or(0);
    let within_target = elapsed_ms <= PAGE_TARGET_MS;
    let mut failed_checks: Vec<String> = Vec::new();
    if let Some(object) = verdict.as_object() {
        for (key, item) in object {
            if key != "all_held" && item.as_bool() == Some(false) {
                failed_checks.push(key.clone());
            }
        }
    }
    let answer = json!({
        "held": true,
        "route": "cua",
        "act": "page",
        "refusal": Value::Null,
        "probe": probe,
        "claim": claim,
        "ticket": ticket,
        "program": "cua-gater.exe",
        "program_path": run["resolved_program"],
        "exit": run["exit"],
        "receipt": receipt_raw,
        "receipt_digest": digest,
        "page_acted": page_acted,
        "moves_sent": moves_sent,
        "halo_samples": halos,
        "frames_received": value["stream"]["frames_received"],
        "elapsed_ms": elapsed_ms,
        "target_ms": PAGE_TARGET_MS,
        "within_target": within_target,
        "windows_visible": value["windows_visible"],
        "windows_total": value["windows_total"],
        "prompt_drawn_by_control": value["prompt_drawn_by_control"],
        "prompt_declared": value["prompt_declared"],
        "profile_removed": value["profile_removed"],
        "profile_kept": value["profile_kept"],
        "browser_reused": value["browser_reused"],
        "profile_path": value["profile_path"],
        "profile_lock_state": value["profile_lock_state"],
        "stale_lock_cleared": value["stale_lock_cleared"],
        "fresh_context": value["fresh_context"],
        "browser_context_id": value["browser_context_id"],
        "browser_processes": value["browser_processes"],
        "process_tree_ended": value["process_tree_ended"],
        "all_held": verdict["all_held"],
        "failed_checks": failed_checks,
        "verdict": verdict,
    });
    let mut row = base_row(None);
    row["receipt"] = json!(receipt_raw);
    row["receipt_digest"] = json!(digest);
    row["page_acted"] = json!(page_acted);
    row["elapsed_ms"] = json!(elapsed_ms);
    row["target_ms"] = json!(PAGE_TARGET_MS);
    row["within_target"] = json!(within_target);
    row["windows_visible"] = value["windows_visible"].clone();
    row["windows_total"] = value["windows_total"].clone();
    row["prompt_drawn_by_control"] = value["prompt_drawn_by_control"].clone();
    row["profile_kept"] = value["profile_kept"].clone();
    row["browser_reused"] = value["browser_reused"].clone();
    row["profile_path"] = value["profile_path"].clone();
    row["fresh_context"] = value["fresh_context"].clone();
    row["all_held"] = verdict["all_held"].clone();
    row["failed_checks"] = json!(failed_checks);
    finish(answer, row)
}

/// Prove the refusals fire.
pub fn selftest() -> Vec<Value> {
    let unknown = act("click", "F:/Documents/systems_orchestration_manager/probes/cua-selftest.bmp", "T-1@p");
    let absent = act("shot", "", "T-1@p");
    let outside = act("shot", "/cua.bmp", "T-1@p");
    vec![
        json!({ "held": unknown["refusal"] == "cua-act-unknown",
                "check": "an-unknown-screen-act-is-refused", "answered": unknown["refusal"] }),
        json!({ "held": absent["refusal"] == "cua-out-absent",
                "check": "a-screen-act-needs-an-image-path", "answered": absent["refusal"] }),
        json!({ "held": outside["refusal"] == "cua-out-absent",
                "check": "a-screen-image-outside-the-project-is-refused", "answered": outside["refusal"] }),
        json!({ "held": probe_declaration(crate::act::office(), "bad name").is_err(),
                "check": "a-page-probe-name-with-a-space-is-refused", "answered": "cua-page-probe-refused" }),
        json!({ "held": inside_office(crate::act::office(), "../outside").is_err(),
                "check": "a-page-path-outside-the-office-is-refused", "answered": "page-act-failed" }),
    ]
}
