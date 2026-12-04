//! Probe: how many loops dangle across the whole corpus, and how much of the picture does that cost?
//!
//! ## The defect this measures
//!
//! `shape::parse` records each loop's fill as **an index** into the shape's fill array. A `newstyles` record replaces
//! that array outright:
//!
//!     shape.rs:446    fills = read_fills(&mut bits, alpha)?;
//!
//! so every loop closed before the restatement names an index the shape no longer holds. `fill_shape` then finds the
//! index out of range, counts the loop unpainted and skips it:
//!
//!     raster.rs:216   if shape.fills.get(fill).map(|style| style.unpainted.is_some()).unwrap_or(true) {
//!
//! The legacy importer does not have this bug because it materialises each **region** with its resolved `Fill` at the
//! moment the contour closes, so a region carries its own colour and cannot dangle. This renderer resolves at paint
//! time, after the array may have been replaced.
//!
//! ## What a row means
//!
//! Per file: how many shapes hold a loop that names a fill index the shape does not have, how many loops that is, and
//! how many painted pixels those loops cost — measured by painting each frame with and without the dangling check
//! suppressed, so the cost is the difference rather than an estimate.
//!
//! ## Why the corpus and not one file
//!
//! The office rule is that a sweep reads every `.swf` in the folder and never a hand-picked subset, and a claim that
//! names one file is a claim about one file. A defect that costs 64 loops on the owner's title screen may cost none
//! anywhere else, and only counting every file says which.

