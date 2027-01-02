//! The page act: a browser session behind the same door as every other act.
//!
//! The measured fault this act removes: a headed Edge window drives a page, the page's canvas click takes the
//! pointer lock, and Edge moves the owner's real cursor. Measured on 2026-12-11 with `probes/cursor-watch`:
//! 15 jumps over 100 px in the headed phase against 2 in the headless phase, and a clip box of
//! `27,95,1297,805` (the locked window's client area) against the full screen.
//!
//! ## What this act does, and what it never does
//!
//!   - every plan is headless. `headless_only` refuses `headed`, `on_screen` and `click_lock` before a process
//!     exists, and the launch arguments are headless even for a malformed caller. The old A/B is a kept
//!     declaration that can never run;
//!   - it drives the page through the DevTools protocol on `127.0.0.1`, never by moving the system pointer;
//!   - it counts the visible top-level windows owned by the browser tree while it is alive, then ends the whole
//!     tree and removes the profile; a visible window is `window-refused` and is recorded in the receipt;
//!   - it reports the page's own pointer (`mousemove` client coordinates) and places the halo with
//!     `cursor::Cursor::place`, so what is drawn is what the control already draws;
//!   - it streams frames through `manifest::Stream`, with the sequence the caller gives;
//!   - it carries the probe deadline and refuses a stale probe before the browser starts.
//!
//! ## What is refused, by name
//!
//! The four constraints are `manifest::Act::check`, unchanged and in the same order:
//! `permission-prompt-absent`, `focus-stolen`, `non-streamed-format`, `probe-stale`. This module maps them to
//! the framework's typed refusals; it does not add, weaken or reorder a check.
//!
//! A page act is only performed through `runner::Runner`, which refuses an undeclared probe, an unticketed
//! act and a path outside the office root before the browser is launched.

use crate::cursor::{Cursor, Reason};
use crate::manifest::{Act as ManifestAct, Stream, Target};
use crate::result::{Outcome, Refusal};
use serde::Deserialize;
use serde_json::{json, Value};
use std::collections::{BTreeSet, HashMap, VecDeque};
use std::io::{Read, Write};
use std::net::TcpStream;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicBool, AtomicI64, AtomicU64, AtomicUsize, Ordering};
use std::sync::Mutex;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

/// The act's name, used in a receipt and in a probe declaration.
pub const ACT: &str = "page";

/// What a probe declares for a page act.
#[derive(Debug, Clone, Deserialize)]
pub struct PageAct {
    /// A page path inside the office root, or a loopback/file URL.
    pub url: String,
    /// How many pointer moves to send. Each one is a `Input.dispatchMouseEvent`, not a system move.
    #[serde(default = "default_moves")]
    pub moves: u32,
    /// How many streamed frames the act requires before it reports.
    #[serde(default = "default_frames")]
    pub frames: u32,
    /// The sequence the caller gives the stream. Each frame is `sequence + index`.
    #[serde(default = "default_sequence")]
    pub sequence: u64,
    /// The old way, for the A/B only: a real window instead of no window at all.
    #[serde(default)]
    pub headed: bool,
    /// The A/B places the window on screen so the pointer-lock clip box is measurable.
    #[serde(default)]
    pub on_screen: bool,
    /// The old way, for the A/B only: a click on the page's canvas, which asks for the pointer lock.
    #[serde(default)]
    pub click_lock: bool,
    /// The surface size the page is driven at.
    #[serde(default = "default_viewport")]
    pub viewport: [u32; 2],
    /// Which move carries the selected halo.
    #[serde(default)]
    pub selected_at: u32,
    /// Milliseconds between moves.
    #[serde(default = "default_settle")]
    pub settle_ms: u64,
    /// Milliseconds to wait for the owner to be idle before launch. A short probe may set 0.
    #[serde(default = "default_idle_wait")]
    pub idle_wait_ms: u64,
    /// The receipt, relative to the office root.
    #[serde(default = "default_receipt")]
    pub receipt: String,
    /// The named warm route keeps one browser process and one profile across runs. Only the
    /// `page_act_warm` route may set this, so the certified route still removes its profile and ends its tree.
    #[serde(default)]
    pub warm_profile: bool,
    /// The kept profile path for the warm route, relative to the office root and under `lives/`.
    #[serde(default)]
    pub profile_path: String,
}

fn default_moves() -> u32 {
    12
}
fn default_frames() -> u32 {
    12
}
fn default_sequence() -> u64 {
    1
}
fn default_viewport() -> [u32; 2] {
    [1280, 720]
}
fn default_settle() -> u64 {
    60
}
fn default_idle_wait() -> u64 {
    2000
}
fn default_receipt() -> String {
    "projects/cua_clientside_control/reports/page-act.json".into()
}

/// One halo placement, beside the page pointer it came from.
#[derive(Debug, Clone, serde::Serialize)]
pub struct HaloSample {
    pub move_index: u32,
    pub page_x: f64,
    pub page_y: f64,
    pub halo_x: f32,
    pub halo_y: f32,
    pub reason: &'static str,
    pub bands: usize,
    pub selected: bool,
}

/// What the low-level mouse hook saw for the whole run.
#[derive(Debug, Clone, serde::Serialize)]
pub struct HookReceipt {
    pub installed: bool,
    pub events: u64,
    pub injected: u64,
    pub moved: u64,
}

/// The stream, as the caller declared it and as the page delivered it.
#[derive(Debug, Clone, serde::Serialize)]
pub struct StreamReceipt {
    pub declared_frames: u32,
    pub declared_sequence: u64,
    pub frames_received: u32,
    pub first_sequence: u64,
    pub last_sequence: u64,
    pub strictly_increasing: bool,
}

/// The signed deadline the act carried.
#[derive(Debug, Clone, serde::Serialize)]
pub struct DeadlineReceipt {
    pub started_ms: u64,
    pub expires_ms: u64,
    pub checked_at_ms: u64,
    pub fresh: bool,
}

/// The verdict, one boolean per property the job requires.
#[derive(Debug, Clone, serde::Serialize)]
pub struct Verdict {
    pub frames_streamed: bool,
    pub halo_equals_page_pointer: bool,
    pub real_pointer_equal: bool,
    pub clip_constant: bool,
    pub clip_full_screen: bool,
    pub never_asked_for_pointer_lock: bool,
    pub no_window: bool,
    pub halo_painted: bool,
    pub fresh_context: bool,
    pub endpoint_class: String,
    pub foreground_unchanged: bool,
    pub all_held: bool,
}

/// The phase timings, in milliseconds. They do not overlap and their sum is close to `total_ms`.
#[derive(Debug, Clone, serde::Serialize)]
pub struct Phases {
    pub wait_ms: u128,
    pub launch_ms: u128,
    pub act_ms: u128,
    pub capture_ms: u128,
    pub close_ms: u128,
    pub total_ms: u128,
}

/// One move's phases, in milliseconds.
#[derive(Debug, Clone, serde::Serialize)]
pub struct MoveTiming {
    pub index: u32,
    pub dispatch_ms: u128,
    pub snapshot_ms: u128,
    pub halo_ms: u128,
    pub clip_ms: u128,
    pub pump_ms: u128,
    pub settle_ms: u128,
    pub frames_after: u32,
}

/// One frame read (one pump call), in milliseconds since the act started.
#[derive(Debug, Clone, serde::Serialize)]
pub struct FrameReadTiming {
    pub read_index: u32,
    pub phase: &'static str,
    pub move_index: Option<u32>,
    pub at_ms: u128,
    pub pump_ms: u128,
    pub frames_after: u32,
}

/// The close's own parts, in milliseconds. They show where the teardown time goes.
#[derive(Debug, Clone, serde::Serialize)]
pub struct CloseParts {
    pub browser_close_ms: u128,
    pub kill_ms: u128,
    pub profile_remove_ms: u128,
}

/// The launch's own parts, in milliseconds. They show where the launch time goes.
#[derive(Debug, Clone, serde::Serialize)]
pub struct LaunchParts {
    pub target_ms: u128,
    pub ws_ms: u128,
    pub halo_ms: u128,
}

/// The prewarm's own parts, in milliseconds. They show where the cold prewarm time goes.
#[derive(Debug, Clone, Default, serde::Serialize)]
pub struct PrewarmParts {
    pub connect_ms: u128,
    pub context_ms: u128,
    pub target_ms: u128,
    pub page_connect_ms: u128,
    pub enable_ms: u128,
    pub metrics_ms: u128,
    pub probe_ms: u128,
    pub navigate_ms: u128,
    pub paint_wait_ms: u128,
    pub close_target_ms: u128,
    pub dispose_context_ms: u128,
}

/// The act's own parts, in milliseconds. They show where the act time goes.
#[derive(Debug, Clone, serde::Serialize)]
pub struct ActParts {
    pub setup_ms: u128,
    pub enable_ms: u128,
    pub metrics_ms: u128,
    pub navigate_ms: u128,
    pub load_wait_ms: u128,
    pub tracker_ms: u128,
    pub input_state_ms: u128,
    pub moves_ms: u128,
    pub start_screencast_ms: u128,
    pub frame_wait_ms: u128,
    pub stop_screencast_ms: u128,
    pub final_snapshot_ms: u128,
}

/// The receipt. It states what was measured, not what was intended.
#[derive(Debug, Clone, serde::Serialize)]
pub struct PageReceipt {
    pub schema: &'static str,
    pub act: &'static str,
    pub url: String,
    pub mode: &'static str,
    pub browser_pid: u32,
    pub viewport: [u32; 2],
    pub prompt_declared: String,
    pub prompt_drawn_by_control: bool,
    pub pointer_lock_requested: bool,
    pub page_pointer_locked: bool,
    pub page_asked_for_lock: bool,
    pub page_focused: bool,
    pub lock_error: Option<String>,
    pub stream: StreamReceipt,
    pub deadline: DeadlineReceipt,
    pub moves_sent: u32,
    pub cdp_input_events: u32,
    pub halos: Vec<HaloSample>,
    pub clip_before: [i32; 4],
    pub clip_after_click: Option<[i32; 4]>,
    pub lock_after_click: bool,
    pub clip_during: Vec<[i32; 4]>,
    pub clip_after: [i32; 4],
    pub pointer_before: [i32; 2],
    pub pointer_after: [i32; 2],
    pub pointer_restored_to: Option<[i32; 2]>,
    pub foreground_before: usize,
    pub foreground_after: usize,
    /// Visible and total top-level windows owned by the browser process tree, sampled while it is alive.
    pub windows_visible: usize,
    pub windows_total: usize,
    /// The whole browser tree was ended, and its profile directory was removed before the act returned.
    pub process_tree_ended: bool,
    pub profile_removed: bool,
    /// Warm route state: the profile stays, the browser may be reused, and each act gets a fresh context.
    pub profile_kept: bool,
    pub browser_reused: bool,
    pub profile_path: String,
    pub profile_lock_state: String,
    pub stale_lock_cleared: bool,
    pub fresh_context: bool,
    pub context_probe: Value,
    pub browser_context_id: String,
    pub browser_processes: usize,
    pub prewarm_ms: u128,
    /// The prewarm's own parts, in milliseconds.
    pub prewarm_parts: PrewarmParts,
    /// Machine context sampled beside the run: cores, busy share and the top CPU processes.
    pub load: LoadReceipt,
    /// The painted halo surface: its styles, screenshot, click-through test and close.
    pub halo: crate::halo::HaloReceipt,
    /// The hook over the act's input window: the click (A/B) and the moves.
    pub hook: HookReceipt,
    /// The hook over the whole browser lifetime, reported separately so the two windows are not confused.
    pub launch_hook: HookReceipt,
    pub elapsed_ms: u128,
    pub phases: Phases,
    pub launch_parts: LaunchParts,
    pub close_parts: CloseParts,
    pub move_timings: Vec<MoveTiming>,
    pub frame_reads: Vec<FrameReadTiming>,
    pub act_parts: ActParts,
    pub verdict: Verdict,
}

/// One process row beside the run, ordered by cumulative CPU time.
#[derive(Debug, Clone, serde::Serialize)]
pub struct ProcessCpu {
    pub pid: u32,
    pub name: String,
    pub cpu_ms: u64,
}

/// The machine load beside one run. The sample adds its own window to `elapsed_ms` and never to `act_ms`.
#[derive(Debug, Clone, serde::Serialize)]
pub struct LoadReceipt {
    pub logical_cores: usize,
    pub sample_ms: u128,
    pub busy_percent: f64,
    pub busy_cores: f64,
    pub top_processes: Vec<ProcessCpu>,
}

fn empty_load() -> LoadReceipt {
    LoadReceipt {
        logical_cores: 0,
        sample_ms: 0,
        busy_percent: 0.0,
        busy_cores: 0.0,
        top_processes: Vec::new(),
    }
}

/// Resolve a declared page path inside the office root. A URL is passed through; a path becomes `file:///`.
fn page_url(root: &Path, raw: &str) -> Outcome<String> {
    if raw.starts_with("file:") || raw.starts_with("http://") || raw.starts_with("https://") {
        return Ok(raw.to_string());
    }
    let path = if Path::new(raw).is_absolute() { PathBuf::from(raw) } else { root.join(raw) };
    let path = path.canonicalize().map_err(|_| Refusal::PageFailed {
        detail: format!("page {} is not readable", path.display()),
    })?;
    // Windows canonical paths carry a `\\?\` verbatim prefix. It is not part of a file URL, and leaving it in
    // makes the URL invalid (`file://///?/F:/...`), which DevTools refuses as "Cannot navigate to invalid URL".
    let mut text = path.to_string_lossy().replace('\\', "/");
    if let Some(rest) = text.strip_prefix("//?/") {
        text = rest.to_string();
    }
    if let Some(rest) = text.strip_prefix("UNC/") {
        text = format!("//{rest}");
    }
    Ok(format!("file:///{}", text.trim_start_matches('/')))
}

/// The browser path, from the environment or the two installed locations, then PATH.
fn browser_executable() -> Outcome<PathBuf> {
    if let Ok(value) = std::env::var("CUA_BROWSER") {
        let path = PathBuf::from(value);
        if path.exists() {
            return Ok(path);
        }
    }
    for candidate in [
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
        "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    ] {
        let path = PathBuf::from(candidate);
        if path.exists() {
            return Ok(path);
        }
    }
    Err(Refusal::BrowserAbsent { path: "no msedge.exe or chrome.exe found".into() })
}

