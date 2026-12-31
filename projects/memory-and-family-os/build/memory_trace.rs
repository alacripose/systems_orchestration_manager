// T-IONE-0001 timed read-only memory trace probe.
// Compile through the door with build/rustc.exe and run as a build artifact.
// No writes, no subprocesses, no network. One JSON record per sample line.

use std::ffi::c_void;
use std::mem::{size_of, zeroed};
use std::ptr::null_mut;
use std::thread::sleep;
use std::time::{Duration, Instant};

type Handle = *mut c_void;

#[repr(C)]
struct MemoryStatusEx {
    length: u32,
    memory_load: u32,
    total_phys: u64,
    avail_phys: u64,
    total_page_file: u64,
    avail_page_file: u64,
    total_virtual: u64,
    avail_virtual: u64,
    avail_extended_virtual: u64,
}

#[repr(C)]
struct PerformanceInformation {
    cb: u32,
    commit_total: usize,
    commit_limit: usize,
    commit_peak: usize,
    physical_total: usize,
    physical_available: usize,
    system_cache: usize,
    kernel_total: usize,
    kernel_paged: usize,
    kernel_nonpaged: usize,
    page_size: usize,
    handle_count: u32,
    process_count: u32,
    thread_count: u32,
}

#[repr(C)]
struct ProcessMemoryCountersEx {
    cb: u32,
    page_fault_count: u32,
    peak_working_set_size: usize,
    working_set_size: usize,
    quota_peak_paged_pool_usage: usize,
    quota_paged_pool_usage: usize,
    quota_peak_non_paged_pool_usage: usize,
    quota_non_paged_pool_usage: usize,
    pagefile_usage: usize,
    peak_pagefile_usage: usize,
    private_usage: usize,
}

#[repr(C)]
#[derive(Copy, Clone)]
struct SystemTime {
    year: u16,
    month: u16,
    day_of_week: u16,
    day: u16,
    hour: u16,
    minute: u16,
    second: u16,
    milliseconds: u16,
}

#[repr(C)]
#[derive(Copy, Clone)]
struct PdhFmtCounterValue {
    status: u32,
    _pad: u32,
    double_value: f64,
}

#[link(name = "kernel32")]
extern "system" {
    fn GlobalMemoryStatusEx(buffer: *mut MemoryStatusEx) -> i32;
    fn GetLocalTime(buffer: *mut SystemTime);
    fn OpenProcess(access: u32, inherit: i32, pid: u32) -> Handle;
    fn CloseHandle(handle: Handle) -> i32;
    fn QueryFullProcessImageNameW(handle: Handle, flags: u32, name: *mut u16, size: *mut u32) -> i32;
    fn GetDiskFreeSpaceExW(root: *const u16, free_avail: *mut u64, total: *mut u64, total_free: *mut u64) -> i32;
    fn GetLastError() -> u32;
}

#[link(name = "psapi")]
extern "system" {
    fn GetPerformanceInfo(info: *mut PerformanceInformation, size: u32) -> i32;
    fn EnumProcesses(pids: *mut u32, bytes: u32, needed: *mut u32) -> i32;
    fn GetProcessMemoryInfo(handle: Handle, counters: *mut ProcessMemoryCountersEx, size: u32) -> i32;
}

#[link(name = "pdh")]
extern "system" {
    fn PdhOpenQueryW(source: *const u16, user: usize, query: *mut Handle) -> u32;
    fn PdhAddEnglishCounterW(query: Handle, path: *const u16, user: usize, counter: *mut Handle) -> u32;
    fn PdhCollectQueryData(query: Handle) -> u32;
    fn PdhGetFormattedCounterValue(counter: Handle, format: u32, kind: *mut u32, value: *mut PdhFmtCounterValue) -> u32;
    fn PdhCloseQuery(query: Handle) -> u32;
}

fn wide(text: &str) -> Vec<u16> {
    text.encode_utf16().chain(std::iter::once(0)).collect()
}

fn json_escape(text: &str) -> String {
    let mut out = String::new();
    for ch in text.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 32 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out
}

fn local_stamp(t: &SystemTime) -> String {
    format!("{:04}-{:02}-{:02}T{:02}:{:02}:{:02}.{:03}",
            t.year, t.month, t.day, t.hour, t.minute, t.second, t.milliseconds)
}

fn local_unix_ms() -> u128 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_millis())
        .unwrap_or(0)
}

fn short_name(path: &str) -> String {
    path.rsplit(['\\', '/']).next().unwrap_or(path).to_string()
}

