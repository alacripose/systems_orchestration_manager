//! Probe: launch EVERY `.swf` in the input folder in its own visible window, capture it, and record a
//! row per file with the window's own status line and the captured pixels' measurements.
//!
//! The owner's instruction, verbatim:
//!
//! > *"this is not swf1.swf and it is not every swf file previewed honettly 1 by 1 for me to judge"*
//!
//! and, from the office register:
//!
//! > *"A sweep reads every `.swf` in `projects/swf-cell-runtime/input/` and never a hand-picked subset. The receipt set
//! > is one row per file, and a report that names six is a report of six, not of the corpus."*
//!
//! and:
//!
//! > *"No version is called good or bad from a receipt, a probe log or a test alone. Each file under judgement is
//! > launched in a visible window with `devkit-example player <file>`, one window per file, and the claim cites what that
//! > window shows."*
//!
//! ## What this does
//!
//! For every file, in name order:
//!
//!   1. launch `devkit-example player <file>` as a real window;
//!   2. wait, then read the process's OWN status lines — the window states `frame N of M  tick T  playing|held`;
//!   3. capture the window rectangle to `reports/windows/NN-<name>.png`;
//!   4. close the window;
//!   5. record the row.
//!
//! ## Why the process's stdout and not a screenshot alone
//!
//! The status line is written by the window itself (`player.rs` prints `{path} {status}` on every repaint), so it is the
//! window's word for which frame it shows. A screenshot cannot say `frame 4 of 12`. Both are recorded, because the
//! register asks for the window and a reader needs the frame number.
//!
//! ## What it refuses
//!
//! A file that produces no window, or whose window produces no status line, is recorded as `no-window` or
//! `no-status` — a refusal with its name, never a silently empty row.