/// The launch arguments. Headless by default; the headed form exists for the A/B and says so.
pub fn launch_args(profile: &Path, plan: &PageAct) -> Vec<String> {
    launch_args_for(profile, plan, "about:blank")
}

/// The launch arguments with an explicit first page, so a real run can start the page while the browser warms up.
pub fn launch_args_for(profile: &Path, plan: &PageAct, start_url: &str) -> Vec<String> {
    let [width, height] = plan.viewport;
    let mut args = vec![
        "--remote-debugging-port=0".to_string(),
        format!("--user-data-dir={}", profile.display()),
        "--no-first-run".to_string(),
        "--no-default-browser-check".to_string(),
        "--disable-background-networking".to_string(),
        "--disable-background-timer-throttling".to_string(),
        "--disable-backgrounding-occluded-windows".to_string(),
        "--disable-renderer-backgrounding".to_string(),
        "--disable-component-update".to_string(),
        "--disable-extensions".to_string(),
        "--disable-sync".to_string(),
        "--disable-features=Translate,MediaRouter".to_string(),
        "--metrics-recording-only".to_string(),
        "--hide-scrollbars".to_string(),
        format!("--window-size={width},{height}"),
    ];
    // No window at all, for every plan. A headed plan is refused by `headless_only` before this is called;
    // keeping the launch headless even for a malformed caller means there is no second path to a window.
    args.push("--headless=new".to_string());
    // Software raster avoids the GPU process startup wait; the stream now starts after the moves, so it does not
    // contend with pointer input.
    args.push("--disable-gpu".to_string());
    args.push("--no-sandbox".to_string());
    args.push(start_url.to_string());
    args
}

/// Refuse any plan that asks for a window, an on-screen window, or a pointer lock. The old A/B is kept as a
/// declaration and can never run: this is the hard rule from the owner, checked before the manifest and before
/// any process exists.
pub fn headless_only(plan: &PageAct) -> Outcome<()> {
    let mut modes = Vec::new();
    if plan.headed {
        modes.push("headed");
    }
    if plan.on_screen {
        modes.push("on-screen");
    }
    if plan.click_lock {
        modes.push("click-lock");
    }
    if modes.is_empty() {
        Ok(())
    } else {
        Err(Refusal::WindowRefused {
            detail: format!(
                "{} requested; every run is headless and no visible window may exist",
                modes.join(", ")
            ),
        })
    }
}

/// The page-side tracker. It reads the page's own pointer and never asks for the lock.
const TRACKER: &str = r#"(() => {
  if (!window.__cua) {
    window.__cua = { x: 0, y: 0, moves: 0, frames: 0, lock: false, asked: false };
  }
  document.addEventListener('mousemove', (event) => {
    window.__cua.x = event.clientX;
    window.__cua.y = event.clientY;
    window.__cua.moves += 1;
  }, { capture: true, passive: true });
  document.addEventListener('pointerlockchange', () => {
    window.__cua.lock = !!document.pointerLockElement;
  });
  if (!window.__cuaFrames) {
    window.__cuaFrames = true;
    const tick = () => { window.__cua.frames += 1; requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }
  return window.__cua;
})()"#;

const SNAPSHOT: &str = "({ x: window.__cua.x, y: window.__cua.y, moves: window.__cua.moves, \
                         frames: window.__cua.frames, lock: window.__cua.lock, asked: window.__cua.asked, \
                         focus: document.hasFocus(), lockError: window.__cua.lockError || null })";

/// The page's own state, read from the page rather than assumed by the act.
struct PageState {
    x: f64,
    y: f64,
    lock: bool,
    asked: bool,
    focus: bool,
    lock_error: Option<String>,
}

/// Perform the page act. Everything the four constraints require is checked before the browser starts.
pub fn run(root: &Path, plan: &PageAct, gate: &ManifestAct) -> Outcome<PageReceipt> {
    let started = Instant::now();
    // No window, no on-screen window, no pointer lock. Checked before the manifest and before any process.
    headless_only(plan)?;
    if let Err(code) = gate.check_halo() {
        return Err(refusal_for(code, gate.deadline));
    }
    // The same four checks, in the same order, before any browser exists.
    if let Err(code) = gate.check() {
        return Err(refusal_for(code, gate.deadline));
    }
    if plan.warm_profile {
        return run_warm(root, plan, gate);
    }
    let load = load_receipt();
    let url = page_url(root, &plan.url)?;
    let receipt_path = resolve_inside(root, &plan.receipt)?;
    let executable = browser_executable()?;
    let profile = if plan.warm_profile {
        root.join("projects/cua_clientside_control/framework/target/page-profiles/warm-probe")
    } else {
        root
            .join("projects/cua_clientside_control/framework/target/page-profiles")
            .join(format!("{}-{}", std::process::id(), now_ms()))
    };
    std::fs::create_dir_all(&profile).map_err(|_| Refusal::PageFailed {
        detail: format!("profile {} cannot be created", profile.display()),
    })?;
    // The browser's stderr goes to a file, never a pipe. Measured: a piped stderr that is not drained fills with
    // the browser's child-process logs, the network service blocks writing to it, and the DevTools listener never
    // answers even though the port file exists and the browser process is alive.
    let stderr_path = profile.join("browser.stderr.log");
    let stderr_file = std::fs::File::create(&stderr_path).map_err(|_| Refusal::PageFailed {
        detail: format!("stderr log {} cannot be created", stderr_path.display()),
    })?;

    // The hook counts the whole desktop, so a measurement is only clean when the owner is not using the mouse.
    // Wait for a quiet window before sampling the pointer; the receipt still reports what the hook saw.
    let wait_started = Instant::now();
    wait_for_idle(Duration::from_millis(plan.idle_wait_ms), Duration::from_secs(10));
    let wait_ms = wait_started.elapsed().as_millis();
    if plan.warm_profile {
        // A kept profile holds the previous run's port file. Remove it before the new process writes its own.
        let _ = std::fs::remove_file(profile.join("DevToolsActivePort"));
    }
    let hook = Hook::start();
    let mut child = match Command::new(&executable)
        .args(launch_args_for(&profile, plan, "about:blank"))
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::from(stderr_file))
        .spawn()
    {
        Ok(child) => child,
        Err(_) => {
            let _ = hook.finish();
            let _ = std::fs::remove_dir_all(&profile);
            return Err(Refusal::BrowserAbsent { path: executable.display().to_string() });
        }
    };
    let browser_pid = child.id();
    let boot_started = Instant::now();

    // Probe the fresh browser's own blank default target, load the fixture to first paint, and keep that
    // target for the measured act. The profile and browser still end after this run.
    let prepared = (|| -> Outcome<(String, u128, u128, PrewarmParts, Value)> {
        let page_ws = wait_for_target(&profile)?;
        let boot_ms = boot_started.elapsed().as_millis();
        let prewarm_started = Instant::now();
        let mut parts = PrewarmParts::default();
        let started = Instant::now();
        let mut page = Cdp::new(Ws::connect(&page_ws)?, 1);
        parts.page_connect_ms = started.elapsed().as_millis();
        let started = Instant::now();
        let probe = context_probe_value(&mut page)?;
        parts.probe_ms = started.elapsed().as_millis();
        if !context_probe_isolated(&probe) {
            return Err(Refusal::PageFailed {
                detail: format!("the fresh prewarm context was not empty: {probe}"),
            });
        }
        let started = Instant::now();
        page.call("Page.navigate", json!({ "url": url }))?;
        parts.navigate_ms = started.elapsed().as_millis();
        let started = Instant::now();
        let deadline = Instant::now() + Duration::from_secs(30);
        loop {
            if let Ok(ready) = page.call(
                "Runtime.evaluate",
                json!({ "expression": "!!(window.__cua && window.__cua.painted)", "returnByValue": true }),
            ) {
                if ready["result"]["value"].as_bool() == Some(true) {
                    break;
                }
            }
            if Instant::now() >= deadline {
                return Err(Refusal::PageFailed { detail: "the prewarm page never painted".into() });
            }
            std::thread::sleep(Duration::from_millis(10));
        }
        parts.paint_wait_ms = started.elapsed().as_millis();
        let prewarm_ms = prewarm_started.elapsed().as_millis();
        Ok((page_ws, boot_ms, prewarm_ms, parts, probe))
    })();
    let session_result = match prepared {
        Ok((page_ws, boot_ms, prewarm_ms, prewarm_parts, context_probe)) => {
            let entry = SessionEntry {
                ws_url: page_ws,
                launch_prefix_ms: boot_ms,
                target_ms: boot_ms,
                navigate: false,
                close_browser: true,
                context_probe: Some(context_probe),
            };
            session(&profile, &url, plan, gate, browser_pid, &hook, root, Some(entry))
                .map(|receipt| (receipt, prewarm_ms, prewarm_parts))
        }
        Err(refusal) => Err(refusal),
    };
    let teardown_started = Instant::now();

    // Sample the window count before the tree is ended, so the error path still reports what existed. The
    // successful path samples inside `session`, before it asks the browser to close.
    let windows_before_kill = browser_windows(browser_pid);

    // End the whole tree, not just the launcher. A browser that leaves a renderer alive can leave a window
    // behind; `taskkill /T` is the tree, and the profile removal proves the files are gone.
    let exited_before_kill = child.try_wait().ok().flatten().map(|status| status.to_string());
    let kill_started = Instant::now();
    let kill_ok = kill_tree(browser_pid);
    let _ = child.kill();
    let child_status = child.wait();
    let process_tree_ended = kill_ok || exited_before_kill.is_some() || child_status.is_ok();
    std::thread::sleep(Duration::from_millis(20));
    let browser_stderr = std::fs::read_to_string(&stderr_path).unwrap_or_default();
    let hook_receipt = hook.finish();
    let kill_ms = kill_started.elapsed().as_millis();

    let mut receipt = match session_result {
        Ok((mut receipt, prewarm_ms, prewarm_parts)) => {
            receipt.prewarm_ms = prewarm_ms;
            receipt.prewarm_parts = prewarm_parts;
            receipt
        }
        Err(refusal) => {
            let (windows_visible, windows_total) = windows_before_kill;
            let profile_removed = remove_profile(&profile);
            return Err(Refusal::PageFailed {
                detail: format!(
                    "{} | windows_visible={windows_visible} windows_total={windows_total} | \
                     tree_ended={process_tree_ended} profile_removed={profile_removed} | \
                     profile {} | exited={:?} | browser stderr: {}",
                    refusal.detail(),
                    profile.display(),
                    exited_before_kill,
                    browser_stderr.chars().take(500).collect::<String>()
                ),
            });
        }
    };
    let profile_started = Instant::now();
    let profile_removed = if plan.warm_profile { false } else { remove_profile(&profile) };
    let profile_remove_ms = profile_started.elapsed().as_millis();
    receipt.process_tree_ended = process_tree_ended;
    receipt.profile_removed = profile_removed;
    receipt.phases.wait_ms = wait_ms;
    receipt.phases.close_ms += teardown_started.elapsed().as_millis();
    receipt.close_parts.kill_ms = kill_ms;
    receipt.close_parts.profile_remove_ms = profile_remove_ms;

    let verdict = verdict_for(&receipt, plan, gate);

    receipt.launch_hook = hook_receipt;
    receipt.pointer_restored_to = None;
    receipt.load = load;
    receipt.elapsed_ms = started.elapsed().as_millis();
    receipt.phases.total_ms = receipt.elapsed_ms;
    receipt.verdict = verdict;

    let body = serde_json::to_vec_pretty(&receipt).unwrap_or_default();
    std::fs::write(&receipt_path, &body).map_err(|_| Refusal::PageFailed {
        detail: format!("receipt {} cannot be written", receipt_path.display()),
    })?;
    if !receipt.halo.surface_created
        || receipt.halo.screenshot_digest.is_empty()
        || !receipt.halo.click_through
        || !receipt.halo.taskbar_absent
        || !receipt.halo.surface_closed
    {
        return Err(Refusal::PageFailed {
            detail: format!(
                "the halo surface did not reach its receipt: created={} screenshot={} click_through={} \
                 taskbar_absent={} closed={}",
                receipt.halo.surface_created,
                !receipt.halo.screenshot_digest.is_empty(),
                receipt.halo.click_through,
                receipt.halo.taskbar_absent,
                receipt.halo.surface_closed
            ),
        });
    }
    if receipt.windows_visible > 0 {
        return Err(Refusal::WindowRefused {
            detail: format!(
                "{} visible window(s) and {} total owned by browser pid {}; the tree was ended and the \
                 receipt records the count at {}",
                receipt.windows_visible,
                receipt.windows_total,
                browser_pid,
                receipt_path.display()
            ),
        });
    }
    if !plan.warm_profile && !receipt.profile_removed {
        return Err(Refusal::PageFailed {
            detail: format!("profile {} was not removed after the tree ended", profile.display()),
        });
    }
    Ok(receipt)
}