fn process_name(handle: Handle) -> String {
    let mut buf: Vec<u16> = vec![0; 1024];
    let mut size = buf.len() as u32;
    unsafe {
        if QueryFullProcessImageNameW(handle, 0, buf.as_mut_ptr(), &mut size) != 0 {
            String::from_utf16_lossy(&buf[..size as usize])
        } else {
            format!("<pid-name-error-{}>", GetLastError())
        }
    }
}

fn read_counter(counter: Handle) -> Result<f64, String> {
    let mut kind: u32 = 0;
    let mut value: PdhFmtCounterValue = unsafe { zeroed() };
    let code = unsafe { PdhGetFormattedCounterValue(counter, 0x00000200, &mut kind, &mut value) };
    if code != 0 {
        return Err(format!("PdhGetFormattedCounterValue=0x{:08X}", code));
    }
    if value.status != 0 {
        return Err(format!("PdhCounterStatus=0x{:08X}", value.status));
    }
    Ok(value.double_value)
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mut seconds: u64 = 360;
    let mut interval_ms: u64 = 2000;
    let mut i = 1usize;
    while i < args.len() {
        if args[i] == "--seconds" && i + 1 < args.len() {
            seconds = args[i + 1].parse().unwrap_or(seconds);
            i += 2;
        } else if args[i] == "--interval-ms" && i + 1 < args.len() {
            interval_ms = args[i + 1].parse().unwrap_or(interval_ms);
            i += 2;
        } else {
            i += 1;
        }
    }
    let interval = Duration::from_millis(interval_ms);
    let start = Instant::now();
    let mut now: SystemTime = unsafe { zeroed() };
    unsafe { GetLocalTime(&mut now); }
    let end_at = Instant::now() + Duration::from_secs(seconds);
    println!("{{\"schema\":\"family.memory-trace-start/1\",\"at_local\":\"{}\",\"at_unix_ms\":{},\"seconds\":{},\"interval_ms\":{}}}",
             local_stamp(&now), local_unix_ms(), seconds, interval_ms);

    let mut query: Handle = null_mut();
    let qcode = unsafe { PdhOpenQueryW(null_mut(), 0, &mut query) };
    let mut counters: Vec<(&str, Handle)> = Vec::new();
    if qcode == 0 {
        let paths = [
            ("available_mbytes", "\\Memory\\Available MBytes"),
            ("committed_bytes", "\\Memory\\Committed Bytes"),
            ("commit_limit_bytes", "\\Memory\\Commit Limit"),
            ("pages_per_sec", "\\Memory\\Pages/sec"),
            ("page_reads_per_sec", "\\Memory\\Page Reads/sec"),
            ("page_writes_per_sec", "\\Memory\\Page Writes/sec"),
            ("page_faults_per_sec", "\\Memory\\Page Faults/sec"),
            ("pagefile_total_pct_usage", "\\Paging File(_Total)\\% Usage"),
        ];
        for (name, path) in paths {
            let wide_path = wide(path);
            let mut counter: Handle = null_mut();
            let code = unsafe { PdhAddEnglishCounterW(query, wide_path.as_ptr(), 0, &mut counter) };
            if code == 0 {
                counters.push((name, counter));
            }
        }
        unsafe { PdhCollectQueryData(query); }
        sleep(Duration::from_millis(600));
    }

    let mut sample_index: u64 = 0;
    loop {
        sample_index += 1;
        let mut stamp: SystemTime = unsafe { zeroed() };
        unsafe { GetLocalTime(&mut stamp); }
        let elapsed_ms = start.elapsed().as_millis();

        let mut status: MemoryStatusEx = unsafe { zeroed() };
        status.length = size_of::<MemoryStatusEx>() as u32;
        let ok_status = unsafe { GlobalMemoryStatusEx(&mut status) };
        let mut info: PerformanceInformation = unsafe { zeroed() };
        info.cb = size_of::<PerformanceInformation>() as u32;
        let ok_info = unsafe { GetPerformanceInfo(&mut info, info.cb) };
        let page = if ok_info != 0 && info.page_size > 0 { info.page_size as u64 } else { 4096 };
        let commit_total = (info.commit_total as u64) * page;
        let commit_limit = (info.commit_limit as u64) * page;
        let commit_peak = (info.commit_peak as u64) * page;
        let physical_total = (info.physical_total as u64) * page;
        let physical_available = (info.physical_available as u64) * page;
        let pagefile_used_estimate = ((info.commit_total as i64) - ((info.physical_total as i64) - (info.physical_available as i64))) as u64 * page;

        let c_root = wide("C:\\");
        let mut c_free: u64 = 0;
        let mut c_total: u64 = 0;
        let mut c_total_free: u64 = 0;
        let c_ok = unsafe { GetDiskFreeSpaceExW(c_root.as_ptr(), &mut c_free, &mut c_total, &mut c_total_free) };

        let pdh_collect = if qcode == 0 { unsafe { PdhCollectQueryData(query) } } else { 1 };
        let mut counter_values: Vec<(&str, String)> = Vec::new();
        for (name, counter) in &counters {
            match read_counter(*counter) {
                Ok(v) => counter_values.push((*name, format!("{:.3}", v))),
                Err(e) => counter_values.push((*name, format!("\"ERR:{}\"", json_escape(&e)))),
            }
        }

        let mut pids = vec![0u32; 16384];
        let mut needed: u32 = 0;
        let mut deadlock_rows: Vec<(u32, String, u64, u64, u64, u32)> = Vec::new();
        if unsafe { EnumProcesses(pids.as_mut_ptr(), (pids.len() * 4) as u32, &mut needed) } != 0 {
            for pid in pids.iter().take((needed as usize) / 4) {
                if *pid == 0 { continue; }
                let handle = unsafe { OpenProcess(0x1010, 0, *pid) };
                if handle.is_null() { continue; }
                let name = process_name(handle);
                let lower = name.to_lowercase();
                if lower.contains("deadlock") {
                    let mut counters_mem: ProcessMemoryCountersEx = unsafe { zeroed() };
                    counters_mem.cb = size_of::<ProcessMemoryCountersEx>() as u32;
                    let got = unsafe { GetProcessMemoryInfo(handle, &mut counters_mem, counters_mem.cb) };
                    if got != 0 {
                        deadlock_rows.push((*pid, short_name(&name), counters_mem.working_set_size as u64,
                                            counters_mem.private_usage as u64, counters_mem.pagefile_usage as u64,
                                            counters_mem.page_fault_count));
                    }
                }
                unsafe { CloseHandle(handle); }
            }
        }

        print!("{{\"schema\":\"family.memory-trace-sample/1\",\"sample\":{},\"at_local\":\"{}\",\"at_unix_ms\":{},\"elapsed_ms\":{}",
               sample_index, local_stamp(&stamp), local_unix_ms(), elapsed_ms);
        print!(",\"memory_status_ok\":{},\"performance_info_ok\":{},\"page_size\":{}", ok_status != 0, ok_info != 0, page);
        print!(",\"total_phys_bytes\":{},\"avail_phys_bytes\":{},\"memory_load_percent\":{}", status.total_phys, status.avail_phys, status.memory_load);
        print!(",\"commit_total_bytes\":{},\"commit_limit_bytes\":{},\"commit_peak_bytes\":{}", commit_total, commit_limit, commit_peak);
        print!(",\"pagefile_used_estimate_bytes\":{}", pagefile_used_estimate);
        print!(",\"c_free_ok\":{},\"c_free_bytes\":{},\"c_total_bytes\":{}", c_ok != 0, c_free, c_total);
        print!(",\"pdh_collect_status\":{}", pdh_collect);
        for (name, value) in &counter_values {
            print!(",\"{}\":{}", name, value);
        }
        print!(",\"deadlock_count\":{},\"deadlock\":[", deadlock_rows.len());
        for (index, row) in deadlock_rows.iter().enumerate() {
            if index > 0 { print!(","); }
            print!("{{\"pid\":{},\"name\":\"{}\",\"working_set_bytes\":{},\"private_bytes\":{},\"commit_bytes\":{},\"page_fault_count\":{}}}",
                   row.0, json_escape(&row.1), row.2, row.3, row.4, row.5);
        }
        println!("]}}");
        let _ = std::io::Write::flush(&mut std::io::stdout());
        if Instant::now() >= end_at { break; }
        sleep(interval);
    }
    if qcode == 0 { unsafe { PdhCloseQuery(query); } }
    let mut end_stamp: SystemTime = unsafe { zeroed() };
    unsafe { GetLocalTime(&mut end_stamp); }
    println!("{{\"schema\":\"family.memory-trace-end/1\",\"at_local\":\"{}\",\"at_unix_ms\":{},\"samples\":{},\"seconds\":{},\"interval_ms\":{}}}",
             local_stamp(&end_stamp), local_unix_ms(), sample_index, seconds, interval_ms);
}
