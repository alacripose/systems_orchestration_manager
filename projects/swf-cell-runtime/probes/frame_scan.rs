//! Probe: does the STAGE's own buffer turn black on some frames, and at which frame does it start?
//!
//! ## Why this exists
//!
//! `44a5c0896c8c1bc31fd437395e39aa76.swf` animates and draws content, but the owner reports the frame is "mostly black".
//! Two measurements already disagree in a way that has to be explained before any fix:
//!
//!     reports/44a5-stage.png   frame 391 through Stage::paint   #cccccc 83.0%, #000000  3.4%
//!     reports/44a5-live.png    the same file in the window      #000000 78.0%, #c27c8b  2.6%
//!
//! The stage says light grey; the window says black. `Stage::paint` returns exactly `width*height*4` bytes and the
//! background is `[204,204,204,255]`, so either a later frame really is black, or a frame the probe never looked at is.
//!
//! ## What it prints
//!
//! **Every** frame, with the colour that dominates it and how much of the buffer is black. A movie whose early frames are
//! black and whose late frames are grey is a fade the file states; a movie whose frames are all grey on the stage and
//! black in the window is a wiring fault. Printing all 397 separates those instead of guessing from one frame.
//!
//! The alpha column matters too: `rgba_image` forces alpha opaque, so a buffer that is `[0,0,0,0]` renders black. A frame
//! whose pixels are all alpha-zero would explain the window exactly while the PNG (which composites onto white) shows
//! grey.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("44a5c0896c8c1bc31fd437395e39aa76.swf");
    let out = args.get(3).map(String::as_str).unwrap_or("reports/frame-scan.json");

    println!("which frames the stage itself paints black\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let mut stage = match swf_cell_runtime::stage_live::Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("  REFUSED stage-open-refused: {refusal}");
            std::process::exit(2);
        }
    };
    println!("  {want}");
    println!("  {} frame(s), {}x{}\n", stage.family_frames.len(), stage.width(), stage.height());

    let frames = stage.family_frames.len();
    println!(
        "  {:>5} {:<16} {:>9} {:>8} {:>7}  {}",
        "frame", "painted_by", "colours", "black%", "alpha0%", "dominant"
    );
    let mut rows: Vec<(usize, String, usize, f64, f64, [u8; 3])> = Vec::new();
    for index in 0..frames {
        stage.showing = index;
        let painted = stage.paint();
        let total = (painted.len() / 4).max(1);
        let mut seen: BTreeMap<[u8; 3], usize> = BTreeMap::new();
        let mut black = 0usize;
        let mut alpha_zero = 0usize;
        for pixel in painted.chunks_exact(4) {
            let key = [pixel[0], pixel[1], pixel[2]];
            *seen.entry(key).or_insert(0) += 1;
            if key == [0, 0, 0] {
                black += 1;
            }
            if pixel[3] == 0 {
                alpha_zero += 1;
            }
        }
        let dominant = seen
            .iter()
            .max_by_key(|(_, count)| **count)
            .map(|(colour, _)| *colour)
            .unwrap_or([0, 0, 0]);
        let black_percent = 100.0 * black as f64 / total as f64;
        let alpha_percent = 100.0 * alpha_zero as f64 / total as f64;
        // Print a sample rather than 397 lines: the first frames, every 40th, and any black frame is caught by the
        // summary below so nothing is hidden by the sampling.
        if index < 4 || index % 40 == 0 {
            println!(
                "  {index:>5} {:<16} {:>9} {black_percent:>7.1}% {alpha_percent:>6.1}%  #{:02x}{:02x}{:02x}",
                stage.painted_by,
                seen.len(),
                dominant[0],
                dominant[1],
                dominant[2]
            );
        }
        rows.push((index, stage.painted_by.to_string(), seen.len(), black_percent, alpha_percent, dominant));
    }

    let black_frames = rows.iter().filter(|row| row.3 > 50.0).count();
    let alpha_frames = rows.iter().filter(|row| row.4 > 50.0).count();
    println!();
    println!("  frames over 50% black         {black_frames} of {frames}");
    println!("  frames over 50% alpha-zero    {alpha_frames} of {frames}");
    let first_black = rows.iter().find(|row| row.3 > 50.0).map(|row| row.0);
    match first_black {
        Some(index) => println!("  the first mostly-black frame  {index}"),
        None => println!("  no frame is mostly black, so the stage never paints one"),
    }

    // The receipt.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.frame-scan/1\",\n");
    json.push_str(&format!("  \"file\": \"{want}\",\n  \"frames\": {frames},\n"));
    json.push_str(&format!("  \"mostly_black_frames\": {black_frames},\n"));
    json.push_str(&format!("  \"alpha_zero_frames\": {alpha_frames},\n"));
    json.push_str("  \"rows\": [\n");
    let body: Vec<String> = rows
        .iter()
        .map(|row| {
            format!(
                "    {{\"frame\": {}, \"painted_by\": {:?}, \"colours\": {}, \"black_percent\": {:.2}, \
                 \"alpha_zero_percent\": {:.2}, \"dominant\": \"#{:02x}{:02x}{:02x}\"}}",
                row.0, row.1, row.2, row.3, row.4, row.5[0], row.5[1], row.5[2]
            )
        })
        .collect();
    json.push_str(&body.join(",\n"));
    json.push_str("\n  ]\n}\n");
    match std::fs::write(out, &json) {
        Ok(()) => println!("  receipt written to {out} ({} bytes)", json.len()),
        Err(error) => println!("  REFUSED receipt-unwritable: {error}"),
    }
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