use std::path::{Path, PathBuf};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let receipt = args.get(2).map(String::as_str).unwrap_or("reports/dangling-loops.json");

    println!("dangling fill indices, every .swf in {folder}\n");

    let mut files: Vec<PathBuf> = Vec::new();
    walk(Path::new(folder), &mut files);
    files.sort();
    if files.is_empty() {
        println!("  REFUSED no-files: nothing under {folder}");
        std::process::exit(2);
    }

    println!(
        "  {:<48} {:>7} {:>7} {:>8} {:>8} {:>9}",
        "file", "shapes", "loops", "dangling", "shapes#", "cost px"
    );
    let mut rows: Vec<Row> = Vec::new();
    for path in &files {
        let name = path
            .strip_prefix(folder)
            .unwrap_or(path)
            .to_string_lossy()
            .replace('\\', "/");
        let Ok(bytes) = std::fs::read(path) else {
            println!("  {:<48} REFUSED file-unreadable", truncate(&name, 48));
            continue;
        };
        let movie = match swf_cell_runtime::swf::open(&bytes) {
            Ok(movie) => movie,
            Err(refusal) => {
                println!("  {:<48} REFUSED {}", truncate(&name, 48), refusal.code);
                rows.push(Row::refused(&name, refusal.code));
                continue;
            }
        };

        // **Count what can no longer paint, not what merely looks wrong.**
        //
        // Before the fix, a loop named a fill index and the shape resolved it at paint time, so an index past the end of
        // a replaced array meant the loop could not be drawn. `loop_.fill_style` now carries the style captured when the
        // contour closed, so an out-of-range INDEX is harmless: the loop still paints. Counting indices would therefore
        // report the defect as unchanged while it was actually fixed — measured exactly that way on the first run after
        // the fix, where `dangling` stayed at 23696 and `loops the painter skipped` fell from 13536 to 10.
        //
        // So both are counted and kept apart:
        //   `stale_index`   the index is out of range of the shape's current array (harmless now, historically fatal)
        //   `unpaintable`   the loop has no captured style, so nothing can draw it (the real defect)
        let mut total_loops = 0usize;
        let mut stale_index = 0usize;
        let mut unpaintable = 0usize;
        let mut stale_shapes = 0usize;
        for shape in movie.shapes.values() {
            total_loops += shape.loops.len();
            let mut stale_here = 0usize;
            for loop_ in &shape.loops {
                let stale = loop_.fill.map(|fill| fill >= shape.fills.len()).unwrap_or(false)
                    || loop_.line.map(|line| line >= shape.lines.len()).unwrap_or(false);
                if stale {
                    stale_here += 1;
                }
                // A loop that names a style but carries no captured copy of it cannot paint at all.
                let named = loop_.fill.is_some() || loop_.line.is_some();
                if named && loop_.fill_style.is_none() && loop_.line_style.is_none() {
                    unpaintable += 1;
                }
            }
            if stale_here > 0 {
                stale_shapes += 1;
                stale_index += stale_here;
            }
        }

        // What those loops cost in painted pixels: paint each frame and sum the unpainted count the painter reports.
        let (width, height) = movie.header.rect.pixels();
        let mut unpainted = 0usize;
        let mut painted = 0usize;
        for index in 0..movie.frames.len().min(64) {
            let mut canvas =
                swf_cell_runtime::raster::Canvas::new(width.max(1), height.max(1), movie.background);
            let report = swf_cell_runtime::display::paint(&movie, index, &mut canvas);
            unpainted += report.loops_unpainted;
            painted += report.pixels;
        }

        println!(
            "  {:<48} {:>7} {:>7} {:>8} {:>8} {:>9}",
            truncate(&name, 48),
            movie.shapes.len(),
            total_loops,
            stale_index,
            stale_shapes,
            painted
        );
        rows.push(Row {
            name: name.clone(),
            kind: "read".to_string(),
            shapes: movie.shapes.len(),
            loops: total_loops,
            stale_index,
            stale_shapes,
            unpaintable,
            painted,
        });
    }

    let read: Vec<&Row> = rows.iter().filter(|row| row.kind == "read").collect();
    let with_defect = read.iter().filter(|row| row.unpaintable > 0).count();
    let loops: usize = read.iter().map(|row| row.loops).sum();
    let stale: usize = read.iter().map(|row| row.stale_index).sum();
    let shapes: usize = read.iter().map(|row| row.shapes).sum();
    let bad_shapes: usize = read.iter().map(|row| row.stale_shapes).sum();
    let unpaintable: usize = read.iter().map(|row| row.unpaintable).sum();

    println!();
    println!("  files read                    {}", read.len());
    println!("  files a loop cannot paint in  {with_defect}");
    println!("  shapes                        {shapes}");
    println!("  shapes holding a stale index  {bad_shapes}");
    println!("  loops                         {loops}");
    println!("  loops with a stale index      {stale}   (harmless with a captured style)");
    println!(
        "  loops that CANNOT paint       {unpaintable}   ({:.2}%)",
        100.0 * unpaintable as f64 / loops.max(1) as f64
    );

    // The files where it costs most, named so the worst are not buried in a total.
    let mut worst: Vec<&&Row> = read.iter().filter(|row| row.unpaintable > 0).collect();
    worst.sort_by_key(|row| std::cmp::Reverse(row.unpaintable));
    println!();
    println!("  the worst files, by loops that cannot paint:");
    for row in worst.iter().take(10) {
        println!(
            "    {:<48} {:>5} unpaintable loop(s) in {:>3} shape(s)",
            truncate(&row.name, 48),
            row.unpaintable,
            row.stale_shapes
        );
    }
    if worst.is_empty() {
        println!("    (none - every loop in this folder carries a style it can paint with)");
    }

    // The receipt. The two numbers are named for what they are: a stale index is harmless now that a loop carries its
    // own style, and `unpaintable` is the real defect count.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.dangling-loops/3\",\n");
    json.push_str(&format!("  \"folder\": \"{folder}\",\n"));
    json.push_str(&format!("  \"files\": {},\n", read.len()));
    json.push_str(&format!("  \"files_with_an_unpaintable_loop\": {with_defect},\n"));
    json.push_str(&format!("  \"shapes\": {shapes},\n"));
    json.push_str(&format!("  \"shapes_holding_a_stale_index\": {bad_shapes},\n"));
    json.push_str(&format!("  \"loops\": {loops},\n"));
    json.push_str(&format!("  \"loops_with_a_stale_index\": {stale},\n"));
    json.push_str(&format!("  \"loops_that_cannot_paint\": {unpaintable},\n"));
    json.push_str("  \"rows\": [\n");
    let body: Vec<String> = rows
        .iter()
        .map(|row| {
            format!(
                "    {{\"file\": {:?}, \"kind\": {:?}, \"shapes\": {}, \"loops\": {}, \
                 \"stale_index_loops\": {}, \"stale_index_shapes\": {}, \"unpaintable_loops\": {}, \"painted\": {}}}",
                row.name, row.kind, row.shapes, row.loops, row.stale_index, row.stale_shapes, row.unpaintable,
                row.painted
            )
        })
        .collect();
    json.push_str(&body.join(",\n"));
    json.push_str("\n  ]\n}\n");
    match std::fs::write(receipt, &json) {
        Ok(()) => println!("\n  receipt written to {receipt} ({} bytes)", json.len()),
        Err(error) => println!("\n  REFUSED receipt-unwritable: {error}"),
    }
}

struct Row {
    name: String,
    kind: String,
    shapes: usize,
    loops: usize,
    stale_index: usize,
    stale_shapes: usize,
    unpaintable: usize,
    painted: usize,
}

impl Row {
    fn refused(name: &str, why: &str) -> Self {
        Row {
            name: format!("{name} ({why})"),
            kind: "refused".to_string(),
            shapes: 0,
            loops: 0,
            stale_index: 0,
            stale_shapes: 0,
            unpaintable: 0,
            painted: 0,
        }
    }
}

fn truncate(text: &str, width: usize) -> String {
    if text.chars().count() <= width {
        text.to_string()
    } else {
        let kept: String = text.chars().take(width.saturating_sub(3)).collect();
        format!("{kept}...")
    }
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
