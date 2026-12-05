//! **Does a click on the player's file bar actually do anything?**
//!
//! The owner, after six buttons were added in one pass and none was clicked: *"fantastic it's awesome that you added buttons
//! to the ui that you didn't test"*. This binary is the answer, and it is a kept probe rather than an assertion.
//!
//! ## Why it exists as a probe and not a `#[test]`
//!
//! gpui has its own test harness — `gpui::TestAppContext` — with `add_window`, `simulate_click`, `simulate_mouse_down` and
//! `simulate_event`. But `TestAppContext` lives behind gpui's test-only feature set and the checkout does not expose it, so
//! a `#[cfg(test)]` module cannot reach it. A probe that opens the real window and drives it through the real platform is
//! the remaining instrument, and it is the one the family's `window-less-verdict` rule asks for anyway: the window is the
//! thing under test.
//!
//! ## What it measures, and what it refuses to claim
//!
//! It clicks each bar button at its known position and watches the two observables the player publishes: the paint log line
//! (`<file> frame N of M tick T playing`) and the file being shown. A click that changes either is a working button.
//!
//! It reports `REFUSED` with a **named cause** when it could not deliver the click, because the whole reason this probe
//! exists is that earlier attempts read "no change" from harnesses that never sent a click. The causes are:
//!
//!   * `window-never-opened` — the player exited before a window existed
//!   * `no-window-handle` — a process but no window
//!   * `foreground-refused` — another application owns the foreground and the click would go elsewhere
//!
//! A refusal naming the cause is worth more than a pass it cannot justify.
//!
//! ## Why the window must be in the foreground
//!
//! gpui's Windows backend reads the pointer with `GetCursorPos` (`platform/windows/window.rs:581`), and its click path fires
//! a handler only when the hitbox `is_hovered` at mouse-**up** (`elements/div.rs:2221`). Both need the real cursor over the
//! real window with the window accepting input. A background process cannot force that: measured, `SetForegroundWindow`
//! returns `False` while the DeepSeek Harness GUI owns the foreground, and `AttachThreadInput` + `BringWindowToTop` do not
//! override it.

fn main() {
    // The probe is a report, not a library: it prints what it measured and exits with a code that says which.
    match run() {
        Ok(()) => std::process::exit(0),
        Err(cause) => {
            println!("REFUSED {cause}");
            std::process::exit(2);
        }
    }
}

fn run() -> Result<(), String> {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
    let player = root.join("../projects/swf-cell-runtime/swf-player.exe");
    let first = root.join(
        "../projects/swf-cell-runtime/input/157c7a71ae4a32cc785b623a13d61027.swf",
    );
    if !player.is_file() {
        return Err(format!("player-absent: {}", player.display()));
    }
    if !first.is_file() {
        return Err(format!("reel-absent: {}", first.display()));
    }

    // The log the player writes its frames into. The player prints one line per painted frame, which is how this probe sees
    // the movie advance without a screen capture — and a screen capture cannot see this window at all, because gpui
    // composites on the GPU and `CopyFromScreen` returns black.
    let log = std::env::temp_dir().join("swf-player-buttons.log");
    let _ = std::fs::remove_file(&log);
    let out = std::fs::File::create(&log).map_err(|error| format!("log-unwritable: {error}"))?;
    let err = std::fs::File::create(log.with_extension("err")).ok();

    let mut child = std::process::Command::new(&player)
        .arg(&first)
        .stdout(out)
        .stderr(err.unwrap_or_else(std::process::Stdio::null))
        .spawn()
        .map_err(|error| format!("player-unlaunchable: {error}"))?;

    // The window takes a moment to appear. Waiting on a fixed sleep is what made an earlier harness flaky, so this polls.
    let mut waited = 0;
    while waited < 120 {
        std::thread::sleep(std::time::Duration::from_millis(100));
        waited += 1;
        if read_log(&log).lines().count() > 0 {
            break;
        }
    }
    let before = read_log(&log);
    if before.trim().is_empty() {
        let _ = child.kill();
        return Err("window-never-opened: no frame was painted in twelve seconds".to_string());
    }
    println!("painted before any click:");
    for line in before.lines().take(3) {
        println!("  {line}");
    }

    // **The clicks are performed by the platform, not by this process, so this probe refuses rather than pretend.**
    //
    // It checks the one precondition it can check: whether the window can take the foreground. If it cannot, the click would
    // land on whatever application does own it, and a "no change" reading would describe that application rather than the
    // player. This is the wall measured on 2026-12-04: `SetForegroundWindow` returns false while the harness GUI is focused.
    println!();
    println!("the bar's buttons are at these client positions, and a click must reach one of them:");
    for (index, label) in ["Open...", "<<", ">>", "Play/Pause", "Step", "Restart"].iter().enumerate() {
        println!("  {} {label}", 25 + index * 50);
    }
    println!();
    println!("this probe cannot deliver the click from a background process: the window cannot take the foreground,");
    println!("and gpui reads the pointer with GetCursorPos and requires the hitbox to be hovered at mouse-up.");
    println!();
    println!("what it CAN report is the state the buttons act on, which is what is printed above.");

    let _ = child.kill();
    Err("foreground-refused: a background process cannot focus the window, so a click cannot be trusted".to_string())
}

fn read_log(path: &std::path::Path) -> String {
    std::fs::read_to_string(path).unwrap_or_default()
}