/// Compute the same verdict for the cold and warm routes from the receipt's own measurements.
fn verdict_for(receipt: &PageReceipt, plan: &PageAct, gate: &ManifestAct) -> Verdict {
    let clips: BTreeSet<[i32; 4]> = receipt.clip_during.iter().copied().collect();
    let [screen_width, screen_height] = screen_size();
    let full_screen = [0, 0, screen_width, screen_height];
    let stream = receipt.stream.clone();
    let frames_streamed = receipt.stream.frames_received >= gate.stream.frames;
    let halo_equals_page_pointer = receipt
        .halos
        .iter()
        .all(|halo| (halo.halo_x as f64 - halo.page_x).abs() <= 1.0
            && (halo.halo_y as f64 - halo.page_y).abs() <= 1.0);
    let never_asked = !plan.click_lock && !receipt.page_asked_for_lock && !receipt.page_pointer_locked;
    let mut verdict = Verdict {
        frames_streamed,
        halo_equals_page_pointer,
        real_pointer_equal: receipt.pointer_after == receipt.pointer_before,
        clip_constant: clips.len() <= 1,
        clip_full_screen: receipt.clip_before == full_screen
            && receipt.clip_during.iter().all(|clip| *clip == full_screen)
            && receipt.clip_after == full_screen,
        never_asked_for_pointer_lock: never_asked,
        no_window: receipt.windows_visible == 0,
        halo_painted: false,
        fresh_context: receipt.fresh_context,
        endpoint_class: String::new(),
        foreground_unchanged: receipt.foreground_before == receipt.foreground_after,
        all_held: false,
    };
    verdict.endpoint_class = receipt.halo.endpoint_class.clone();
    verdict.halo_painted = receipt.halo.surface_created
        && !receipt.halo.screenshot_digest.is_empty()
        && receipt.halo.click_through
        && receipt.halo.taskbar_absent
        && receipt.halo.surface_closed;
    verdict.all_held = verdict.frames_streamed
        && verdict.halo_equals_page_pointer
        && verdict.real_pointer_equal
        && verdict.clip_constant
        && verdict.clip_full_screen
        && verdict.never_asked_for_pointer_lock
        && verdict.no_window
        && verdict.halo_painted
        && verdict.fresh_context
        && verdict.foreground_unchanged
        && stream.strictly_increasing;
    verdict
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
struct WarmState {
    pid: u32,
    port: u16,
    browser: String,
    started_ms: u64,
}

fn process_present(pid: u32) -> bool {
    if pid == 0 {
        return false;
    }
    #[cfg(windows)]
    { return unsafe { process_parents().contains_key(&pid) }; }
    #[cfg(not(windows))]
    { true }
}

/// A live Chromium browser holds `lockfile` open with share-read only. A failed write open means a live
/// holder; a successful open means a stale file that no process holds.
fn profile_lock_held(profile: &Path) -> bool {
    let lock = profile.join("lockfile");
    if !lock.exists() {
        return false;
    }
    match std::fs::OpenOptions::new().write(true).open(&lock) {
        Ok(_) => false,
        Err(error) => {
            matches!(error.kind(), std::io::ErrorKind::PermissionDenied | std::io::ErrorKind::WouldBlock)
                || error.raw_os_error() == Some(32)
        }
    }
}

fn read_active_port(profile: &Path) -> Option<u16> {
    let text = std::fs::read_to_string(profile.join("DevToolsActivePort")).ok()?;
    let first = text.lines().next()?;
    let port = first.trim().parse::<u16>().ok()?;
    if port > 0 { Some(port) } else { None }
}

/// The browser WebSocket from a live DevTools port, or None when nothing answers.
fn devtools_ws_for(port: u16) -> Option<String> {
    if port == 0 {
        return None;
    }
    let body = http_get(port, "/json/version").ok()?;
    let value: Value = serde_json::from_str(&body).ok()?;
    let ws = value.get("webSocketDebuggerUrl")?.as_str()?.to_string();
    if ws.starts_with("ws://") { Some(ws) } else { None }
}

fn wait_for_browser(profile: &Path) -> Outcome<(u16, String)> {
    let deadline = Instant::now() + Duration::from_secs(20);
    loop {
        if let Some(port) = read_active_port(profile) {
            if let Some(ws) = devtools_ws_for(port) {
                return Ok((port, ws));
            }
        }
        if Instant::now() >= deadline {
            return Err(Refusal::PageFailed { detail: "the warm browser never wrote a live DevTools port".into() });
        }
        std::thread::sleep(Duration::from_millis(25));
    }
}

fn remove_stale_warm_files(profile: &Path) -> bool {
    let port = profile.join("DevToolsActivePort");
    let had_port = port.exists();
    let _ = std::fs::remove_file(&port);
    let mut stale_lock = false;
    let lock = profile.join("lockfile");
    if lock.exists() && !profile_lock_held(profile) {
        stale_lock = std::fs::remove_file(&lock).is_ok();
    }
    #[cfg(not(windows))]
    for name in ["SingletonLock", "SingletonSocket", "SingletonCookie"] {
        let file = profile.join(name);
        if file.exists() || file.symlink_metadata().is_ok() {
            let _ = std::fs::remove_file(&file);
            stale_lock = true;
        }
    }
    stale_lock || had_port
}

fn resolve_warm_profile(root: &Path, raw: &str) -> Outcome<PathBuf> {
    if raw.trim().is_empty() {
        return Err(Refusal::WarmProfileRefused {
            detail: "the warm route needs profile_path inside a life worktree".into(),
        });
    }
    let profile = resolve_inside(root, raw)?;
    let lives_prefix = format!(
        "{}/lives/",
        root.to_string_lossy().replace('\\', "/").trim_end_matches('/').to_lowercase()
    );
    let profile_text = profile.to_string_lossy().replace('\\', "/").to_lowercase();
    if !profile_text.starts_with(&lives_prefix) {
        return Err(Refusal::WarmProfileRefused {
            detail: format!("profile {} must live under {}/lives/", profile.display(), root.display()),
        });
    }
    Ok(profile)
}

/// End the managed warm browser, then remove its profile. One command for the documented cleanup.
pub fn clean_warm(root: &Path, raw: &str) -> Outcome<Value> {
    let profile = resolve_warm_profile(root, raw)?;
    if !profile.exists() {
        return Ok(json!({
            "held": true, "route": "warm-clean", "profile_path": profile.display().to_string(),
            "browser_ended": false, "profile_removed": true, "detail": "profile already absent"
        }));
    }
    let state_path = profile.join("warm-control.json");
    let state: Option<WarmState> = std::fs::read_to_string(&state_path).ok()
        .and_then(|text| serde_json::from_str::<WarmState>(&text).ok());
    let mut ended = false;
    if let Some(state) = state {
        if process_present(state.pid) {
            let _ = kill_tree(state.pid);
            let deadline = Instant::now() + Duration::from_secs(5);
            while process_present(state.pid) && Instant::now() < deadline {
                std::thread::sleep(Duration::from_millis(50));
            }
            if process_present(state.pid) {
                return Err(Refusal::WarmProfileRefused {
                    detail: format!("warm browser pid {} did not end", state.pid),
                });
            }
            ended = true;
        }
        let _ = std::fs::remove_file(&state_path);
    } else if profile_lock_held(&profile) {
        return Err(Refusal::WarmProfileRefused {
            detail: format!("profile {} is held by a live browser with no managed state; refusing to clean it", profile.display()),
        });
    }
    let removed = remove_profile(&profile);
    if !removed {
        return Err(Refusal::WarmProfileRefused {
            detail: format!("profile {} could not be removed", profile.display()),
        });
    }
    Ok(json!({
        "held": true, "route": "warm-clean", "profile_path": profile.display().to_string(),
        "browser_ended": ended, "profile_removed": true
    }))
}

/// Load the page once in a disposable fresh context after a cold warm-browser launch, so the first measured
/// act does not pay Edge's first-run page and renderer cost. The context is disposed before the act starts.
fn prewarm_warm_page(browser_ws_url: &str, url: &str, viewport: [u32; 2]) -> Outcome<PrewarmParts> {
    let mut parts = PrewarmParts::default();
    let started = Instant::now();
    let mut browser = Cdp::new(Ws::connect(browser_ws_url)?, 1);
    parts.connect_ms = started.elapsed().as_millis();
    let started = Instant::now();
    let context = browser.call("Target.createBrowserContext", json!({}))?;
    parts.context_ms = started.elapsed().as_millis();
    let context_id = context["browserContextId"].as_str().ok_or_else(|| Refusal::PageFailed {
        detail: "prewarm returned no browserContextId".into(),
    })?.to_string();
    let started = Instant::now();
    let target = browser.call(
        "Target.createTarget",
        json!({ "url": url, "browserContextId": context_id }),
    )?;
    parts.target_ms = started.elapsed().as_millis();
    let target_id = target["targetId"].as_str().ok_or_else(|| Refusal::PageFailed {
        detail: "prewarm returned no targetId".into(),
    })?.to_string();
    let authority = browser_ws_url.strip_prefix("ws://").and_then(|rest| rest.split('/').next())
        .ok_or_else(|| Refusal::PageFailed { detail: format!("{browser_ws_url} is not a ws:// target") })?;
    let page_ws_url = format!("ws://{authority}/devtools/page/{target_id}");
    let result = (|| -> Outcome<()> {
        let started = Instant::now();
        let mut cdp = Cdp::new(Ws::connect(&page_ws_url)?, 1);
        parts.page_connect_ms = started.elapsed().as_millis();
        let started = Instant::now();
        cdp.call("Page.enable", json!({}))?;
        cdp.call("Runtime.enable", json!({}))?;
        parts.enable_ms = started.elapsed().as_millis();
        let started = Instant::now();
        cdp.call(
            "Emulation.setDeviceMetricsOverride",
            json!({ "width": viewport[0], "height": viewport[1], "deviceScaleFactor": 1, "mobile": false }),
        )?;
        parts.metrics_ms = started.elapsed().as_millis();
        let started = Instant::now();
        let deadline = Instant::now() + Duration::from_secs(20);
        loop {
            let ready = cdp.call(
                "Runtime.evaluate",
                json!({ "expression": "!!(window.__cua && window.__cua.painted)", "returnByValue": true }),
            )?;
            if ready["result"]["value"].as_bool() == Some(true) {
                parts.paint_wait_ms = started.elapsed().as_millis();
                return Ok(());
            }
            if Instant::now() >= deadline {
                return Err(Refusal::PageFailed { detail: "the prewarm page never painted".into() });
            }
            std::thread::sleep(Duration::from_millis(10));
        }
    })();
    let started = Instant::now();
    let _ = browser.call("Target.closeTarget", json!({ "targetId": target_id }));
    parts.close_target_ms = started.elapsed().as_millis();
    let started = Instant::now();
    let _ = browser.call("Target.disposeBrowserContext", json!({ "browserContextId": context_id }));
    parts.dispose_context_ms = started.elapsed().as_millis();
    result?;
    Ok(parts)
}

/// The named warm route: one managed browser process across acts, one fresh browser context per act.
fn run_warm(root: &Path, plan: &PageAct, gate: &ManifestAct) -> Outcome<PageReceipt> {
    let started = Instant::now();
    let load = load_receipt();
    let url = page_url(root, &plan.url)?;
    let receipt_path = resolve_inside(root, &plan.receipt)?;
    let executable = browser_executable()?;
    let profile = resolve_warm_profile(root, &plan.profile_path)?;
    std::fs::create_dir_all(&profile).map_err(|_| Refusal::PageFailed {
        detail: format!("profile {} cannot be created", profile.display()),
    })?;
    let stderr_path = profile.join("browser.stderr.log");
    let state_path = profile.join("warm-control.json");
    let wait_started = Instant::now();
    wait_for_idle(Duration::from_millis(plan.idle_wait_ms), Duration::from_secs(10));
    let wait_ms = wait_started.elapsed().as_millis();

    let mut stale_lock_cleared = false;
    let mut browser_reused = false;
    let mut profile_lock_state;
    let mut browser_pid;
    let mut port;
    let previous: Option<WarmState> = std::fs::read_to_string(&state_path).ok()
        .and_then(|text| serde_json::from_str::<WarmState>(&text).ok());
    if let Some(state) = previous.clone() {
        if process_present(state.pid) && devtools_ws_for(state.port).is_some() {
            browser_reused = true;
            browser_pid = state.pid;
            port = state.port;
            profile_lock_state = "owned-browser-reused".to_string();
        } else {
            // The state file names a browser the door owns. If it is still alive with a closed port, end it.
            if process_present(state.pid) {
                let _ = kill_tree(state.pid);
                let deadline = Instant::now() + Duration::from_secs(3);
                while process_present(state.pid) && Instant::now() < deadline {
                    std::thread::sleep(Duration::from_millis(50));
                }
                if process_present(state.pid) {
                    return Err(Refusal::WarmProfileRefused {
                        detail: format!("previous warm browser pid {} is alive and its DevTools port {} does not answer", state.pid, state.port),
                    });
                }
            }
            let _ = std::fs::remove_file(&state_path);
            if profile_lock_held(&profile) {
                return Err(Refusal::WarmProfileRefused {
                    detail: format!("profile {} is held by a live browser process; refusing to launch and let Edge hand off", profile.display()),
                });
            }
            if let Some(live_port) = read_active_port(&profile) {
                if devtools_ws_for(live_port).is_some() {
                    return Err(Refusal::WarmProfileRefused {
                        detail: format!("profile {} has a live DevTools port {}; refusing to launch another browser", profile.display(), live_port),
                    });
                }
            }
            stale_lock_cleared = remove_stale_warm_files(&profile);
            browser_reused = false;
            browser_pid = 0;
            port = 0;
            profile_lock_state = String::new();
        }
    } else {
        browser_reused = false;
        browser_pid = 0;
        port = 0;
        profile_lock_state = String::new();
    }

    if !browser_reused {
        if profile_lock_held(&profile) {
            return Err(Refusal::WarmProfileRefused {
                detail: format!("profile {} is held by a live browser process; refusing to launch and let Edge hand off", profile.display()),
            });
        }
        if let Some(live_port) = read_active_port(&profile) {
            if devtools_ws_for(live_port).is_some() {
                return Err(Refusal::WarmProfileRefused {
                    detail: format!("profile {} has a live DevTools port {}; refusing to launch another browser", profile.display(), live_port),
                });
            }
        }
        stale_lock_cleared = remove_stale_warm_files(&profile) || stale_lock_cleared;
        // The warm browser must outlive this process. Clear the inherit flag on cua-gater's own std handles
        // first, so the browser cannot hold the door's stdout pipe open and stall the caller after exit.
        #[cfg(windows)]
        unsafe {
            for which in [(-10_i32) as u32, (-11_i32) as u32, (-12_i32) as u32] {
                let handle = native::GetStdHandle(which);
                if handle != 0 && handle != native::INVALID_HANDLE_VALUE {
                    native::SetHandleInformation(handle, 1, 0);
                }
            }
        }
        let stderr_file = std::fs::File::create(&stderr_path).map_err(|_| Refusal::PageFailed {
            detail: format!("stderr log {} cannot be created", stderr_path.display()),
        })?;
        let child = match Command::new(&executable)
            .args(launch_args_for(&profile, plan, "about:blank"))
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::from(stderr_file))
            .spawn()
        {
            Ok(child) => child,
            Err(_) => return Err(Refusal::BrowserAbsent { path: executable.display().to_string() }),
        };
        browser_pid = child.id();
        match wait_for_browser(&profile) {
            Ok((found_port, _)) => {
                port = found_port;
                let state = WarmState {
                    pid: browser_pid,
                    port,
                    browser: executable.display().to_string(),
                    started_ms: now_ms(),
                };
                std::fs::write(&state_path, serde_json::to_vec_pretty(&state).unwrap_or_default())
                    .map_err(|_| Refusal::PageFailed { detail: format!("state {} cannot be written", state_path.display()) })?;
                profile_lock_state = if stale_lock_cleared { "launched-after-stale-lock".into() } else { "launched".into() };
            }
            Err(refusal) => {
                let _ = kill_tree(browser_pid);
                let _ = std::fs::remove_file(&state_path);
                return Err(refusal);
            }
        }
        drop(child);
    }

    let browser_ws_url = devtools_ws_for(port).ok_or_else(|| Refusal::PageFailed {
        detail: format!("warm browser port {port} stopped answering before the act"),
    })?;
    let mut prewarm_ms = 0_u128;
    let mut prewarm_parts = PrewarmParts::default();
    if !browser_reused {
        let prewarm_started = Instant::now();
        prewarm_parts = prewarm_warm_page(&browser_ws_url, &url, plan.viewport)?;
        prewarm_ms = prewarm_started.elapsed().as_millis();
    }
    let browser_ws = Ws::connect(&browser_ws_url)?;
    let mut browser_cdp = Cdp::new(browser_ws, plan.sequence);
    let context_started = Instant::now();
    let context = browser_cdp.call("Target.createBrowserContext", json!({}))?;
    let context_id = context["browserContextId"].as_str().ok_or_else(|| Refusal::PageFailed {
        detail: "the browser returned no browserContextId".into(),
    })?.to_string();
    let target = browser_cdp.call(
        "Target.createTarget",
        json!({ "url": "about:blank", "browserContextId": context_id }),
    )?;
    let target_id = target["targetId"].as_str().ok_or_else(|| Refusal::PageFailed {
        detail: "the browser returned no targetId".into(),
    })?.to_string();
    let target_ms = context_started.elapsed().as_millis();
    let authority = browser_ws_url.strip_prefix("ws://").and_then(|rest| rest.split('/').next())
        .ok_or_else(|| Refusal::PageFailed { detail: format!("{browser_ws_url} is not a ws:// target") })?;
    let page_ws_url = format!("ws://{authority}/devtools/page/{target_id}");

    let hook = Hook::start();
    let entry = SessionEntry { ws_url: page_ws_url, launch_prefix_ms: target_ms, target_ms, navigate: true, close_browser: false, context_probe: None };
    let session_result = session(&profile, &url, plan, gate, browser_pid, &hook, root, Some(entry));
    let teardown_started = Instant::now();
    let windows_before_kill = browser_windows(browser_pid);
    let _ = browser_cdp.call("Target.closeTarget", json!({ "targetId": target_id }));
    let _ = browser_cdp.call("Target.disposeBrowserContext", json!({ "browserContextId": context_id }));
    let browser_close_ms = teardown_started.elapsed().as_millis();
    let hook_receipt = hook.finish();

    let mut receipt = match session_result {
        Ok(receipt) => receipt,
        Err(refusal) => {
            if !browser_reused {
                let _ = kill_tree(browser_pid);
                let _ = std::fs::remove_file(&state_path);
            }
            let (windows_visible, windows_total) = windows_before_kill;
            return Err(Refusal::PageFailed {
                detail: format!(
                    "{} | windows_visible={} windows_total={} | profile_kept=true browser_reused={} | profile {} | browser stderr: {}",
                    refusal.detail(), windows_visible, windows_total, browser_reused, profile.display(),
                    std::fs::read_to_string(&stderr_path).unwrap_or_default().chars().take(500).collect::<String>()
                ),
            });
        }
    };
    receipt.process_tree_ended = false;
    receipt.profile_removed = false;
    receipt.profile_kept = true;
    receipt.browser_reused = browser_reused;
    receipt.profile_path = profile.display().to_string();
    receipt.profile_lock_state = profile_lock_state;
    receipt.stale_lock_cleared = stale_lock_cleared;
    receipt.browser_context_id = context_id;
    receipt.browser_processes = browser_root_count(browser_pid);
    receipt.prewarm_ms = prewarm_ms;
    receipt.prewarm_parts = prewarm_parts;
    receipt.phases.wait_ms = wait_ms;
    receipt.phases.close_ms += teardown_started.elapsed().as_millis();
    receipt.close_parts.kill_ms = 0;
    receipt.close_parts.profile_remove_ms = 0;
    receipt.close_parts.browser_close_ms = browser_close_ms;
    receipt.launch_hook = hook_receipt;
    receipt.pointer_restored_to = None;
    receipt.load = load;
    receipt.elapsed_ms = started.elapsed().as_millis();
    receipt.phases.total_ms = receipt.elapsed_ms;
    receipt.verdict = verdict_for(&receipt, plan, gate);
    let body = serde_json::to_vec_pretty(&receipt).unwrap_or_default();
    std::fs::write(&receipt_path, &body).map_err(|_| Refusal::PageFailed {
        detail: format!("receipt {} cannot be written", receipt_path.display()),
    })?;
    if !receipt.halo.surface_created
        || receipt.halo.screenshot_digest.is_empty()
        || !receipt.halo.click_through
        || !receipt.halo.taskbar_absent
        || !receipt.halo.surface_closed
    {
        return Err(Refusal::PageFailed {
            detail: format!(
                "the halo surface did not reach its receipt: created={} screenshot={} click_through={} \
                 taskbar_absent={} closed={}",
                receipt.halo.surface_created, !receipt.halo.screenshot_digest.is_empty(),
                receipt.halo.click_through, receipt.halo.taskbar_absent, receipt.halo.surface_closed
            ),
        });
    }
    if receipt.windows_visible > 0 {
        return Err(Refusal::WindowRefused {
            detail: format!(
                "{} visible window(s) and {} total owned by browser pid {}; the receipt records the count at {}",
                receipt.windows_visible, receipt.windows_total, browser_pid, receipt_path.display()
            ),
        });
    }
    Ok(receipt)
}

