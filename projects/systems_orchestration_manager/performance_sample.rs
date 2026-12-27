//! One Windows performance sample for the family performance monitor.
//! Prints one JSON object to stdout. No external crates and no shell.
use std::ffi::c_void;
use std::time::{Instant, SystemTime, UNIX_EPOCH};

type Handle = *mut c_void;
type Bool = i32;
type Dword = u32;
type UlongPtr = usize;

const TH32CS_SNAPPROCESS: Dword = 0x2;
const PROCESS_QUERY_LIMITED_INFORMATION: Dword = 0x1000;
const PROCESS_VM_READ: Dword = 0x10;

#[repr(C)]
#[derive(Clone, Copy)]
struct FileTime {
    low: u32,
    high: u32,
}

fn ticks(ft: FileTime) -> u64 {
    ((ft.high as u64) << 32) | ft.low as u64
}

#[repr(C)]
struct ProcessEntry32W {
    size: Dword,
    usage: Dword,
    pid: Dword,
    heap_id: UlongPtr,
    module_id: Dword,
    threads: Dword,
    parent_pid: Dword,
    pri_class_base: i32,
    flags: Dword,
    exe_file: [u16; 260],
}

#[repr(C)]
struct MemoryStatusEx {
    length: Dword,
    memory_load: Dword,
    total_phys: u64,
    avail_phys: u64,
    total_page_file: u64,
    avail_page_file: u64,
    total_virtual: u64,
    avail_virtual: u64,
    avail_extended_virtual: u64,
}

#[repr(C)]
struct ProcessMemoryCounters {
    cb: Dword,
    page_fault_count: Dword,
    peak_working_set_size: usize,
    working_set_size: usize,
    quota_peak_paged_pool_usage: usize,
    quota_paged_pool_usage: usize,
    quota_peak_non_paged_pool_usage: usize,
    quota_non_paged_pool_usage: usize,
    pagefile_usage: usize,
    peak_pagefile_usage: usize,
}

#[link(name = "kernel32")]
extern "system" {
    fn GetSystemTimes(idle: *mut FileTime, kernel: *mut FileTime, user: *mut FileTime) -> Bool;
    fn GlobalMemoryStatusEx(buffer: *mut MemoryStatusEx) -> Bool;
    fn GetDiskFreeSpaceExW(
        directory: *const u16,
        free_available: *mut u64,
        total_bytes: *mut u64,
        total_free: *mut u64,
    ) -> Bool;
    fn CreateToolhelp32Snapshot(flags: Dword, pid: Dword) -> Handle;
    fn Process32FirstW(snapshot: Handle, entry: *mut ProcessEntry32W) -> Bool;
    fn Process32NextW(snapshot: Handle, entry: *mut ProcessEntry32W) -> Bool;
    fn OpenProcess(access: Dword, inherit: Bool, pid: Dword) -> Handle;
    fn CloseHandle(object: Handle) -> Bool;
    fn GetProcessTimes(
        process: Handle,
        created: *mut FileTime,
        exited: *mut FileTime,
        kernel: *mut FileTime,
        user: *mut FileTime,
    ) -> Bool;
    fn K32GetProcessMemoryInfo(
        process: Handle,
        counters: *mut ProcessMemoryCounters,
        cb: Dword,
    ) -> Bool;
}

fn wide(text: &str) -> Vec<u16> {
    text.encode_utf16().chain(std::iter::once(0)).collect()
}

