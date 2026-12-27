//! Bounded performance cadence runner for T-SABLE-0066.
//! Calls the compiled performance_sample.rs program each interval, appends one JSON row per sample,
//! applies the named alert rules, and stops at the window end. No unwatched loop. No external crates.

use std::ffi::c_void;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::process::Command;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

type Dword = u32;
type Handle = *mut c_void;

#[link(name = "kernel32")]
extern "system" {
    fn GetDiskFreeSpaceExW(
        directory: *const u16,
        free_available: *mut u64,
        total_bytes: *mut u64,
        total_free: *mut u64,
    ) -> i32;
}

fn wide(text: &str) -> Vec<u16> {
    text.encode_utf16().chain(std::iter::once(0)).collect()
}

fn free_bytes(mount: &str) -> u64 {
    unsafe {
        let path = wide(mount);
        let mut free = 0u64;
        let mut total = 0u64;
        let mut total_free = 0u64;
        if GetDiskFreeSpaceExW(path.as_ptr(), &mut free, &mut total, &mut total_free) != 0 {
            free
        } else {
            0
        }
    }
}

fn now_secs() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs()
}

fn utc(secs: u64) -> String {
    let days = secs / 86400;
    let sod = secs % 86400;
    let z = days as i64 + 719468;
    let era = if z >= 0 { z } else { z - 146096 } / 146097;
    let doe = (z - era * 146097) as u64;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe as i64 + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = if m <= 2 { y + 1 } else { y };
    format!(
        "{:04}-{:02}-{:02}T{:02}:{:02}:{:02}Z",
        y,
        m,
        d,
        sod / 3600,
        (sod % 3600) / 60,
        sod % 60
    )
}

fn field(text: &str, key: &str) -> Option<f64> {
    let needle = format!("\"{}\"", key);
    let start = text.find(&needle)?;
    let rest = &text[start + needle.len()..];
    let colon = rest.find(':')?;
    let tail = rest[colon + 1..].trim_start();
    let end = tail
        .find(|c: char| !(c.is_ascii_digit() || c == '.' || c == '-'))
        .unwrap_or(tail.len());
    tail[..end].parse::<f64>().ok()
}

fn bool_field(text: &str, key: &str) -> Option<bool> {
    let needle = format!("\"{}\"", key);
    let start = text.find(&needle)?;
    let rest = &text[start + needle.len()..];
    let colon = rest.find(':')?;
    let tail = rest[colon + 1..].trim_start();
    if tail.starts_with("true") {
        Some(true)
    } else if tail.starts_with("false") {
        Some(false)
    } else {
        None
    }
}

fn io_wait_reading(sample: &str) -> Option<(f64, f64, f64, f64)> {
    let load = field(sample, "load1")?;
    let busy = field(sample, "cpu_busy_percent")?;
    let iowait = field(sample, "iowait_percent")?;
    let seconds = field(sample, "cpu_window_seconds").unwrap_or(0.0);
    Some((load, busy, iowait, seconds))
}

fn io_wait_fires(reading: Option<(f64, f64, f64, f64)>) -> bool {
    matches!(reading, Some((load, busy, iowait, _)) if load > 8.0 && busy < 10.0 && iowait > 50.0)
}

fn io_wait_json(reading: Option<(f64, f64, f64, f64)>) -> String {
    match reading {
        Some((load, busy, iowait, seconds)) => format!(
            "{{\"load1\":{:.2},\"reading_seconds\":{:.2},\"cpu_busy_percent\":{:.2},\"iowait_percent\":{:.2},\"thresholds\":{{\"load_gt\":8.0,\"cpu_busy_lt\":10.0,\"iowait_gt\":50.0}}}}",
            load, seconds, busy, iowait
        ),
        None => "null".to_string(),
    }
}

