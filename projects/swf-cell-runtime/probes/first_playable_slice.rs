//! Probe: every `.swf` this project ships, through the live stage, in one ticketed run.
//!
//! Playability is the goal, so the instrument runs the whole folder rather than a chosen file: `input/*.swf`,
//! sorted, each opened by the renderer's own reader and driven through the same `stage_live::Stage` the devkit
//! window holds. A file that runs out of its own records is finished; a file whose sprite or record stops it is
//! reported with the stage's own status line, and a file that paints nothing is refused **as a file**, not
//! silently counted as a pass. The run exits 0 when at least one file painted a real frame.
//!
//! Arguments: `<folder> [frames]`; the folder defaults to `input`, the frame cap to 60.

use std::path::PathBuf;
use std::time::Instant;

use swf_cell_runtime::stage_live::Stage;

fn non_blank(pixels: &[u8], background: [u8; 4]) -> usize {
    let mut differing = 0usize;
    let mut at = 0usize;
    while at + 3 < pixels.len() {
        if pixels[at] != background[0]
            || pixels[at + 1] != background[1]
            || pixels[at + 2] != background[2]
        {
            differing += 1;
        }
        at += 4;
    }
    differing
}

/// Play one file; returns `(row, painted, non_blank_pixels)`.
fn play(path: &PathBuf, cap: usize) -> (String, bool, usize) {
    let name = path
        .file_name()
        .map(|name| name.to_string_lossy().to_string())
        .unwrap_or_else(|| path.display().to_string());
    let bytes = match std::fs::read(path) {
        Ok(bytes) => bytes,
        Err(error) => {
            return (format!("{name:48} refused file-unreadable: {error}"), false, 0);
        }
    };
    let movie = match swf_cell_runtime::swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            return (format!("{name:48} refused open-refused: {refusal:?}"), false, 0);
        }
    };
    let mut stage = match Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            return (format!("{name:48} refused stage-refused: {refusal}"), false, 0);
        }
    };

    let background = movie.background;
    let started = Instant::now();
    let mut painted = 0usize;
    let mut blank = 0usize;
    let mut non_blank_total = 0usize;
    let mut digests: Vec<String> = Vec::new();
    loop {
        let pixels = stage.paint();
        let differing = non_blank(&pixels, [background[0], background[1], background[2], background[3]]);
        if differing == 0 {
            blank += 1;
        }
        non_blank_total += differing;
        let digest = swf_cell_runtime::sha256::receipt_bytes(&pixels);
        if !digests.iter().any(|known| known == &digest) {
            digests.push(digest);
        }
        painted += 1;
        if painted >= cap || painted >= movie.frames.len() {
            break;
        }
        if !stage.advance() {
            break;
        }
    }
    let seconds = started.elapsed().as_secs_f64();
    let (width, height) = movie.header.rect.pixels();
    let outcome = if non_blank_total > 0 {
        "painted".to_string()
    } else if painted >= movie.frames.len() && blank == painted && movie.frames.len() <= 1 {
        format!("no picture yet: {}", stage.status())
    } else {
        format!("no picture yet: {}", stage.status())
    };
    let row = format!(
        "{name:48} {:4} v{:<2} {width}x{height} {:>3} fps  staged {:3}  painted {:3}  {:.3} s  {:6.2} ms/frame  digests {:2}  non-blank {:7} px  blank {:3}  {outcome}",
        movie.header.compression.name(),
        movie.header.version,
        movie.header.frame_rate,
        movie.frames.len(),
        painted,
        seconds,
        seconds * 1000.0 / painted.max(1) as f64,
        digests.len(),
        non_blank_total,
        blank,
    );
    (row, non_blank_total > 0, non_blank_total)
}

pub fn run(args: Vec<String>) -> i32 {
    let folder = args.first().cloned().unwrap_or_else(|| "input".to_string());
    let cap: usize = args
        .get(1)
        .and_then(|count| count.parse().ok())
        .unwrap_or(60);

    let mut files: Vec<PathBuf> = match std::fs::read_dir(&folder) {
        Ok(entries) => entries
            .filter_map(|entry| entry.ok().map(|entry| entry.path()))
            .filter(|path| path.extension().map(|ext| ext == "swf").unwrap_or(false))
            .collect(),
        Err(error) => {
            println!("refused folder-unreadable: {folder}: {error}");
            return 2;
        }
    };
    files.sort();
    println!("sweep {folder}: {} file(s), cap {cap} frame(s) each", files.len());

    let started = Instant::now();
    let mut painting = 0usize;
    let mut pixels = 0usize;
    let mut rows: Vec<String> = Vec::new();
    let mut not_painting: Vec<String> = Vec::new();
    for path in &files {
        let (row, painted, differing) = play(path, cap);
        rows.push(row.clone());
        if painted {
            painting += 1;
        } else {
            not_painting.push(row);
        }
        pixels += differing;
    }
    let seconds = started.elapsed().as_secs_f64();
    println!(
        "\n{painting} of {} file(s) paint  non-blank pixels {pixels}  elapsed {seconds:.3} s  build {}",
        files.len(),
        env!("SWF_BUILD_ID")
    );
    // The stream's receipt is capped at 4000 bytes, so the receipt carries the summary, every file
    // that does not paint, and the two files named in the request; the full table is the report.
    for row in &not_painting {
        println!("{row}");
    }
    for row in rows.iter().filter(|row| row.contains("swf1.swf") || row.contains("swf2.swf")) {
        println!("{row}");
    }
    // The stream's receipt is capped at 4000 bytes, so the table is also written beside the folder
    // and read back through the kit: the probe's output is not the only place it lives.
    let report = format!("{folder}/../reports/sweep-last.txt");
    let mut table = format!("{painting} of {} file(s) paint, non-blank pixels {pixels}, elapsed {seconds:.3} s, build {}\n", files.len(), env!("SWF_BUILD_ID"));
    for row in &rows {
        table.push_str(row);
        table.push('\n');
    }
    match std::fs::write(&report, &table) {
        Ok(()) => println!("wrote {report} ({} rows, {} bytes)", rows.len(), table.len()),
        Err(error) => println!("refused report-unwritable: {report}: {error}"),
    }
    if files.is_empty() {
        println!("refused folder-empty: no .swf in {folder}");
        return 1;
    }
    if painting == 0 {
        println!("refused sweep-blank: no file painted a frame");
        return 1;
    }
    0
}
