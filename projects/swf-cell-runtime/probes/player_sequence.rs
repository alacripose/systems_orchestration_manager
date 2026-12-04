//! Probe: replay exactly what the player's window does, so a blank window has a cause and not a shrug.
//!
//! The window `reports/window-0f-live2.png` is **90.8% `#0c0e11`** — that colour is `player.rs` line 232, the window's
//! own background — so `self.picture` was `None` when the frame was drawn and `rgba_image` had refused the buffer. The
//! probe that says the stage paints 519 colours is `probes/stage_family.rs`, and it calls `Stage::paint()` directly.
//!
//! The gap between those two facts is the player's own sequence, which this probe runs step by step:
//!
//!   1. `Stage::open(bytes)`            — what the stage holds after opening
//!   2. `stage.showing()`               — the frame index the window would paint
//!   3. `stage.paint()`                 — the bytes
//!   4. `bytes.len() == w*h*4`          — the exact test `rgba_image` refuses on
//!   5. `stage.advance()` then `paint()` — the tick path, so an unchanged frame is visible
//!
//! ## Why each step is a row
//!
//! A blank window is consistent with at least four different faults: the stage painted nothing, the stage painted a
//! buffer of the wrong length, the picture was built and not shown, or the window never repainted. Printing the four
//! numbers separates them instead of guessing, and the length check is the same arithmetic `rgba_image` runs so this
//! probe cannot disagree with the window about it.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0f7f17b06a21fbe58148c329972b3a45.swf");

    println!("replaying the player's own sequence\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };

    // 1. Open, exactly as `player::run` does.
    let mut stage = match swf_cell_runtime::stage_live::Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("  REFUSED stage-open-refused: {refusal}");
            std::process::exit(2);
        }
    };
    let width = stage.width();
    let height = stage.height();
    println!("  {want}");
    println!("  stage.width x height   {width} x {height}");
    println!("  expected buffer length {}", u64::from(width) * u64::from(height) * 4);
    println!("  frame_rate             {}", stage.frame_rate);
    println!("  held                   {}", stage.held);
    println!();

    // 2-4. What the window would do on its first repaint.
    println!("  {:>5} {:>6} {:<16} {:>7} {:>9} {:>8}  {}", "step", "frame", "painted_by", "len", "expected", "match", "status");
    let mut faults: Vec<&'static str> = Vec::new();
    for step in 0..40usize {
        let showing = stage.showing();
        let painted = stage.paint();
        let expected = u64::from(width) * u64::from(height) * 4;
        let matches = painted.len() as u64 == expected;
        if !matches {
            faults.push("buffer-length-mismatch");
        }
        let status = stage.status();
        println!(
            "  {step:>5} {showing:>6} {:<16} {:>7} {:>9} {:>8}  {}",
            stage.painted_by,
            painted.len(),
            expected,
            if matches { "yes" } else { "NO" },
            status
        );

        // 5. The tick path: advance, then paint. A stage that never advances shows one frame forever.
        if step == 0 {
            let advanced = stage.advance();
            println!("           advance() -> {advanced}  playing={} held={} tick={} showing={}", stage.playing, stage.held, stage.tick, stage.showing());
        }
    }

    // The claim the window needs: is there a buffer of exactly the size `rgba_image` accepts?
    let painted = stage.paint();
    let expected = u64::from(width) * u64::from(height) * 4;
    println!();
    if painted.len() as u64 != expected {
        println!(
            "  REFUSED buffer-length-mismatch: paint() returns {} bytes, rgba_image requires {expected}.",
            painted.len()
        );
        println!("  That is the exact test `player.rs:99` refuses on, so the window shows its own background.");
        std::process::exit(2);
    }
    println!("  buffer length is exactly {} = {width} x {height} x 4, so `rgba_image` accepts it", painted.len());

    // And it is a picture, not a wash.
    let mut seen: std::collections::BTreeSet<[u8; 3]> = std::collections::BTreeSet::new();
    for pixel in painted.chunks_exact(4) {
        seen.insert([pixel[0], pixel[1], pixel[2]]);
    }
    let ground = {
        let mut count = 0usize;
        for pixel in painted.chunks_exact(4) {
            if pixel[0] == 0x0c && pixel[1] == 0x0e && pixel[2] == 0x11 {
                count += 1;
            }
        }
        count
    };
    let percent = 100.0 * ground as f64 / (painted.len() / 4).max(1) as f64;
    println!("  distinct colours {}   family ground #0c0e11 in {percent:.1}%", seen.len());
    if percent > 70.0 {
        println!("  REFUSED window-background-not-replaced: the painted buffer is still mostly the window's own colour,");
        println!("  so what reaches the window is the background and not a movie.");
        std::process::exit(2);
    }
    println!("  the buffer is a movie surface, not the window background");
}

fn find(directory: &std::path::Path, want: &str) -> Option<std::path::PathBuf> {
    for entry in std::fs::read_dir(directory).ok()?.flatten() {
        let path = entry.path();
        if path.is_dir() {
            if let Some(found) = find(&path, want) {
                return Some(found);
            }
        } else if path.file_name().and_then(|value| value.to_str()) == Some(want) {
            return Some(path);
        }
    }
    None
}