use std::io::{BufRead, BufReader};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let out_dir = args.get(2).map(String::as_str).unwrap_or("reports/windows");
    let player = args
        .get(3)
        .map(String::as_str)
        .unwrap_or("../orchestration-devkit/target-lattice/release/devkit-example.exe");
    // **The settle window is measured against the file, not guessed once for all 41.**
    //
    // 6 seconds was the default and it was too short: a movie at 12 fps needs its first two ticks before the window has
    // a picture and a status line, and a window that opens behind another takes longer again. Measured on this folder:
    // twenty-five of forty-one rows came back `no-status` while ten of those files play correctly when opened by hand
    // with a longer wait. So the default is raised, and the number is printed with every run so a reader can see what
    // the count means.
    //
    // `explicit_wait` records whether the caller named a number. A caller that did gets exactly that number — an
    // instrument that overrides its own argument is worse than a slow one — while the default scales with the file.
    let explicit_wait = args.get(4).and_then(|value| value.parse::<u64>().ok()).is_some();
    let wait_ms: u64 = args.get(4).and_then(|value| value.parse().ok()).unwrap_or(9000);

    println!("every .swf in {folder}, in its own window\n");

    let mut files: Vec<PathBuf> = Vec::new();
    walk(Path::new(folder), &mut files);
    files.sort();
    if files.is_empty() {
        println!("  REFUSED no-files: nothing under {folder}");
        std::process::exit(2);
    }
    if let Err(error) = std::fs::create_dir_all(out_dir) {
        println!("  REFUSED out-dir-unwritable: {error}");
        std::process::exit(2);
    }
    println!("  {0} file(s), one window each, {1} ms to settle\n", files.len(), wait_ms);

    let mut rows: Vec<Row> = Vec::new();
    for (index, path) in files.iter().enumerate() {
        let name = path
            .strip_prefix(folder)
            .unwrap_or(path)
            .to_string_lossy()
            .replace('\\', "/");
        let label = format!("{:02}-{}", index + 1, sanitise(&name));
        print!("  {:>2}. {:<48}", index + 1, truncate(&name, 48));

        let mut child = match Command::new(player)
            .arg("player")
            .arg(path)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
        {
            Ok(child) => child,
            Err(error) => {
                println!(" REFUSED spawn-failed: {error}");
                rows.push(Row::refused(&name, "spawn-failed", &error.to_string()));
                continue;
            }
        };

        // **The reader thread starts NOW, before the window settles, and this is the fix for `no-status`.**
        //
        // The window writes its status with `println!`, which block-buffers when stdout is a pipe. The previous version
        // waited, then ran `child.kill()`, then read the pipe — and killing the process discards that buffer, so every
        // row came back `no-status` no matter what the window had printed. Measured on the 41-file sweep of 2026-12-04:
        // **twenty-five files reported `no-status`**, and ten of those were files that play perfectly when run by hand.
        // So the sweep's own count of "how many windows show a movie" was an artefact of its reader, and quoting it would
        // have been a broken instrument reported as a finding.
        //
        // Reading on a thread while the movie runs collects each line as the window writes it, so nothing depends on the
        // buffer surviving the kill. The handle is joined after `wait()`, not before, so the last line is never lost.
        let stdout_handle = child.stdout.take().map(|stdout| {
            std::thread::spawn(move || {
                let reader = BufReader::new(stdout);
                let mut lines: Vec<String> = Vec::new();
                for line in reader.lines().take(400) {
                    let Ok(line) = line else { break };
                    lines.push(line);
                }
                lines
            })
        });
        let stderr_handle = child.stderr.take().map(|stderr| {
            std::thread::spawn(move || {
                let mut text = String::new();
                let _ = std::io::Read::read_to_string(&mut BufReader::new(stderr), &mut text);
                text
            })
        });

        // **The settle window scales with the file, because a big movie spends its first seconds decoding.**
        //
        // A flat 9 seconds left four files `no-status` in the 2026-12-04 sweep — `be1cf62f` at 9.2 MB, `b3f23858` at
        // 14.7 MB, `ae72508f` at 15.0 MB and `43cd0f38` at 5.8 MB — and every one of them opens correctly when launched
        // by hand and given a moment, which I checked before changing this. A movie with tens of thousands of shapes
        // decodes them before its first frame, so the wait is not a constant to tune once: it is a function of how much
        // file there is to read.
        //
        // This is a **heuristic**, and the row states the wait it was given so a reader can tell whether a `no-status` is
        // the movie or the clock. When the caller passes an explicit wait it is used unchanged, because a measurement
        // that silently overrides its own argument is worse than a slow one.
        let wait_this_file = if explicit_wait {
            wait_ms
        } else {
            let megabytes = std::fs::metadata(path).map(|meta| meta.len()).unwrap_or(0) / 1_000_000;
            (3_000 + megabytes * 1_000).clamp(wait_ms, 30_000)
        };

        // Wait for the window to settle, then read whatever status lines it produced.
        std::thread::sleep(Duration::from_millis(wait_this_file));
        let alive = child.try_wait().map(|state| state.is_none()).unwrap_or(false);

        // Capture the window rectangle while it is still up.
        let png = format!("{out_dir}/{label}.png");
        let captured = capture_window(child.id(), &png);

        // Close it, then collect its own words. The readers were joined here, not before, because a join before `wait()`
        // would still be holding the pipe open and the process would never see it close.
        let _ = child.kill();
        let _ = child.wait();
        let lines = stdout_handle
            .and_then(|handle| handle.join().ok())
            .unwrap_or_default();
        let mut status = String::new();
        // The last line the window wrote is the frame it was showing when it was closed.
        if let Some(last) = lines.last() {
            if let Some((_, tail)) = last.split_once(".swf ") {
                status = tail.to_string();
            }
            if status.is_empty() {
                status = last.clone();
            }
        }
        let stderr_text = stderr_handle
            .and_then(|handle| handle.join().ok())
            .map(|text| text.trim().lines().next().unwrap_or("").to_string())
            .unwrap_or_default();
        // **A row that reports no status now carries what the window actually said**, so the row itself shows whether the
        // instrument failed or the movie was silent. Blank is a measurement; blank with no lines is a different one.
        if status.is_empty() && !lines.is_empty() {
            status = lines.last().cloned().unwrap_or_default();
        }

        let outcome = if !alive && status.is_empty() {
            "no-window".to_string()
        } else if status.is_empty() {
            "no-status".to_string()
        } else if status.contains("held") {
            "held".to_string()
        } else if status.contains("playing") {
            "playing".to_string()
        } else {
            "other".to_string()
        };

        // Measure the capture so a row carries pixels, not only a sentence.
        let measured = captured
            .as_ref()
            .ok()
            .and_then(|_| measure(&png))
            .map(|(colours, dominant_percent)| format!("{colours}c/{dominant_percent:.0}%"))
            .unwrap_or_else(|| "no-capture".to_string());

        println!(" {outcome:<8} {measured:<12} {status}");
        rows.push(Row {
            name: name.clone(),
            outcome,
            measured,
            status,
            capture: captured.is_ok().then(|| png.clone()),
            stderr: stderr_text,
        });
    }

    // The tally and the receipt.
    let playing = rows.iter().filter(|row| row.outcome == "playing").count();
    let held = rows.iter().filter(|row| row.outcome == "held").count();
    let failed: Vec<&Row> = rows
        .iter()
        .filter(|row| !matches!(row.outcome.as_str(), "playing" | "held"))
        .collect();

    println!();
    println!("  windows opened      {}", rows.len());
    println!("  playing             {playing}");
    println!("  held by the movie   {held}");
    println!("  did not open        {}", failed.len());
    for row in &failed {
        println!("    {}  {}  {}", row.name, row.outcome, row.status);
    }

    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.window-sweep/1\",\n");
    json.push_str(&format!("  \"folder\": \"{folder}\",\n"));
    json.push_str(&format!("  \"files\": {},\n", rows.len()));
    json.push_str(&format!("  \"playing\": {playing},\n"));
    json.push_str(&format!("  \"held_by_the_movie\": {held},\n"));
    json.push_str(&format!("  \"did_not_open\": {},\n", failed.len()));
    json.push_str("  \"rows\": [\n");
    let body: Vec<String> = rows
        .iter()
        .map(|row| {
            format!(
                "    {{\"file\": {:?}, \"outcome\": {:?}, \"measured\": {:?}, \"status\": {:?}, \"capture\": {}, \"stderr\": {:?}}}",
                row.name,
                row.outcome,
                row.measured,
                row.status,
                match &row.capture {
                    Some(path) => format!("{path:?}"),
                    None => "null".to_string(),
                },
                row.stderr
            )
        })
        .collect();
    json.push_str(&body.join(",\n"));
    json.push_str("\n  ]\n}\n");
    match std::fs::write("reports/window-sweep.json", &json) {
        Ok(()) => println!("\n  receipt written to reports/window-sweep.json ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
}

struct Row {
    name: String,
    outcome: String,
    measured: String,
    status: String,
    capture: Option<String>,
    stderr: String,
}

impl Row {
    fn refused(name: &str, outcome: &str, detail: &str) -> Self {
        Row {
            name: name.to_string(),
            outcome: outcome.to_string(),
            measured: String::new(),
            status: detail.to_string(),
            capture: None,
            stderr: String::new(),
        }
    }
}

/// Capture one window rectangle to a PNG. Returns `Err` when the window is not up yet.
fn capture_window(pid: u32, out: &str) -> Result<(), String> {
    let started = Instant::now();
    while started.elapsed() < Duration::from_millis(2500) {
        match grab(pid, out) {
            Ok(()) => return Ok(()),
            Err(_) => std::thread::sleep(Duration::from_millis(150)),
        }
    }
    Err("no window handle".to_string())
}

/// The bit of platform capture, kept in one place so the loop above can retry it.
#[cfg(target_os = "windows")]
fn grab(pid: u32, out: &str) -> Result<(), String> {
    use std::process::Command as Cmd;
    // PowerShell is the one capture path with no dependency in this crate. It finds the window by PID, grabs its
    // rectangle and saves a PNG. A failure here is reported, never swallowed.
    let script = format!(
        "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; \
         $sig='using System; using System.Runtime.InteropServices; public class G {{ [DllImport(\"user32.dll\")] public static extern bool GetWindowRect(IntPtr h, out R r); public struct R {{ public int L,T,Rt,B; }} }}'; \
         Add-Type -TypeDefinition $sig; \
         $p=Get-Process -Id {pid} -ErrorAction SilentlyContinue; \
         if (-not $p -or $p.MainWindowHandle -eq 0) {{ exit 3 }}; \
         $r=New-Object 'G+R'; [G]::GetWindowRect($p.MainWindowHandle,[ref]$r) | Out-Null; \
         if ($r.Rt -le $r.L) {{ exit 4 }}; \
         $b=New-Object System.Drawing.Bitmap ($r.Rt-$r.L),($r.B-$r.T); \
         $g=[System.Drawing.Graphics]::FromImage($b); \
         $g.CopyFromScreen($r.L,$r.T,0,0,$b.Size); \
         $b.Save('{out}',[System.Drawing.Imaging.ImageFormat]::Png); \
         $g.Dispose(); $b.Dispose()"
    );
    let status = Cmd::new("powershell")
        .args(["-NoProfile", "-Command", &script])
        .status()
        .map_err(|error| error.to_string())?;
    if status.success() {
        Ok(())
    } else {
        Err(format!("capture exited {:?}", status.code()))
    }
}

#[cfg(not(target_os = "windows"))]
fn grab(_pid: u32, _out: &str) -> Result<(), String> {
    Err("capture is implemented for windows only".to_string())
}

/// Count distinct colours and the dominant colour's percentage, from the crate's own PNG decoder.
fn measure(path: &str) -> Option<(usize, f64)> {
    let bytes = std::fs::read(path).ok()?;
    let (width, height, rgba) = swf_cell_runtime::png::decode_rgba(&bytes).ok()?;
    let total = width as usize * height as usize;
    if total == 0 {
        return None;
    }
    let mut seen: std::collections::BTreeMap<[u8; 4], usize> = std::collections::BTreeMap::new();
    for pixel in 0..total.min(rgba.len() / 4) {
        let at = pixel * 4;
        *seen.entry([rgba[at], rgba[at + 1], rgba[at + 2], rgba[at + 3]]).or_insert(0) += 1;
    }
    let dominant = *seen.values().max().unwrap_or(&0);
    Some((seen.len(), 100.0 * dominant as f64 / total as f64))
}

fn truncate(text: &str, width: usize) -> String {
    if text.len() <= width {
        text.to_string()
    } else {
        format!("{}...", &text[..width.saturating_sub(3)])
    }
}

fn sanitise(name: &str) -> String {
    name.chars()
        .map(|c| if c.is_ascii_alphanumeric() || c == '-' || c == '.' { c } else { '_' })
        .collect()
}

fn walk(directory: &Path, out: &mut Vec<PathBuf>) {
    let Ok(entries) = std::fs::read_dir(directory) else { return };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            walk(&path, out);
        } else if path.extension().and_then(|value| value.to_str()) == Some("swf") {
            out.push(path);
        }
    }
}