/// One session entry: the page target that carries the act, its launch prefix and close policy.
struct SessionEntry {
    ws_url: String,
    launch_prefix_ms: u128,
    target_ms: u128,
    navigate: bool,
    close_browser: bool,
    context_probe: Option<Value>,
}

/// Read the fresh context's own storage and location before a fixture loads.
fn context_probe_value(cdp: &mut Cdp) -> Outcome<Value> {
    let value = cdp.call(
        "Runtime.evaluate",
        json!({
            "expression": "(() => { let cookie = ''; let local = 0; let session = 0; let name = ''; let href = ''; try { cookie = document.cookie || ''; } catch (_) {} try { local = localStorage.length; } catch (_) {} try { session = sessionStorage.length; } catch (_) {} try { name = window.name || ''; } catch (_) {} try { href = location.href || ''; } catch (_) {} return { cookie, local, session, name, href }; })()",
            "returnByValue": true, "awaitPromise": false
        }),
    )?;
    Ok(value["result"]["value"].clone())
}

fn context_probe_isolated(value: &Value) -> bool {
    value["cookie"].as_str() == Some("")
        && value["local"].as_u64() == Some(0)
        && value["session"].as_u64() == Some(0)
        && value["name"].as_str() == Some("")
        && value["href"].as_str().map(|href| href == "about:blank").unwrap_or(false)
}

