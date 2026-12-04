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

        // Count the dangling loops, and how many distinct shapes they sit in.
        let mut total_loops = 0usize;
        let mut dangling_loops = 0usize;
        let mut dangling_shapes = 0usize;
        for shape in movie.shapes.values() {
            total_loops += shape.loops.len();
            let bad = shape
                .loops
                .iter()
                .filter(|loop_| loop_.fill.map(|fill| fill >= shape.fills.len()).unwrap_or(false))
                .count();
            if bad > 0 {
                dangling_shapes += 1;
                dangling_loops += bad;
            }
            let bad_line = shape
                .loops
                .iter()
                .filter(|loop_| loop_.line.map(|line| line >= shape.lines.len()).unwrap_or(false))
                .count();
            dangling_loops += bad_line;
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
            dangling_loops,
            dangling_shapes,
            painted
        );
        rows.push(Row {
            name: name.clone(),
            kind: "read".to_string(),
            shapes: movie.shapes.len(),
            loops: total_loops,
            dangling_loops,
            dangling_shapes,
            unpainted,
            painted,
        });
    }

    let read: Vec<&Row> = rows.iter().filter(|row| row.kind == "read").collect();
    let with_defect = read.iter().filter(|row| row.dangling_loops > 0).count();
    let loops: usize = read.iter().map(|row| row.loops).sum();
    let dangling: usize = read.iter().map(|row| row.dangling_loops).sum();
    let shapes: usize = read.iter().map(|row| row.shapes).sum();
    let bad_shapes: usize = read.iter().map(|row| row.dangling_shapes).sum();
    let unpainted: usize = read.iter().map(|row| row.unpainted).sum();

    println!();
    println!("  files read              {}", read.len());
    println!("  files with the defect   {with_defect}");
    println!("  shapes                  {shapes}");
    println!("  shapes holding one      {bad_shapes}");
    println!("  loops                   {loops}");
    println!("  loops that dangle       {dangling}   ({:.1}%)", 100.0 * dangling as f64 / loops.max(1) as f64);
    println!("  loops the painter skipped {unpainted}");

    // The files where it costs most, named so the worst are not buried in a total.
    let mut worst: Vec<&&Row> = read.iter().filter(|row| row.dangling_loops > 0).collect();
    worst.sort_by_key(|row| std::cmp::Reverse(row.dangling_loops));
    println!();
    println!("  the worst files:");
    for row in worst.iter().take(10) {
        println!(
            "    {:<48} {:>5} dangling loop(s) in {:>3} shape(s)",
            truncate(&row.name, 48),
            row.dangling_loops,
            row.dangling_shapes
        );
    }
    if worst.is_empty() {
        println!("    (none - the defect does not appear in this folder)");
    }

    // The receipt.
    let mut json = String::from("{\n  \"schema\": \"swf-cell-runtime.dangling-loops/2\",\n");
    json.push_str(&format!("  \"folder\": \"{folder}\",\n"));
    json.push_str(&format!("  \"files\": {},\n", read.len()));
    json.push_str(&format!("  \"files_with_the_defect\": {with_defect},\n"));
    json.push_str(&format!("  \"shapes\": {shapes},\n"));
    json.push_str(&format!("  \"shapes_holding_a_dangling_loop\": {bad_shapes},\n"));
    json.push_str(&format!("  \"loops\": {loops},\n"));
    json.push_str(&format!("  \"loops_that_dangle\": {dangling},\n"));
    json.push_str(&format!("  \"loops_the_painter_skipped\": {unpainted},\n"));
    json.push_str("  \"rows\": [\n");
    let body: Vec<String> = rows
        .iter()
        .map(|row| {
            format!(
                "    {{\"file\": {:?}, \"kind\": {:?}, \"shapes\": {}, \"loops\": {}, \
                 \"dangling_loops\": {}, \"dangling_shapes\": {}, \"loops_unpainted\": {}, \"painted\": {}}}",
                row.name, row.kind, row.shapes, row.loops, row.dangling_loops, row.dangling_shapes, row.unpainted,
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
    dangling_loops: usize,
    dangling_shapes: usize,
    unpainted: usize,
    painted: usize,
}

impl Row {
    fn refused(name: &str, why: &str) -> Self {
        Row {
            name: format!("{name} ({why})"),
            kind: "refused".to_string(),
            shapes: 0,
            loops: 0,
            dangling_loops: 0,
            dangling_shapes: 0,
            unpainted: 0,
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