fn alerts_for(sample: &str, load_streak: &mut u32) -> Vec<String> {
    let mut out = Vec::new();
    let load = field(sample, "load1").unwrap_or(0.0);
    if load > 8.0 {
        *load_streak += 1;
    } else {
        *load_streak = 0;
    }
    if *load_streak >= 3 {
        out.push("load".to_string());
    }
    if field(sample, "mem_available_kb").map(|v| v < 500000.0).unwrap_or(false) {
        out.push("memory".to_string());
    }
    if field(sample, "swap_free_kb").map(|v| v < 50000.0).unwrap_or(false) {
        out.push("swap".to_string());
    }
    if field(sample, "root_used_percent").map(|v| v > 85.0).unwrap_or(false) {
        out.push("disk".to_string());
    }
    if field(sample, "tick_ms").map(|v| v > 5000.0).unwrap_or(false) {
        out.push("tick".to_string());
    }
    if bool_field(sample, "services_all_active") == Some(false) {
        out.push("service".to_string());
    }
    if bool_field(sample, "pwa_log_bad") == Some(true) {
        out.push("pwa_log".to_string());
    }
    if io_wait_fires(io_wait_reading(sample)) {
        out.push("io_wait".to_string());
    }
    out
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mut sample_exe = String::new();
    let mut jsonl = String::new();
    let mut end = 0u64;
    let mut interval = 60u64;
    let mut min_free = 1_500_000_000u64;
    let mut window_minutes = 10u64;
    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--sample-exe" if i + 1 < args.len() => { sample_exe = args[i + 1].clone(); i += 2; }
            "--jsonl" if i + 1 < args.len() => { jsonl = args[i + 1].clone(); i += 2; }
            "--end-unix" if i + 1 < args.len() => { end = args[i + 1].parse().unwrap_or(0); i += 2; }
            "--interval" if i + 1 < args.len() => { interval = args[i + 1].parse().unwrap_or(60); i += 2; }
            "--min-free-bytes" if i + 1 < args.len() => { min_free = args[i + 1].parse().unwrap_or(1_500_000_000); i += 2; }
            "--window-minutes" if i + 1 < args.len() => { window_minutes = args[i + 1].parse().unwrap_or(10); i += 2; }
            _ => { i += 1; }
        }
    }
    if end == 0 {
        end = now_secs() + window_minutes * 60;
    }
    if sample_exe.is_empty() || jsonl.is_empty() || end <= now_secs() {
        println!("{{\"schema\":\"family.perf-cadence/1\",\"refusal\":\"bad-arguments\"}}");
        std::process::exit(2);
    }
    let writes_on_f = jsonl.starts_with("F:") || jsonl.starts_with("f:");
    let start_free = if writes_on_f { free_bytes("F:\\") } else { 0 };
    if writes_on_f && start_free < min_free {
        println!(
            "{{\"schema\":\"family.perf-cadence/1\",\"refusal\":\"free-space-below-minimum\",\"free_bytes\":{},\"min_free_bytes\":{},\"path\":\"F:\\\\\"}}",
            start_free, min_free
        );
        std::process::exit(2);
    }
    let end_utc = utc(end);
    println!(
        "{{\"event\":\"start\",\"window_end_utc\":\"{}\",\"jsonl\":\"{}\",\"free_bytes\":{},\"interval_seconds\":{}}}",
        end_utc,
        jsonl.replace('\\', "/"),
        start_free,
        interval
    );
    let _ = fs::create_dir_all(std::path::Path::new(&jsonl).parent().unwrap_or(std::path::Path::new(".")));
    let mut samples = 0u64;
    let mut triggered: Vec<String> = Vec::new();
    let mut load_streak = 0u32;
    loop {
        let now = now_secs();
        if now >= end {
            break;
        }
        let output = match Command::new(&sample_exe).output() {
            Ok(out) => out,
            Err(error) => {
                println!(
                    "{{\"schema\":\"family.perf-cadence/1\",\"refusal\":\"sample-run-failed\",\"detail\":\"{}\"}}",
                    error.to_string().replace('"', "'")
                );
                std::process::exit(3);
            }
        };
        let text = String::from_utf8_lossy(&output.stdout);
        let compact = text.trim().replace('\n', " ");
        let io_reading = io_wait_reading(&compact);
        let alerts = alerts_for(&compact, &mut load_streak);
        for name in &alerts {
            if !triggered.contains(name) {
                triggered.push(name.clone());
            }
        }
        let sample_utc = utc(now_secs());
        let row = format!(
            "{{\"schema\":\"family.perf-cadence/1\",\"sample_utc\":\"{}\",\"window_end_utc\":\"{}\",\"sample\":{},\"io_wait\":{},\"alerts\":[{}]}}\n",
            sample_utc,
            end_utc,
            compact,
            io_wait_json(io_reading),
            alerts.iter().map(|a| format!("\"{}\"", a)).collect::<Vec<_>>().join(",")
        );
        let mut file = OpenOptions::new().create(true).append(true).open(&jsonl);
        match file.as_mut() {
            Ok(f) => {
                let _ = f.write_all(row.as_bytes());
            }
            Err(error) => {
                println!(
                    "{{\"schema\":\"family.perf-cadence/1\",\"refusal\":\"jsonl-write-failed\",\"detail\":\"{}\"}}",
                    error.to_string().replace('"', "'")
                );
                std::process::exit(4);
            }
        }
        samples += 1;
        let next = now + interval;
        if next >= end {
            break;
        }
        std::thread::sleep(Duration::from_secs(next - now_secs()));
    }
    println!(
        "{{\"event\":\"end\",\"window_end_utc\":\"{}\",\"jsonl\":\"{}\",\"sample_count\":{},\"alerts_triggered\":[{}]}}",
        end_utc,
        jsonl.replace('\\', "/"),
        samples,
        triggered.iter().map(|a| format!("\"{}\"", a)).collect::<Vec<_>>().join(",")
    );
}