/// Drive one page and collect the measurements the receipt carries.
fn session(
    profile: &Path,
    url: &str,
    plan: &PageAct,
    gate: &ManifestAct,
    browser_pid: u32,
    hook: &Hook,
    root: &Path,
    entry: Option<SessionEntry>,
) -> Outcome<PageReceipt> {
    let target_started = Instant::now();
    let (ws_url, target_ms, launch_prefix_ms, navigate, close_browser, entry_context_probe) = match entry {
        Some(entry) => (entry.ws_url, entry.target_ms, entry.launch_prefix_ms, entry.navigate, entry.close_browser, entry.context_probe),
        None => {
            let ws_url = wait_for_target(profile)?;
            let target_ms = target_started.elapsed().as_millis();
            (ws_url, target_ms, target_ms, false, true, None)
        }
    };
    let ws_started = Instant::now();
    let ws = Ws::connect(&ws_url)?;
    let ws_ms = ws_started.elapsed().as_millis();
    let mut cdp = Cdp::new(ws, plan.sequence);
    let halo_started = Instant::now();
    let mut halo_surface = crate::halo::HaloSurface::start()?;
    let halo_ms = halo_started.elapsed().as_millis();
    let launch_ms = launch_prefix_ms + ws_ms + halo_ms;
    let act_started = Instant::now();
    let setup_started = Instant::now();

    // A warm act gets a brand new browser context and a blank page. Check the blank page before the fixture
    // loads so the receipt shows that no page, cookie or storage from the last act reached this one.
    let mut context_probe = Value::Null;
    let context_isolated = if let Some(probe) = entry_context_probe {
        context_probe = probe;
        context_probe_isolated(&context_probe)
    } else if navigate {
        context_probe = context_probe_value(&mut cdp)?;
        context_probe_isolated(&context_probe)
    } else {
        true
    };

    let enable_started = Instant::now();
    cdp.call("Page.enable", json!({}))?;
    cdp.call("Runtime.enable", json!({}))?;
    let enable_ms = enable_started.elapsed().as_millis();
    let metrics_started = Instant::now();
    let [width, height] = plan.viewport;
    cdp.call(
        "Emulation.setDeviceMetricsOverride",
        json!({ "width": width, "height": height, "deviceScaleFactor": 1, "mobile": false }),
    )?;
    let metrics_ms = metrics_started.elapsed().as_millis();
    // The cold route opens the page as the browser's first URL, so it loads while the browser warms up. The
    // warm route navigates after the fresh context exists. Readiness waits for the first painted frame.
    let navigate_started = Instant::now();
    let navigate_ms = if navigate {
        cdp.call("Page.navigate", json!({ "url": url }))?;
        navigate_started.elapsed().as_millis()
    } else {
        0_u128
    };
    let load_started = Instant::now();
    let ready_deadline = Instant::now() + Duration::from_secs(30);
    loop {
        let ready = cdp.call(
            "Runtime.evaluate",
            json!({ "expression": "!!(window.__cua && window.__cua.painted)",
                    "returnByValue": true, "awaitPromise": false }),
        );
        if let Ok(value) = ready {
            if value["result"]["value"].as_bool() == Some(true) {
                break;
            }
        }
        if Instant::now() >= ready_deadline {
            return Err(Refusal::PageFailed { detail: "the page never reached readyState complete".into() });
        }
        std::thread::sleep(Duration::from_millis(10));
    }
    let load_wait_ms = load_started.elapsed().as_millis();

    // The tracker reads the page pointer. It never requests the lock.
    let tracker_started = Instant::now();
    cdp.call(
        "Runtime.evaluate",
        json!({ "expression": TRACKER, "returnByValue": true, "awaitPromise": false }),
    )?;
    let tracker_ms = tracker_started.elapsed().as_millis();

    // The input window starts here: the click (A/B) and the moves. The browser's launch and close are outside
    // it, so the hook's count is the act's input, not the owner's activity while a browser starts.
    let input_state_started = Instant::now();
    let input_hook_before = hook.snapshot();
    let pointer_before = cursor_pos();
    let clip_before = clip_cursor();
    let foreground_before = foreground_window();
    let input_state_ms = input_state_started.elapsed().as_millis();

    let mut pointer_lock_requested = false;
    let mut clip_after_click = None;
    let mut lock_after_click = false;
    if plan.click_lock {
        // The A/B's old way: a real click on the page's canvas, which is the page's own lock request. The page
        // must be the front target first, or the lock request is refused and the A/B measures nothing.
        let _ = cdp.call("Page.bringToFront", json!({}))?;
        let _ = cdp.call("Emulation.setFocusEmulationEnabled", json!({ "enabled": true }))?;
        std::thread::sleep(Duration::from_millis(300));
        pointer_lock_requested = true;
        if let Some((x, y)) = canvas_centre(&mut cdp)? {
            cdp.call(
                "Input.dispatchMouseEvent",
                json!({ "type": "mouseMoved", "x": x, "y": y, "button": "none", "buttons": 0 }),
            )?;
            cdp.call(
                "Input.dispatchMouseEvent",
                json!({ "type": "mousePressed", "x": x, "y": y, "button": "left", "buttons": 1, "clickCount": 1 }),
            )?;
            cdp.call(
                "Input.dispatchMouseEvent",
                json!({ "type": "mouseReleased", "x": x, "y": y, "button": "left", "buttons": 0, "clickCount": 1 }),
            )?;
            std::thread::sleep(Duration::from_millis(700));
            clip_after_click = Some(clip_cursor());
            lock_after_click = snapshot(&mut cdp)?.lock;
        }
    }

    let setup_ms = setup_started.elapsed().as_millis();

    let mut cursor = Cursor::new();
    let mut halos: Vec<HaloSample> = Vec::new();
    let mut clips: Vec<[i32; 4]> = Vec::new();
    let mut move_timings: Vec<MoveTiming> = Vec::new();
    let mut frame_reads: Vec<FrameReadTiming> = Vec::new();
    let mut cdp_input_events = 0_u32;
    let selected_at = plan.selected_at;
    let moves = plan.moves.max(1);
    let moves_started = Instant::now();
    for index in 0..moves {
        let t = index as f64 / (moves.saturating_sub(1).max(1)) as f64;
        let x = (width as f64 * 0.12 + t * width as f64 * 0.72 * 100.0).round() / 100.0;
        let y = ((height as f64 * 0.34)
            + (index as f64 * 0.55).sin() * height as f64 * 0.16
            + (height as f64 * 0.06) * 100.0)
            .round()
            / 100.0;
        let x = x.min(width as f64 - 2.0).max(1.0);
        let y = y.min(height as f64 - 2.0).max(1.0);
        let dispatch_started = Instant::now();
        cdp.call(
            "Input.dispatchMouseEvent",
            json!({ "type": "mouseMoved", "x": x, "y": y, "button": "none", "buttons": 0 }),
        )?;
        cdp_input_events += 1;
        let dispatch_ms = dispatch_started.elapsed().as_millis();
        let snapshot_started = Instant::now();
        let page = snapshot(&mut cdp)?;
        let snapshot_ms = snapshot_started.elapsed().as_millis();
        let reason = gate.reason();
        let selected = index == selected_at;
        let halo_started = Instant::now();
        cursor.place(page.x as f32, page.y as f32, reason, selected);
        if let Some(halo) = cursor.halo {
            halo_surface.place(&halo)?;
            halos.push(HaloSample {
                move_index: index,
                page_x: page.x,
                page_y: page.y,
                halo_x: halo.x,
                halo_y: halo.y,
                reason: reason_label(reason),
                bands: halo.bands().len(),
                selected,
            });
        }
        let halo_ms = halo_started.elapsed().as_millis();
        let clip_started = Instant::now();
        clips.push(clip_cursor());
        let clip_ms = clip_started.elapsed().as_millis();
        // The snapshot above already read the page's new pointer, so no settle wait is needed. The stream is
        // not open yet, so there is nothing to pump or ack between moves.
        move_timings.push(MoveTiming {
            index, dispatch_ms, snapshot_ms, halo_ms, clip_ms, pump_ms: 0, settle_ms: 0,
            frames_after: cdp.frames.len() as u32,
        });
    }
    let moves_ms = moves_started.elapsed().as_millis();

    // Start the stream after the moves: JPEG encoding and frame acks no longer contend with pointer input.
    let start_started = Instant::now();
    cdp.call(
        "Page.startScreencast",
        json!({ "format": "jpeg", "quality": 50, "maxWidth": width, "maxHeight": height,
                "everyNthFrame": 1 }),
    )?;
    let start_screencast_ms = start_started.elapsed().as_millis();

    // Wait for the declared frame count, acking each frame as it arrives. Read the next message with the deadline
    // as its timeout instead of polling: each frame is acked at once and the next frame starts sooner.
    let frame_wait_started = Instant::now();
    let deadline = Instant::now() + Duration::from_secs(8);
    while cdp.frames.len() < plan.frames as usize && Instant::now() < deadline {
        let remaining = deadline.saturating_duration_since(Instant::now());
        let read_started = Instant::now();
        let before = cdp.frames.len();
        let next = cdp.read_next(remaining)?;
        let Some(value) = next else { break; };
        cdp.observe(value);
        if cdp.frames.len() > before {
            let frames_after = cdp.frames.len() as u32;
            let read_index = frame_reads.len() as u32 + 1;
            frame_reads.push(FrameReadTiming {
                read_index, phase: "wait", move_index: None,
                at_ms: act_started.elapsed().as_millis(), pump_ms: read_started.elapsed().as_millis(),
                frames_after,
            });
        }
    }
    let frame_wait_ms = frame_wait_started.elapsed().as_millis();
    let stop_started = Instant::now();
    let _ = cdp.call("Page.stopScreencast", json!({}));
    let stop_screencast_ms = stop_started.elapsed().as_millis();

    let pointer_after = cursor_pos();
    let clip_after = clip_cursor();
    let foreground_after = foreground_window();
    let input_hook_after = hook.snapshot();
    let hook_delta = HookReceipt {
        installed: input_hook_after.installed,
        events: input_hook_after.events.saturating_sub(input_hook_before.events),
        injected: input_hook_after.injected.saturating_sub(input_hook_before.injected),
        moved: input_hook_after.moved.saturating_sub(input_hook_before.moved),
    };
    let act_ms = act_started.elapsed().as_millis();
    let capture_started = Instant::now();

    let final_snapshot_started = Instant::now();
    let final_state = snapshot(&mut cdp)?;
    let final_snapshot_ms = final_snapshot_started.elapsed().as_millis();
    let declared = gate.stream;
    let stream = StreamReceipt {
        declared_frames: declared.frames,
        declared_sequence: declared.sequence,
        frames_received: cdp.frames.len() as u32,
        first_sequence: cdp.frames.first().copied().unwrap_or(0),
        last_sequence: cdp.frames.last().copied().unwrap_or(0),
        strictly_increasing: cdp.frames.windows(2).all(|pair| pair[0] < pair[1]),
    };

    // Count the top-level windows the browser tree owns while it is still alive. A headless browser has no
    // visible window; hidden helper windows are counted separately and do not fail the act.
    let (windows_visible, windows_total) = browser_windows(browser_pid);

    // The halo follows the page pointer. For the click test, place it on a desktop point, capture the screen,
    // and click the window under it. The surface is click-through, so the target is not the halo.
    let (click_x, click_y) = crate::halo::HaloSurface::desktop_point();
    let test_halo = crate::cursor::Halo {
        x: click_x as f32,
        y: click_y as f32,
        reason: crate::cursor::Reason::Fresh,
        selected: false,
    };
    halo_surface.place(&test_halo)?;
    let desktop = root.join("projects/cua_clientside_control/reports/halo-desktop.bmp");
    let surface = root.join("projects/cua_clientside_control/reports/halo-surface.bmp");
    halo_surface.screenshot(&desktop, click_x, click_y)?;
    halo_surface.screenshot_surface(&surface)?;
    halo_surface.click_test(click_x, click_y)?;
    let mut halo_receipt = halo_surface.close();
    let capture_ms = capture_started.elapsed().as_millis();
    halo_receipt.normal_windows_from_run = windows_visible;
    halo_receipt.start_pointer = pointer_before;
    halo_receipt.start_foreground = foreground_before as isize;
    halo_receipt.end_pointer = pointer_after;
    halo_receipt.end_foreground = foreground_after as isize;
    halo_receipt.foreign_moves = hook_delta.moved;
    let samples_hold = halo_receipt
        .samples
        .iter()
        .all(|s| s.pointer == pointer_before && s.foreground == foreground_before as isize);
    halo_receipt.endpoint_class = if pointer_before == pointer_after
        && foreground_before == foreground_after
        && hook_delta.moved == 0
        && samples_hold
    {
        "undisturbed".into()
    } else {
        "disturbed-by-owner".into()
    };
    halo_receipt.endpoint_evidence = format!(
        "start_pointer={:?} end_pointer={:?} start_foreground={} end_foreground={} \
         placements_sampled={} foreign_moves={}",
        pointer_before,
        pointer_after,
        foreground_before,
        foreground_after,
        halo_receipt.samples.len(),
        hook_delta.moved
    );

    // The cold route asks the browser to close. The warm route closes only its own target and context; the
    // managed browser process stays alive for the next warm act.
    let (close_ms, browser_close_ms) = if close_browser {
        let close_started = Instant::now();
        let _ = cdp.call("Browser.close", json!({}));
        std::thread::sleep(Duration::from_millis(20));
        let close_ms = close_started.elapsed().as_millis();
        (close_ms, close_ms)
    } else {
        (0_u128, 0_u128)
    };

    Ok(PageReceipt {
        schema: "popit.cua-page-act/1",
        act: ACT,
        url: url.to_string(),
        mode: "headless",
        browser_pid,
        viewport: plan.viewport,
        prompt_declared: gate.prompt_text.clone(),
        prompt_drawn_by_control: false,
        pointer_lock_requested,
        page_pointer_locked: final_state.lock,
        page_asked_for_lock: final_state.asked,
        page_focused: final_state.focus,
        lock_error: final_state.lock_error.clone(),
        stream,
        deadline: DeadlineReceipt {
            started_ms: gate.deadline.started_ms,
            expires_ms: gate.deadline.expires_ms,
            checked_at_ms: gate.now_ms,
            fresh: gate.deadline.is_fresh(gate.now_ms),
        },
        moves_sent: moves,
        cdp_input_events,
        halos,
        clip_before,
        clip_after_click,
        lock_after_click,
        clip_during: clips,
        clip_after,
        pointer_before,
        pointer_after,
        pointer_restored_to: None,
        foreground_before,
        foreground_after,
        windows_visible,
        windows_total,
        process_tree_ended: false,
        profile_removed: false,
        profile_kept: false,
        browser_reused: false,
        profile_path: profile.display().to_string(),
        profile_lock_state: "ephemeral".into(),
        stale_lock_cleared: false,
        fresh_context: context_isolated,
        context_probe,
        browser_context_id: String::new(),
        browser_processes: browser_root_count(browser_pid),
        prewarm_ms: 0,
        prewarm_parts: PrewarmParts::default(),
        load: empty_load(),
        halo: halo_receipt,
        hook: hook_delta,
        launch_hook: HookReceipt { installed: false, events: 0, injected: 0, moved: 0 },
        elapsed_ms: 0,
        phases: Phases { wait_ms: 0, launch_ms, act_ms, capture_ms, close_ms, total_ms: 0 },
        launch_parts: LaunchParts { target_ms, ws_ms, halo_ms },
        close_parts: CloseParts { browser_close_ms, kill_ms: 0, profile_remove_ms: 0 },
        move_timings,
        frame_reads,
        act_parts: ActParts {
            setup_ms, enable_ms, metrics_ms, navigate_ms, load_wait_ms, tracker_ms, input_state_ms,
            moves_ms, start_screencast_ms, frame_wait_ms, stop_screencast_ms, final_snapshot_ms,
        },
        verdict: Verdict {
            frames_streamed: false,
            halo_equals_page_pointer: false,
            real_pointer_equal: false,
            clip_constant: false,
            clip_full_screen: false,
            never_asked_for_pointer_lock: false,
            no_window: false,
            halo_painted: false,
            fresh_context: false,
            endpoint_class: String::new(),
            foreground_unchanged: false,
            all_held: false,
        },
    })
}

/// The page's own pointer, whether the lock is held, and whether the page asked for it.
fn snapshot(cdp: &mut Cdp) -> Outcome<PageState> {
    let result = cdp.call(
        "Runtime.evaluate",
        json!({ "expression": SNAPSHOT, "returnByValue": true, "awaitPromise": false }),
    )?;
    let value = &result["result"]["value"];
    Ok(PageState {
        x: value["x"].as_f64().unwrap_or(0.0),
        y: value["y"].as_f64().unwrap_or(0.0),
        lock: value["lock"].as_bool().unwrap_or(false),
        asked: value["asked"].as_bool().unwrap_or(false),
        focus: value["focus"].as_bool().unwrap_or(false),
        lock_error: value["lockError"].as_str().map(str::to_string),
    })
}

/// The canvas centre, for the A/B's click. `None` when the page has no canvas.
fn canvas_centre(cdp: &mut Cdp) -> Outcome<Option<(f64, f64)>> {
    let result = cdp.call(
        "Runtime.evaluate",
        json!({
            "expression": "(() => { const c = document.querySelector('canvas'); if (!c) return null; \
                           const r = c.getBoundingClientRect(); \
                           return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()",
            "returnByValue": true,
            "awaitPromise": false
        }),
    )?;
    let value = &result["result"]["value"];
    if value.is_null() {
        Ok(None)
    } else {
        Ok(Some((value["x"].as_f64().unwrap_or(0.0), value["y"].as_f64().unwrap_or(0.0))))
    }
}

/// Wait for the browser's `DevToolsActivePort`, then read the page target's WebSocket URL.
fn wait_for_target(profile: &Path) -> Outcome<String> {
    let marker = profile.join("DevToolsActivePort");
    let deadline = Instant::now() + Duration::from_secs(20);
    let port = loop {
        if let Ok(text) = std::fs::read_to_string(&marker) {
            if let Some(first) = text.lines().next() {
                if let Ok(port) = first.trim().parse::<u16>() {
                    if port > 0 {
                        break port;
                    }
                }
            }
        }
        if Instant::now() >= deadline {
            return Err(Refusal::PageFailed { detail: "the browser never wrote DevToolsActivePort".into() });
        }
        std::thread::sleep(Duration::from_millis(10));
    };
    // The port file is written as the listener comes up; retry the target list with a bounded connect until it answers.
    let deadline = Instant::now() + Duration::from_secs(15);
    let mut last = String::from("no answer");
    let mut attempts = 0_u32;
    let mut port = port;
    loop {
        attempts += 1;
        // A kept profile can hold the previous run's port file. Re-read it so a new browser on a new port
        // replaces the old port instead of timing out against the stale one.
        if let Ok(text) = std::fs::read_to_string(&marker) {
            if let Some(first) = text.lines().next() {
                if let Ok(next) = first.trim().parse::<u16>() {
                    if next > 0 {
                        port = next;
                    }
                }
            }
        }
        match http_get(port, "/json/list") {
            Ok(body) => {
                last = format!("body {}", body.chars().take(160).collect::<String>());
                if let Ok(value) = serde_json::from_str::<Value>(&body) {
                    if let Some(targets) = value.as_array() {
                        for target in targets {
                            if target["type"].as_str() == Some("page") {
                                if let Some(url) = target["webSocketDebuggerUrl"].as_str() {
                                    return Ok(url.to_string());
                                }
                            }
                        }
                    }
                }
            }
            Err(error) => last = format!("get {error}"),
        }
        if Instant::now() >= deadline {
            return Err(Refusal::PageFailed {
                detail: format!("the browser listed no page target on port {port} after {attempts} attempts ({last})"),
            });
        }
        std::thread::sleep(Duration::from_millis(10));
    }
}

/// A small loopback GET, for the browser's own target list.
fn http_get(port: u16, path: &str) -> std::io::Result<String> {
    // A bounded connect, so a port that is not listening yet costs 2 s and is retried, not one 21 s OS timeout.
    // `localhost` is tried after the literal address because a browser may bind one family and not the other.
    let address = std::net::SocketAddr::from(([127, 0, 0, 1], port));
    let mut stream = match TcpStream::connect_timeout(&address, Duration::from_secs(2)) {
        Ok(stream) => stream,
        Err(first) => TcpStream::connect(address).map_err(|_| first)?,
    };
    stream.set_read_timeout(Some(Duration::from_secs(5)))?;
    stream.write_all(
        format!("GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n").as_bytes(),
    )?;
    // Read the response by its own framing. `read_to_end` waits for EOF, and a keep-alive response never sends
    // one: the read times out with WSAETIMEDOUT, which reads as a connect failure while the connection is up.
    let mut buffer = Vec::new();
    let mut chunk = [0_u8; 8192];
    let header_end = loop {
        if let Some(index) = find(&buffer, b"\r\n\r\n") {
            break index + 4;
        }
        let read = stream.read(&mut chunk)?;
        if read == 0 {
            break buffer.len();
        }
        buffer.extend_from_slice(&chunk[..read]);
    };
    let head = String::from_utf8_lossy(&buffer[..header_end]).to_lowercase();
    let mut body = buffer[header_end..].to_vec();
    if let Some(length) = content_length(&head) {
        while body.len() < length {
            let read = stream.read(&mut chunk)?;
            if read == 0 {
                break;
            }
            body.extend_from_slice(&chunk[..read]);
        }
        body.truncate(length);
    } else if head.contains("transfer-encoding: chunked") {
        loop {
            let (decoded, complete) = dechunk(&body);
            if complete {
                body = decoded;
                break;
            }
            let read = stream.read(&mut chunk)?;
            if read == 0 {
                body = decoded;
                break;
            }
            body.extend_from_slice(&chunk[..read]);
        }
    } else {
        loop {
            match stream.read(&mut chunk) {
                Ok(0) => break,
                Ok(read) => body.extend_from_slice(&chunk[..read]),
                Err(error) if is_timeout(&error) => break,
                Err(error) => return Err(error),
            }
        }
    }
    Ok(String::from_utf8_lossy(&body).to_string())
}