fn utc_now() -> String {
    let secs = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_secs() as i64;
    let days = secs.div_euclid(86400);
    let sod = secs.rem_euclid(86400);
    let z = days + 719468;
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

fn escape(text: &str) -> String {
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

fn utf16_to_string(raw: &[u16]) -> String {
    let end = raw.iter().position(|&c| c == 0).unwrap_or(raw.len());
    String::from_utf16_lossy(&raw[..end])
}

struct ProcRow {
    pid: u32,
    name: String,
    cpu_ticks: u64,
    mem_bytes: usize,
}

fn snapshot() -> Vec<ProcRow> {
    let mut rows = Vec::new();
    unsafe {
        let snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
        if snap.is_null() || snap as usize == usize::MAX {
            return rows;
        }
        let mut entry: ProcessEntry32W = std::mem::zeroed();
        entry.size = std::mem::size_of::<ProcessEntry32W>() as Dword;
        let mut ok = Process32FirstW(snap, &mut entry);
        while ok != 0 {
            let pid = entry.pid;
            let name = utf16_to_string(&entry.exe_file);
            let handle = OpenProcess(
                PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ,
                0,
                pid,
            );
            let mut cpu_ticks = 0u64;
            let mut mem_bytes = 0usize;
            if !handle.is_null() {
                let mut created: FileTime = std::mem::zeroed();
                let mut exited: FileTime = std::mem::zeroed();
                let mut kernel: FileTime = std::mem::zeroed();
                let mut user: FileTime = std::mem::zeroed();
                if GetProcessTimes(handle, &mut created, &mut exited, &mut kernel, &mut user) != 0 {
                    cpu_ticks = ticks(kernel) + ticks(user);
                }
                let mut counters: ProcessMemoryCounters = std::mem::zeroed();
                counters.cb = std::mem::size_of::<ProcessMemoryCounters>() as Dword;
                if K32GetProcessMemoryInfo(handle, &mut counters, counters.cb) != 0 {
                    mem_bytes = counters.working_set_size;
                }
                CloseHandle(handle);
            }
            rows.push(ProcRow { pid, name, cpu_ticks, mem_bytes });
            ok = Process32NextW(snap, &mut entry);
        }
        CloseHandle(snap);
    }
    rows
}

fn disk_row(mount: &str) -> String {
    unsafe {
        let path = wide(mount);
        let mut free = 0u64;
        let mut total = 0u64;
        let mut total_free = 0u64;
        if GetDiskFreeSpaceExW(path.as_ptr(), &mut free, &mut total, &mut total_free) != 0 {
            return format!(
                "{{\"mount\":\"{}\",\"free_bytes\":{},\"total_bytes\":{}}}",
                escape(mount),
                free,
                total
            );
        }
    }
    format!("{{\"mount\":\"{}\",\"error\":\"unavailable\"}}", escape(mount))
}

fn main() {
    let started = Instant::now();
    let mut idle_a: FileTime = unsafe { std::mem::zeroed() };
    let mut kernel_a: FileTime = unsafe { std::mem::zeroed() };
    let mut user_a: FileTime = unsafe { std::mem::zeroed() };
    unsafe {
        GetSystemTimes(&mut idle_a, &mut kernel_a, &mut user_a);
    }
    let first = snapshot();
    std::thread::sleep(std::time::Duration::from_millis(1000));
    let second = snapshot();
    let mut idle_b: FileTime = unsafe { std::mem::zeroed() };
    let mut kernel_b: FileTime = unsafe { std::mem::zeroed() };
    let mut user_b: FileTime = unsafe { std::mem::zeroed() };
    unsafe {
        GetSystemTimes(&mut idle_b, &mut kernel_b, &mut user_b);
    }
    let wall = started.elapsed().as_secs_f64();
    let idle_delta = ticks(idle_b).saturating_sub(ticks(idle_a)) as f64;
    let kernel_delta = ticks(kernel_b).saturating_sub(ticks(kernel_a)) as f64;
    let user_delta = ticks(user_b).saturating_sub(ticks(user_a)) as f64;
    let total_delta = (kernel_delta + user_delta).max(1.0);
    let cpu_percent = (1.0 - (idle_delta / total_delta).clamp(0.0, 1.0)) * 100.0;
    let cpus = std::thread::available_parallelism().map(|n| n.get()).unwrap_or(1) as f64;
    let mut mem: MemoryStatusEx = unsafe { std::mem::zeroed() };
    mem.length = std::mem::size_of::<MemoryStatusEx>() as Dword;
    unsafe {
        GlobalMemoryStatusEx(&mut mem);
    }
    let mut rows = Vec::new();
    for p in &second {
        let old = first.iter().find(|q| q.pid == p.pid);
        let old_cpu = old.map(|q| q.cpu_ticks).unwrap_or(0);
        let delta = p.cpu_ticks.saturating_sub(old_cpu);
        let cpu_one_core = (delta as f64) / (wall.max(0.001) * 10_000_000.0) * 100.0;
        rows.push((p.pid, p.name.clone(), cpu_one_core, p.mem_bytes));
    }
    let mut by_cpu = rows.clone();
    by_cpu.sort_by(|a, b| b.2.partial_cmp(&a.2).unwrap_or(std::cmp::Ordering::Equal));
    by_cpu.truncate(5);
    let mut by_mem = rows.clone();
    by_mem.sort_by(|a, b| b.3.cmp(&a.3));
    by_mem.truncate(5);
    let host = std::env::var("COMPUTERNAME").unwrap_or_else(|_| "unknown".to_string());
    println!("{{");
    println!("  \"schema\": \"family.perf-sample/1\",");
    println!("  \"machine\": \"windows\",");
    println!("  \"host\": \"{}\",", escape(&host));
    println!("  \"utc\": \"{}\",", utc_now());
    println!("  \"wall_seconds\": {:.3},", wall);
    println!("  \"cpu_count\": {},", cpus as u64);
    println!("  \"cpu_percent\": {:.2},", cpu_percent);
    println!(
        "  \"memory\": {{\"total_bytes\":{},\"available_bytes\":{},\"load_percent\":{}}},",
        mem.total_phys, mem.avail_phys, mem.memory_load
    );
    println!(
        "  \"swap\": {{\"total_bytes\":{},\"available_bytes\":{}}},",
        mem.total_page_file.saturating_sub(mem.total_phys),
        mem.avail_page_file.saturating_sub(mem.avail_phys)
    );
    println!(
        "  \"disks\": [{}, {}],",
        disk_row("C:\\"),
        disk_row("F:\\")
    );
    println!("  \"top_cpu\": [");
    for (i, row) in by_cpu.iter().enumerate() {
        println!(
            "    {{\"pid\":{},\"name\":\"{}\",\"cpu_percent_one_core\":{:.2},\"working_set_bytes\":{}}}{}",
            row.0,
            escape(&row.1),
            row.2,
            row.3,
            if i + 1 < by_cpu.len() { "," } else { "" }
        );
    }
    println!("  ],");
    println!("  \"top_memory\": [");
    for (i, row) in by_mem.iter().enumerate() {
        println!(
            "    {{\"pid\":{},\"name\":\"{}\",\"working_set_bytes\":{}}}{}",
            row.0,
            escape(&row.1),
            row.3,
            if i + 1 < by_mem.len() { "," } else { "" }
        );
    }
    println!("  ]");
    println!("}}");
}