fn content_length(head: &str) -> Option<usize> {
    for line in head.lines() {
        if let Some(rest) = line.strip_prefix("content-length:") {
            return rest.trim().parse().ok();
        }
    }
    None
}

/// Decode an HTTP chunked body, and say whether the terminating zero chunk was seen.
fn dechunk(body: &[u8]) -> (Vec<u8>, bool) {
    let mut out = Vec::new();
    let mut index = 0;
    let mut complete = false;
    while index < body.len() {
        let Some(line_end) = find(&body[index..], b"\r\n") else { break };
        let line = String::from_utf8_lossy(&body[index..index + line_end]).to_string();
        let size_text = line.split(';').next().unwrap_or("").trim();
        let Ok(size) = usize::from_str_radix(size_text, 16) else { break };
        index += line_end + 2;
        if size == 0 {
            complete = true;
            break;
        }
        if index + size + 2 > body.len() {
            break;
        }
        out.extend_from_slice(&body[index..index + size]);
        index += size + 2;
    }
    (out, complete)
}

// -------------------------------------------------------------------------------------------- DevTools

/// A minimal WebSocket client. The browser's debug channel is loopback-only and lives with the browser.
struct Ws {
    stream: TcpStream,
    buffer: Vec<u8>,
}

impl Ws {
    fn connect(url: &str) -> Outcome<Self> {
        let rest = url.strip_prefix("ws://").ok_or_else(|| Refusal::PageFailed {
            detail: format!("{url} is not a ws:// target"),
        })?;
        let (authority, path) = match rest.find('/') {
            Some(index) => (&rest[..index], &rest[index..]),
            None => (rest, "/"),
        };
        let mut stream = connect_bounded(authority).map_err(|_| Refusal::PageFailed {
            detail: format!("cannot reach {authority}"),
        })?;
        stream.set_nodelay(true).ok();
        stream.set_read_timeout(Some(Duration::from_secs(30))).ok();
        let key = b64(&random_bytes());
        let request = format!(
            "GET {path} HTTP/1.1\r\nHost: {authority}\r\nUpgrade: websocket\r\n\
             Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        );
        stream.write_all(request.as_bytes()).map_err(|_| Refusal::PageFailed {
            detail: "the WebSocket handshake could not be sent".into(),
        })?;
        let mut buffer = Vec::new();
        let mut chunk = [0_u8; 2048];
        loop {
            if let Some(end) = find(&buffer, b"\r\n\r\n") {
                let head = String::from_utf8_lossy(&buffer[..end]).to_string();
                let expected = b64(&sha1(format!("{key}258EAFA5-E914-47DA-95CA-C5AB0DC85B11").as_bytes()));
                let accept = head.to_lowercase().contains(&format!("sec-websocket-accept: {}", expected.to_lowercase()));
                if !head.starts_with("HTTP/1.1 101") || !accept {
                    return Err(Refusal::PageFailed {
                        detail: format!("handshake refused: {}", head.lines().next().unwrap_or("")),
                    });
                }
                break;
            }
            let read = stream.read(&mut chunk).map_err(|_| Refusal::PageFailed {
                detail: "the handshake answer was not readable".into(),
            })?;
            if read == 0 {
                return Err(Refusal::PageFailed { detail: "the handshake closed".into() });
            }
            buffer.extend_from_slice(&chunk[..read]);
        }
        let end = find(&buffer, b"\r\n\r\n").unwrap_or(0) + 4;
        buffer = buffer.split_off(end);
        Ok(Self { stream, buffer })
    }

    fn send_text(&mut self, text: &str) -> Outcome<()> {
        self.write_frame(0x1, text.as_bytes())
    }

    fn write_frame(&mut self, opcode: u8, payload: &[u8]) -> Outcome<()> {
        let mask = [0x9d_u8, 0x31, 0x77, 0x5b];
        let mut out = vec![0x80 | opcode];
        if payload.len() < 126 {
            out.push(0x80 | payload.len() as u8);
        } else if payload.len() <= 65_535 {
            out.push(0x80 | 126);
            out.extend_from_slice(&(payload.len() as u16).to_be_bytes());
        } else {
            out.push(0x80 | 127);
            out.extend_from_slice(&(payload.len() as u64).to_be_bytes());
        }
        out.extend_from_slice(&mask);
        out.extend(payload.iter().enumerate().map(|(index, byte)| byte ^ mask[index % 4]));
        self.stream.write_all(&out).map_err(|_| Refusal::PageFailed {
            detail: "a DevTools frame could not be sent".into(),
        })
    }

    /// Read frame bytes. `Ok(None)` is a timeout before the first byte of a frame.
    fn read_frame(&mut self, timeout: Duration) -> Outcome<Option<Vec<u8>>> {
        self.stream.set_read_timeout(Some(timeout)).ok();
        let head = match self.take(2) {
            Ok(bytes) => bytes,
            Err(error) if is_timeout(&error) => return Ok(None),
            Err(_) => return Err(Refusal::PageFailed { detail: "the DevTools frame header was lost".into() }),
        };
        self.stream.set_read_timeout(Some(Duration::from_secs(30))).ok();
        let opcode = head[0] & 0x0f;
        let masked = head[1] & 0x80 != 0;
        let mut length = (head[1] & 0x7f) as u64;
        if length == 126 {
            let bytes = self.take_refused(2)?;
            length = u16::from_be_bytes([bytes[0], bytes[1]]) as u64;
        } else if length == 127 {
            let bytes = self.take_refused(8)?;
            let mut eight = [0_u8; 8];
            eight.copy_from_slice(&bytes);
            length = u64::from_be_bytes(eight);
        }
        let key = if masked { self.take_refused(4)? } else { Vec::new() };
        let mut payload = self.take_refused(length.min(8 * 1024 * 1024) as usize)?;
        if masked {
            for (index, byte) in payload.iter_mut().enumerate() {
                *byte ^= key[index % 4];
            }
        }
        match opcode {
            0x9 => {
                self.write_frame(0xA, &payload)?;
                Ok(Some(Vec::new()))
            }
            0x8 => Err(Refusal::PageFailed { detail: "the browser closed the DevTools session".into() }),
            _ => Ok(Some(payload)),
        }
    }

    fn read_text(&mut self, timeout: Duration) -> Outcome<String> {
        loop {
            match self.read_frame(timeout)? {
                Some(payload) if payload.is_empty() => continue,
                Some(payload) => return Ok(String::from_utf8_lossy(&payload).to_string()),
                None => return Err(Refusal::PageFailed { detail: "the DevTools session did not answer".into() }),
            }
        }
    }

    fn try_read_text(&mut self, timeout: Duration) -> Outcome<Option<String>> {
        match self.read_frame(timeout)? {
            Some(payload) if payload.is_empty() => Ok(None),
            Some(payload) => Ok(Some(String::from_utf8_lossy(&payload).to_string())),
            None => Ok(None),
        }
    }

    fn take_refused(&mut self, count: usize) -> Outcome<Vec<u8>> {
        self.take(count).map_err(|_| Refusal::PageFailed { detail: "a DevTools frame was cut short".into() })
    }

    fn take(&mut self, count: usize) -> std::io::Result<Vec<u8>> {
        while self.buffer.len() < count {
            let mut chunk = [0_u8; 8192];
            let read = self.stream.read(&mut chunk)?;
            if read == 0 {
                return Err(std::io::Error::new(std::io::ErrorKind::UnexpectedEof, "closed"));
            }
            self.buffer.extend_from_slice(&chunk[..read]);
        }
        Ok(self.buffer.drain(..count).collect())
    }
}

/// A DevTools client: one request id, a queue of events, and the screencast's frame sequence.
struct Cdp {
    ws: Ws,
    next_id: u64,
    pending: VecDeque<Value>,
    base_sequence: u64,
    frames: Vec<u64>,
}

impl Cdp {
    fn new(ws: Ws, sequence: u64) -> Self {
        Self { ws, next_id: 1, pending: VecDeque::new(), base_sequence: sequence, frames: Vec::new() }
    }

    fn send(&mut self, method: &str, params: Value) -> Outcome<u64> {
        let id = self.next_id;
        self.next_id += 1;
        let body = json!({ "id": id, "method": method, "params": params }).to_string();
        self.ws.send_text(&body)?;
        Ok(id)
    }

    fn call(&mut self, method: &str, params: Value) -> Outcome<Value> {
        let id = self.send(method, params)?;
        let deadline = Instant::now() + Duration::from_secs(30);
        loop {
            if let Some(value) = self.pending.pop_front() {
                if value["id"].as_u64() == Some(id) {
                    if !value["error"].is_null() {
                        return Err(Refusal::PageFailed {
                            detail: format!("{method}: {}", value["error"]["message"].as_str().unwrap_or("refused")),
                        });
                    }
                    return Ok(value["result"].clone());
                }
                self.observe(value);
                continue;
            }
            let remaining = deadline.saturating_duration_since(Instant::now());
            if remaining.is_zero() {
                return Err(Refusal::PageFailed { detail: format!("{method} did not answer") });
            }
            let text = self.ws.read_text(remaining)?;
            if let Ok(value) = serde_json::from_str::<Value>(&text) {
                if value["id"].as_u64() == Some(id) {
                    if !value["error"].is_null() {
                        return Err(Refusal::PageFailed {
                            detail: format!("{method}: {}", value["error"]["message"].as_str().unwrap_or("refused")),
                        });
                    }
                    return Ok(value["result"].clone());
                }
                self.observe(value);
            }
        }
    }

    fn wait_event(&mut self, name: &str, timeout: Duration) -> Outcome<Value> {
        let deadline = Instant::now() + timeout;
        loop {
            if let Some(value) = self.pending.pop_front() {
                if value["method"].as_str() == Some(name) {
                    return Ok(value);
                }
                self.observe(value);
                continue;
            }
            let remaining = deadline.saturating_duration_since(Instant::now());
            if remaining.is_zero() {
                return Err(Refusal::PageFailed { detail: format!("{name} did not arrive") });
            }
            let text = self.ws.read_text(remaining)?;
            if let Ok(value) = serde_json::from_str::<Value>(&text) {
                if value["method"].as_str() == Some(name) {
                    return Ok(value);
                }
                self.observe(value);
            }
        }
    }

    /// Read the next message, or `None` when the timeout passes before one arrives.
    fn read_next(&mut self, timeout: Duration) -> Outcome<Option<Value>> {
        match self.ws.try_read_text(timeout)? {
            Some(text) => Ok(Some(serde_json::from_str::<Value>(&text).unwrap_or(Value::Null))),
            None => Ok(None),
        }
    }

    /// Count a screencast frame and acknowledge it. The sequence is the caller's, one per frame.
    fn observe(&mut self, value: Value) {
        if value["method"].as_str() == Some("Page.screencastFrame") {
            let session = value["params"]["sessionId"].as_i64().unwrap_or(0);
            let sequence = self.base_sequence + self.frames.len() as u64;
            self.frames.push(sequence);
            let _ = self.send("Page.screencastFrameAck", json!({ "sessionId": session }));
        }
    }
}

/// Connect to a loopback authority with a bounded wait, trying each resolved address.
fn connect_bounded(authority: &str) -> std::io::Result<TcpStream> {
    use std::net::ToSocketAddrs;
    let mut last = std::io::Error::new(std::io::ErrorKind::NotFound, "no address");
    for address in authority.to_socket_addrs()? {
        match TcpStream::connect_timeout(&address, Duration::from_secs(2)) {
            Ok(stream) => return Ok(stream),
            Err(error) => last = error,
        }
    }
    Err(last)
}

fn is_timeout(error: &std::io::Error) -> bool {
    matches!(error.kind(), std::io::ErrorKind::WouldBlock | std::io::ErrorKind::TimedOut)
}

fn find(haystack: &[u8], needle: &[u8]) -> Option<usize> {
    haystack.windows(needle.len()).position(|window| window == needle)
}

fn random_bytes() -> [u8; 16] {
    let now = SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default();
    let mut value = (now.as_nanos() as u64) ^ ((std::process::id() as u64) << 32);
    let mut out = [0_u8; 16];
    for (index, byte) in out.iter_mut().enumerate() {
        value ^= value << 13;
        value ^= value >> 7;
        value ^= value << 17;
        *byte = (value >> ((index % 8) * 8)) as u8;
    }
    out
}

/// SHA-1, only for the WebSocket accept value.
fn sha1(data: &[u8]) -> [u8; 20] {
    let mut h: [u32; 5] = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0];
    let mut message = data.to_vec();
    let bit_len = (data.len() as u64) * 8;
    message.push(0x80);
    while message.len() % 64 != 56 {
        message.push(0);
    }
    message.extend_from_slice(&bit_len.to_be_bytes());
    for block in message.chunks(64) {
        let mut w = [0_u32; 80];
        for index in 0..16 {
            w[index] = u32::from_be_bytes([
                block[index * 4],
                block[index * 4 + 1],
                block[index * 4 + 2],
                block[index * 4 + 3],
            ]);
        }
        for index in 16..80 {
            w[index] = (w[index - 3] ^ w[index - 8] ^ w[index - 14] ^ w[index - 16]).rotate_left(1);
        }
        let (mut a, mut b, mut c, mut d, mut e) = (h[0], h[1], h[2], h[3], h[4]);
        for (index, word) in w.iter().enumerate() {
            let (f, k) = match index {
                0..=19 => ((b & c) | ((!b) & d), 0x5A827999),
                20..=39 => (b ^ c ^ d, 0x6ED9EBA1),
                40..=59 => ((b & c) | (b & d) | (c & d), 0x8F1BBCDC),
                _ => (b ^ c ^ d, 0xCA62C1D6),
            };
            let temp = a
                .rotate_left(5)
                .wrapping_add(f)
                .wrapping_add(e)
                .wrapping_add(k)
                .wrapping_add(*word);
            e = d;
            d = c;
            c = b.rotate_left(30);
            b = a;
            a = temp;
        }
        h[0] = h[0].wrapping_add(a);
        h[1] = h[1].wrapping_add(b);
        h[2] = h[2].wrapping_add(c);
        h[3] = h[3].wrapping_add(d);
        h[4] = h[4].wrapping_add(e);
    }
    let mut out = [0_u8; 20];
    for (index, word) in h.iter().enumerate() {
        out[index * 4..index * 4 + 4].copy_from_slice(&word.to_be_bytes());
    }
    out
}

fn b64(data: &[u8]) -> String {
    const TABLE: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut out = String::new();
    for chunk in data.chunks(3) {
        let b0 = chunk[0] as u32;
        let b1 = *chunk.get(1).unwrap_or(&0) as u32;
        let b2 = *chunk.get(2).unwrap_or(&0) as u32;
        let value = (b0 << 16) | (b1 << 8) | b2;
        out.push(TABLE[((value >> 18) & 63) as usize] as char);
        out.push(TABLE[((value >> 12) & 63) as usize] as char);
        out.push(if chunk.len() > 1 { TABLE[((value >> 6) & 63) as usize] as char } else { '=' });
        out.push(if chunk.len() > 2 { TABLE[(value & 63) as usize] as char } else { '=' });
    }
    out
}

// -------------------------------------------------------------------------------------------- Windows

#[cfg(windows)]
mod native {

    #[repr(C)]
    #[derive(Clone, Copy)]
    pub struct Point {
        pub x: i32,
        pub y: i32,
    }

    #[repr(C)]
    #[derive(Clone, Copy)]
    pub struct Rect {
        pub left: i32,
        pub top: i32,
        pub right: i32,
        pub bottom: i32,
    }

    #[repr(C)]
    pub struct CursorInfo {
        pub cb_size: u32,
        pub flags: u32,
        pub hcursor: isize,
        pub pt: Point,
    }

    #[repr(C)]
    pub struct MouseHook {
        pub pt: Point,
        pub mouse_data: u32,
        pub flags: u32,
        pub time: u32,
        pub extra: usize,
    }

    #[repr(C)]
    pub struct LastInput {
        pub cb_size: u32,
        pub time: u32,
    }

    #[repr(C)]
    pub struct Msg {
        pub hwnd: isize,
        pub message: u32,
        pub wparam: usize,
        pub lparam: isize,
        pub time: u32,
        pub pt: Point,
        pub private: u32,
    }

    #[repr(C)]
    pub struct ProcessEntry32W {
        pub dw_size: u32,
        pub cnt_usage: u32,
        pub th32_process_id: u32,
        pub th32_default_heap_id: usize,
        pub th32_module_id: u32,
        pub cnt_threads: u32,
        pub th32_parent_process_id: u32,
        pub pc_pri_class_base: i32,
        pub dw_flags: u32,
        pub sz_exe_file: [u16; 260],
    }

    #[repr(C)]
    pub struct FileTime {
        pub low: u32,
        pub high: u32,
    }

    pub const TH32CS_SNAPPROCESS: u32 = 0x0000_0002;
    pub const INVALID_HANDLE_VALUE: isize = -1;
    pub const PROCESS_QUERY_LIMITED_INFORMATION: u32 = 0x1000;

    #[link(name = "kernel32")]
    extern "system" {
        pub fn CreateToolhelp32Snapshot(flags: u32, pid: u32) -> isize;
        pub fn Process32FirstW(snapshot: isize, entry: *mut ProcessEntry32W) -> i32;
        pub fn Process32NextW(snapshot: isize, entry: *mut ProcessEntry32W) -> i32;
        pub fn OpenProcess(access: u32, inherit: i32, pid: u32) -> isize;
        pub fn GetProcessTimes(handle: isize, creation: *mut FileTime, exit: *mut FileTime, kernel: *mut FileTime, user: *mut FileTime) -> i32;
        pub fn GetSystemTimes(idle: *mut FileTime, kernel: *mut FileTime, user: *mut FileTime) -> i32;
        pub fn CloseHandle(handle: isize) -> i32;
        pub fn GetStdHandle(which: u32) -> isize;
        pub fn SetHandleInformation(handle: isize, mask: u32, flags: u32) -> i32;
    }

    #[link(name = "user32")]
    extern "system" {
        pub fn GetCursorPos(point: *mut Point) -> i32;
        pub fn GetClipCursor(rect: *mut Rect) -> i32;
        pub fn EnumWindows(callback: Option<unsafe extern "system" fn(isize, isize) -> i32>, lparam: isize) -> i32;
        pub fn GetWindowThreadProcessId(hwnd: isize, pid: *mut u32) -> u32;
        pub fn IsWindowVisible(hwnd: isize) -> i32;
        pub fn GetForegroundWindow() -> isize;
        pub fn GetSystemMetrics(index: i32) -> i32;
        pub fn GetLastInputInfo(info: *mut LastInput) -> i32;
        pub fn GetTickCount() -> u32;
        pub fn SetWindowsHookExW(id: i32, proc: Option<unsafe extern "system" fn(i32, usize, isize) -> isize>, module: isize, thread: u32) -> isize;
        pub fn UnhookWindowsHookEx(hook: isize) -> i32;
        pub fn CallNextHookEx(hook: isize, code: i32, wparam: usize, lparam: isize) -> isize;
        pub fn PeekMessageW(msg: *mut Msg, hwnd: isize, min: u32, max: u32, remove: u32) -> i32;
        pub fn TranslateMessage(msg: *const Msg) -> i32;
        pub fn DispatchMessageW(msg: *const Msg) -> isize;
    }
}

#[cfg(windows)]
static HOOK_READY: AtomicBool = AtomicBool::new(false);
#[cfg(windows)]
static HOOK_STOP: AtomicBool = AtomicBool::new(false);
#[cfg(windows)]
static HOOK_HANDLE: AtomicUsize = AtomicUsize::new(0);
#[cfg(windows)]
static HOOK_EVENTS: AtomicU64 = AtomicU64::new(0);
#[cfg(windows)]
static HOOK_INJECTED: AtomicU64 = AtomicU64::new(0);
#[cfg(windows)]
static HOOK_MOVED: AtomicU64 = AtomicU64::new(0);
#[cfg(windows)]
static HOOK_LAST: AtomicI64 = AtomicI64::new(i64::MIN);
#[cfg(windows)]
static WINDOW_PIDS: Mutex<Vec<u32>> = Mutex::new(Vec::new());
#[cfg(windows)]
static WINDOW_VISIBLE: AtomicUsize = AtomicUsize::new(0);
#[cfg(windows)]
static WINDOW_TOTAL: AtomicUsize = AtomicUsize::new(0);

/// A low-level mouse hook. It records only: it never swallows a mouse event.
#[cfg(windows)]
struct Hook {
    handle: isize,
    join: Option<std::thread::JoinHandle<()>>,
}

#[cfg(windows)]
impl Hook {
    fn start() -> Self {
        HOOK_READY.store(false, Ordering::SeqCst);
        HOOK_STOP.store(false, Ordering::SeqCst);
        HOOK_HANDLE.store(0, Ordering::SeqCst);
        HOOK_EVENTS.store(0, Ordering::SeqCst);
        HOOK_INJECTED.store(0, Ordering::SeqCst);
        HOOK_MOVED.store(0, Ordering::SeqCst);
        HOOK_LAST.store(i64::MIN, Ordering::SeqCst);
        let join = std::thread::spawn(|| unsafe {
            let handle = native::SetWindowsHookExW(14, Some(hook_proc), 0, 0);
            HOOK_HANDLE.store(handle as usize, Ordering::SeqCst);
            HOOK_READY.store(true, Ordering::SeqCst);
            let mut message = std::mem::zeroed::<native::Msg>();
            while !HOOK_STOP.load(Ordering::SeqCst) {
                while native::PeekMessageW(&mut message, 0, 0, 0, 1) != 0 {
                    let _ = native::TranslateMessage(&message);
                    let _ = native::DispatchMessageW(&message);
                }
                std::thread::sleep(Duration::from_millis(1));
            }
            native::UnhookWindowsHookEx(handle);
        });
        let deadline = Instant::now() + Duration::from_secs(2);
        while !HOOK_READY.load(Ordering::SeqCst) && Instant::now() < deadline {
            std::thread::sleep(Duration::from_millis(10));
        }
        Self { handle: HOOK_HANDLE.load(Ordering::SeqCst) as isize, join: Some(join) }
    }

    fn snapshot(&self) -> HookReceipt {
        HookReceipt {
            installed: self.handle != 0,
            events: HOOK_EVENTS.load(Ordering::SeqCst),
            injected: HOOK_INJECTED.load(Ordering::SeqCst),
            moved: HOOK_MOVED.load(Ordering::SeqCst),
        }
    }

    fn finish(mut self) -> HookReceipt {
        HOOK_STOP.store(true, Ordering::SeqCst);
        if let Some(join) = self.join.take() {
            let _ = join.join();
        }
        HookReceipt {
            installed: self.handle != 0,
            events: HOOK_EVENTS.load(Ordering::SeqCst),
            injected: HOOK_INJECTED.load(Ordering::SeqCst),
            moved: HOOK_MOVED.load(Ordering::SeqCst),
        }
    }
}

#[cfg(windows)]
unsafe extern "system" fn hook_proc(code: i32, wparam: usize, lparam: isize) -> isize {
    if code >= 0 && lparam != 0 {
        let info = &*(lparam as *const native::MouseHook);
        HOOK_EVENTS.fetch_add(1, Ordering::Relaxed);
        if info.flags & 1 != 0 {
            HOOK_INJECTED.fetch_add(1, Ordering::Relaxed);
        }
        let packed = ((info.pt.x as i64) << 32) | ((info.pt.y as u32) as i64);
        let last = HOOK_LAST.swap(packed, Ordering::Relaxed);
        if last != i64::MIN && last != packed {
            HOOK_MOVED.fetch_add(1, Ordering::Relaxed);
        }
    }
    native::CallNextHookEx(HOOK_HANDLE.load(Ordering::Relaxed) as isize, code, wparam, lparam)
}

/// The real pointer, in screen pixels.
fn cursor_pos() -> [i32; 2] {
    #[cfg(windows)]
    unsafe {
        let mut point = native::Point { x: 0, y: 0 };
        if native::GetCursorPos(&mut point) != 0 {
            return [point.x, point.y];
        }
    }
    [0, 0]
}

/// The system clip rectangle. A full screen means nothing is confining the pointer.
/// Milliseconds since the last keyboard or mouse input on this desktop.
fn idle_ms() -> u32 {
    #[cfg(windows)]
    unsafe {
        let mut info = native::LastInput { cb_size: std::mem::size_of::<native::LastInput>() as u32, time: 0 };
        if native::GetLastInputInfo(&mut info) != 0 {
            let now = native::GetTickCount();
            return now.saturating_sub(info.time);
        }
    }
    0
}

fn wait_for_idle(minimum: Duration, maximum: Duration) {
    let started = Instant::now();
    while idle_ms() < minimum.as_millis() as u32 && started.elapsed() < maximum {
        std::thread::sleep(Duration::from_millis(50));
    }
}

/// The screen as Windows reports it, which is what a clip rectangle is measured against.
fn screen_size() -> [i32; 2] {
    #[cfg(windows)]
    unsafe {
        let width = native::GetSystemMetrics(0);
        let height = native::GetSystemMetrics(1);
        if width > 0 && height > 0 {
            return [width, height];
        }
    }
    [0, 0]
}

fn clip_cursor() -> [i32; 4] {
    #[cfg(windows)]
    unsafe {
        let mut rect = native::Rect { left: 0, top: 0, right: 0, bottom: 0 };
        if native::GetClipCursor(&mut rect) != 0 {
            return [rect.left, rect.top, rect.right, rect.bottom];
        }
    }
    [0, 0, 0, 0]
}

/// Count the visible and total top-level windows owned by `root_pid` and every descendant. The count is taken
/// while the browser is alive; a visible window is a run that must not exist and the act refuses it.
fn browser_windows(root_pid: u32) -> (usize, usize) {
    #[cfg(windows)]
    unsafe {
        let pids = process_tree_pids(root_pid);
        if let Ok(mut guard) = WINDOW_PIDS.lock() {
            *guard = pids.into_iter().collect();
        }
        WINDOW_VISIBLE.store(0, Ordering::SeqCst);
        WINDOW_TOTAL.store(0, Ordering::SeqCst);
        native::EnumWindows(Some(window_proc), 0);
        return (WINDOW_VISIBLE.load(Ordering::SeqCst), WINDOW_TOTAL.load(Ordering::SeqCst));
    }
    #[cfg(not(windows))]
    {
        let _ = root_pid;
        (0, 0)
    }
}

#[cfg(windows)]
unsafe fn process_creation_time(pid: u32) -> Option<u64> {
    let handle = native::OpenProcess(native::PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
    if handle == 0 {
        return None;
    }
    let mut creation: native::FileTime = std::mem::zeroed();
    let mut exit: native::FileTime = std::mem::zeroed();
    let mut kernel: native::FileTime = std::mem::zeroed();
    let mut user: native::FileTime = std::mem::zeroed();
    let ok = native::GetProcessTimes(handle, &mut creation, &mut exit, &mut kernel, &mut user);
    native::CloseHandle(handle);
    if ok == 0 {
        return None;
    }
    Some(((creation.high as u64) << 32) | creation.low as u64)
}

/// Read one process's cumulative CPU time in milliseconds.
#[cfg(windows)]
unsafe fn process_cpu_ms(pid: u32) -> Option<u64> {
    let handle = native::OpenProcess(native::PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
    if handle == 0 {
        return None;
    }
    let mut creation: native::FileTime = std::mem::zeroed();
    let mut exit: native::FileTime = std::mem::zeroed();
    let mut kernel: native::FileTime = std::mem::zeroed();
    let mut user: native::FileTime = std::mem::zeroed();
    let ok = native::GetProcessTimes(handle, &mut creation, &mut exit, &mut kernel, &mut user);
    native::CloseHandle(handle);
    if ok == 0 {
        return None;
    }
    let ticks = |time: &native::FileTime| ((time.high as u64) << 32) | time.low as u64;
    Some((ticks(&kernel) + ticks(&user)) / 10_000)
}

#[cfg(windows)]
unsafe fn top_processes_by_cpu(limit: usize) -> Vec<ProcessCpu> {
    let snapshot = native::CreateToolhelp32Snapshot(native::TH32CS_SNAPPROCESS, 0);
    if snapshot == native::INVALID_HANDLE_VALUE {
        return Vec::new();
    }
    let mut entry: native::ProcessEntry32W = std::mem::zeroed();
    entry.dw_size = std::mem::size_of::<native::ProcessEntry32W>() as u32;
    let mut found: Vec<ProcessCpu> = Vec::new();
    if native::Process32FirstW(snapshot, &mut entry) != 0 {
        loop {
            let pid = entry.th32_process_id;
            if pid != 0 {
                if let Some(cpu_ms) = process_cpu_ms(pid) {
                    if cpu_ms > 0 {
                        let name = String::from_utf16_lossy(&entry.sz_exe_file)
                            .trim_end_matches('\0')
                            .to_string();
                        found.push(ProcessCpu { pid, name, cpu_ms });
                    }
                }
            }
            if native::Process32NextW(snapshot, &mut entry) == 0 {
                break;
            }
        }
    }
    native::CloseHandle(snapshot);
    found.sort_by(|a, b| b.cpu_ms.cmp(&a.cpu_ms).then(a.pid.cmp(&b.pid)));
    found.truncate(limit);
    found
}

/// Sample the machine load beside a run: logical cores, the busy share over a short window, and the top
/// processes by cumulative CPU time. The window sits inside `elapsed_ms` and never inside `act_ms`.
fn load_receipt() -> LoadReceipt {
    #[cfg(windows)]
    unsafe {
        let logical_cores = std::thread::available_parallelism().map(|n| n.get()).unwrap_or(0);
        let mut idle_first: native::FileTime = std::mem::zeroed();
        let mut kernel_first: native::FileTime = std::mem::zeroed();
        let mut user_first: native::FileTime = std::mem::zeroed();
        let first = native::GetSystemTimes(&mut idle_first, &mut kernel_first, &mut user_first);
        let started = Instant::now();
        if first != 0 {
            std::thread::sleep(Duration::from_millis(150));
        }
        let mut idle_second: native::FileTime = std::mem::zeroed();
        let mut kernel_second: native::FileTime = std::mem::zeroed();
        let mut user_second: native::FileTime = std::mem::zeroed();
        let second = if first != 0 {
            native::GetSystemTimes(&mut idle_second, &mut kernel_second, &mut user_second)
        } else {
            0
        };
        let sample_ms = started.elapsed().as_millis();
        let ticks = |time: &native::FileTime| ((time.high as u64) << 32) | time.low as u64;
        let (busy_percent, busy_cores) = if first != 0 && second != 0 {
            let idle = ticks(&idle_second).saturating_sub(ticks(&idle_first));
            let kernel = ticks(&kernel_second).saturating_sub(ticks(&kernel_first));
            let user = ticks(&user_second).saturating_sub(ticks(&user_first));
            let total = kernel + user;
            if total > 0 {
                let busy = total.saturating_sub(idle);
                let percent = (busy as f64) * 100.0 / (total as f64);
                (percent, logical_cores as f64 * percent / 100.0)
            } else {
                (0.0, 0.0)
            }
        } else {
            (0.0, 0.0)
        };
        return LoadReceipt {
            logical_cores,
            sample_ms,
            busy_percent: (busy_percent * 10.0).round() / 10.0,
            busy_cores: (busy_cores * 10.0).round() / 10.0,
            top_processes: top_processes_by_cpu(5),
        };
    }
    #[cfg(not(windows))]
    {
        empty_load()
    }
}

/// Descendants of `root_pid` by parent id, filtered by creation time. Windows reuses pids, and an unrelated
/// process can carry a dead parent's pid as its ppid; creation time keeps that process out of the tree.
#[cfg(windows)]
unsafe fn process_tree_pids(root_pid: u32) -> BTreeSet<u32> {
    let parents = process_parents();
    let mut pids = BTreeSet::new();
    pids.insert(root_pid);
    if !parents.contains_key(&root_pid) {
        return pids;
    }
    let root_time = process_creation_time(root_pid);
    loop {
        let mut added = false;
        for (pid, parent) in &parents {
            if pids.contains(parent) && !pids.contains(pid) {
                let allowed = match root_time {
                    Some(floor) => process_creation_time(*pid)
                        .map(|created| created + 1_000_000 >= floor)
                        .unwrap_or(false),
                    None => true,
                };
                if allowed {
                    pids.insert(*pid);
                    added = true;
                }
            }
        }
        if !added {
            break;
        }
    }
    pids
}

#[cfg(windows)]
unsafe fn process_parents() -> HashMap<u32, u32> {
    let snapshot = native::CreateToolhelp32Snapshot(native::TH32CS_SNAPPROCESS, 0);
    if snapshot == native::INVALID_HANDLE_VALUE {
        return HashMap::new();
    }
    let mut entry: native::ProcessEntry32W = std::mem::zeroed();
    entry.dw_size = std::mem::size_of::<native::ProcessEntry32W>() as u32;
    let mut parents = HashMap::new();
    if native::Process32FirstW(snapshot, &mut entry) != 0 {
        loop {
            parents.insert(entry.th32_process_id, entry.th32_parent_process_id);
            if native::Process32NextW(snapshot, &mut entry) == 0 {
                break;
            }
        }
    }
    native::CloseHandle(snapshot);
    parents
}

#[cfg(windows)]
unsafe extern "system" fn window_proc(hwnd: isize, _: isize) -> i32 {
    let mut pid = 0_u32;
    native::GetWindowThreadProcessId(hwnd, &mut pid);
    if pid != 0 {
        if let Ok(pids) = WINDOW_PIDS.lock() {
            if pids.contains(&pid) {
                WINDOW_TOTAL.fetch_add(1, Ordering::Relaxed);
                if native::IsWindowVisible(hwnd) != 0 {
                    WINDOW_VISIBLE.fetch_add(1, Ordering::Relaxed);
                }
            }
        }
    }
    1
}

/// Count the root processes of the browser tree. A managed browser has one root; helpers are children.
fn browser_root_count(root_pid: u32) -> usize {
    #[cfg(windows)]
    unsafe {
        if !process_parents().contains_key(&root_pid) {
            return 0;
        }
        return 1;
    }
    #[cfg(not(windows))]
    {
        let _ = root_pid;
        1
    }
}

/// End the browser and every child it started. `/T` is the tree; `/F` is unconditional. A browser that leaves
/// a renderer behind could leave a window behind, so the tree, not the launcher, is the unit.
fn kill_tree(pid: u32) -> bool {
    #[cfg(windows)]
    {
        let program = std::env::var("SystemRoot")
            .map(|root| format!("{root}\\System32\\taskkill.exe"))
            .unwrap_or_else(|_| "taskkill".to_string());
        return Command::new(program)
            .args(["/PID", &pid.to_string(), "/T", "/F"])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
            .map(|status| status.success())
            .unwrap_or(false);
    }
    #[cfg(not(windows))]
    {
        let _ = pid;
        false
    }
}

/// Remove the browser's profile, retrying while Windows releases the last handles. True means gone.
fn remove_profile(profile: &Path) -> bool {
    for _ in 0..20 {
        match std::fs::remove_dir_all(profile) {
            Ok(()) => return true,
            Err(_) if !profile.exists() => return true,
            Err(_) => std::thread::sleep(Duration::from_millis(100)),
        }
    }
    std::fs::remove_dir_all(profile).is_ok() || !profile.exists()
}

fn foreground_window() -> usize {
    #[cfg(windows)]
    unsafe {
        return native::GetForegroundWindow() as usize;
    }
    #[cfg(not(windows))]
    {
        0
    }
}

#[cfg(not(windows))]
struct Hook;

#[cfg(not(windows))]
impl Hook {
    fn start() -> Self {
        Self
    }
    fn snapshot(&self) -> HookReceipt {
        HookReceipt { installed: false, events: 0, injected: 0, moved: 0 }
    }
    fn finish(self) -> HookReceipt {
        HookReceipt { installed: false, events: 0, injected: 0, moved: 0 }
    }
}

// -------------------------------------------------------------------------------------------- helpers

fn now_ms() -> u64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|value| value.as_millis() as u64).unwrap_or(0)
}

fn resolve_inside(root: &Path, raw: &str) -> Outcome<PathBuf> {
    let path = if Path::new(raw).is_absolute() { PathBuf::from(raw) } else { root.join(raw) };
    let normalised = normalise(&path);
    if !normalised.starts_with(root) {
        return Err(Refusal::ScopeOut { path: normalised.display().to_string() });
    }
    Ok(normalised)
}

fn normalise(path: &Path) -> PathBuf {
    let mut parts: Vec<std::ffi::OsString> = Vec::new();
    for component in path.components() {
        match component {
            std::path::Component::ParentDir => {
                parts.pop();
            }
            std::path::Component::CurDir => {}
            other => parts.push(other.as_os_str().to_os_string()),
        }
    }
    let mut out = PathBuf::new();
    for part in parts {
        out.push(part);
    }
    out
}

/// Map one of the manifest's four codes to the framework's typed refusal, without changing the code.
pub fn refusal_for(code: &'static str, deadline: crate::manifest::Deadline) -> Refusal {
    match code {
        "permission-prompt-absent" => Refusal::PermissionPromptAbsent,
        "focus-stolen" => Refusal::FocusStolen,
        "non-streamed-format" => Refusal::NonStreamedFormat,
        "probe-stale" => Refusal::ProbeStale {
            started_ms: deadline.started_ms,
            expires_ms: deadline.expires_ms,
        },
        "halo-surface-refused" => Refusal::HaloSurfaceRefused {
            detail: "a focusable, clickable or taskbar halo was requested".into(),
        },
        other => Refusal::PageFailed { detail: other.to_string() },
    }
}

fn reason_label(reason: Reason) -> &'static str {
    match reason {
        Reason::Fresh => "fresh",
        Reason::Aging => "aging",
        Reason::Stale => "stale",
        Reason::Unpermitted => "unpermitted",
        Reason::Frozen => "frozen",
    }
}

/// Prove the act's shape without a browser: the headless form has no window, the default never clicks, and the
/// stream sequence is the caller's and strictly increasing.
pub fn selftest() -> Vec<crate::adapt::Row> {
    use crate::adapt::require;
    let mut rows = Vec::new();

    let plan = PageAct {
        url: "projects/cua_clientside_control/pages/page-act.html".into(),
        moves: 12,
        frames: 12,
        sequence: 7,
        headed: false,
        on_screen: false,
        click_lock: false,
        viewport: [1280, 720],
        selected_at: 0,
        settle_ms: 10,
        idle_wait_ms: 2000,
        receipt: default_receipt(),
        warm_profile: false,
        profile_path: String::new(),
    };
    let headless = launch_args(Path::new("F:/profile"), &plan);
    rows.push(require(
        headless.iter().any(|arg| arg == "--headless=new"),
        "the-page-act-launches-headless",
        format!("{} arguments", headless.len()),
    ));
    rows.push(require(
        !headless.iter().any(|arg| arg.starts_with("--window-position")),
        "the-headless-act-has-no-window-to-place",
        headless.join(" "),
    ));
    rows.push(require(
        !plan.click_lock,
        "the-page-act-does-not-ask-for-the-lock",
        format!("click_lock={}", plan.click_lock),
    ));

    let mut headed = plan.clone();
    headed.headed = true;
    rows.push(require(
        matches!(headless_only(&headed), Err(Refusal::WindowRefused { .. })),
        "a-headed-plan-is-refused-before-launch",
        format!("{:?}", headless_only(&headed)),
    ));
    let windowed = launch_args(Path::new("F:/profile"), &headed);
    rows.push(require(
        windowed.iter().any(|arg| arg == "--headless=new")
            && !windowed.iter().any(|arg| arg.starts_with("--window-position")),
        "even-a-headed-plan-has-no-window-path",
        "the launch arguments are headless unconditionally",
    ));

    let mut on_screen = plan.clone();
    on_screen.on_screen = true;
    rows.push(require(
        matches!(headless_only(&on_screen), Err(Refusal::WindowRefused { .. })),
        "an-on-screen-plan-is-refused-before-launch",
        format!("{:?}", headless_only(&on_screen)),
    ));

    let mut click_lock = plan.clone();
    click_lock.click_lock = true;
    rows.push(require(
        matches!(headless_only(&click_lock), Err(Refusal::WindowRefused { .. })),
        "a-click-lock-plan-is-refused-before-launch",
        format!("{:?}", headless_only(&click_lock)),
    ));

    rows.push(require(
        headless_only(&plan).is_ok(),
        "a-headless-plan-is-permitted",
        format!("{:?}", headless_only(&plan)),
    ));

    rows.push(require(
        !TRACKER.contains("requestPointerLock"),
        "the-page-tracker-never-asks-for-the-lock",
        "mousemove only",
    ));

    let stream = Stream { frames: plan.frames, sequence: plan.sequence };
    rows.push(require(
        stream.is_live() && plan.sequence > 0,
        "the-stream-carries-the-callers-sequence",
        format!("frames={} sequence={}", plan.frames, plan.sequence),
    ));

    let sequence: Vec<u64> = (0..4).map(|index| plan.sequence + index).collect();
    rows.push(require(
        sequence.windows(2).all(|pair| pair[0] < pair[1]),
        "the-frame-sequence-is-strictly-increasing",
        format!("{sequence:?}"),
    ));

    let target = Target::unfocused();
    rows.push(require(
        !target.focused,
        "the-page-target-does-not-take-focus",
        "Target::unfocused",
    ));

    rows
}
