//! Probe: what is the window MISSING on a file that clearly has content?
//!
//! The owner's observation, verbatim:
//!
//! > *"in the sweep i saw frames with real content but mostly msising stuff"*
//!
//! That is a different question from "does the file draw at all". `probes/window_verdicts.rs` answers the second one —
//! a capture is a picture or it is chrome. This answers the first: for each frame, how much of what the display list
//! places does the painter actually produce, and where does the rest go?
//!
//! ## The categories, and why each one is a separate row
//!
//! `PaintReport` already names them, and a count of "missing" that merges them cannot be acted on:
//!
//!   * `characters_missing`    the id resolved to nothing the painter could draw
//!   * `placeholders`          the id is not defined at all; named and counted, nothing drawn
//!   * `bitmap_fills_missing`  a fill names a bitmap the movie does not hold
//!   * `loops_unpainted`       a loop whose fill or line style could not be resolved
//!   * `recursion_refused`     a sprite chain deeper than the walk allows
//!   * `shapes_painted`        the ones that worked
//!
//! ## The other half: what the family path produces
//!
//! `swf-import`'s `emit::lower` states its own accounting in `summary()` — placements, lowered-into-cells, outside the
//! stage, without measured bounds, unreadable records, read with a tail ignored, stated absent, masks not drawn,
//! invisible not drawn. Reporting both, side by side, is the honest way to say whether "mostly missing" is this
//! renderer's fault or the file's own state.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0f7f17b06a21fbe58148c329972b3a45.swf");

    println!("what a frame is missing, by name\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf_cell_runtime::swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused: {refusal:?}");
            std::process::exit(2);
        }
    };
    let (width, height) = movie.header.rect.pixels();
    println!("  {want}");
    println!("  {width}x{height}, {} frame(s), background {:?}", movie.frames.len(), movie.background);
    println!();

    println!("  this renderer's painter, per frame");
    println!(
        "  {:>5} {:>7} {:>7} {:>7} {:>8} {:>8} {:>7} {:>9} {:>8}",
        "frame", "placed", "painted", "loops", "unpaint", "missing", "holder", "mask-hid", "pixels"
    );
    let mut worst: Vec<(usize, usize, usize)> = Vec::new();
    let mut masked_total = 0usize;
    for index in 0..movie.frames.len() {
        let mut canvas = swf_cell_runtime::raster::Canvas::new(width.max(1), height.max(1), movie.background);
        let report = swf_cell_runtime::display::paint(&movie, index, &mut canvas);
        masked_total += report.masks_hidden;
        println!(
            "  {index:>5} {:>7} {:>7} {:>7} {:>8} {:>8} {:>7} {:>9} {:>8}",
            report.placements,
            report.shapes_painted,
            report.loops_painted,
            report.loops_unpainted,
            report.characters_missing,
            report.placeholders,
            report.masks_hidden,
            report.pixels
        );
        worst.push((index, report.placements, report.shapes_painted));
    }
    println!();
    println!("  placements a mask withheld, summed over every frame: {masked_total}");

    // The frame that drew the least of what it placed is the one worth naming.
    let worst_frame = worst
        .iter()
        .max_by_key(|(_, placed, painted)| placed.saturating_sub(*painted))
        .copied();
    if let Some((index, placed, painted)) = worst_frame {
        println!();
        println!("  frame {index} places {placed} and paints {painted}; that is the biggest gap in this file.");
    }

    // The family path's own accounting, so "missing" can be compared with what the crate says.
    print!("\n  the family path's own account, per frame\n");
    let header = match swf_import::read(&bytes) {
        Ok(header) => header,
        Err(refusal) => {
            println!("  REFUSED swf-import-refused: {refusal:?}");
            return;
        }
    };
    let tags = match swf_import::walk(&header) {
        Ok(tags) => tags,
        Err(refusal) => {
            println!("  REFUSED tag-walk-refused: {refusal:?}");
            return;
        }
    };
    let inventory = match swf_import::survey(&header, &tags) {
        Ok(inventory) => inventory,
        Err(refusal) => {
            println!("  REFUSED survey-refused: {refusal:?}");
            return;
        }
    };
    let timeline = match swf_import::placement::timeline(&tags, &header.body) {
        Ok(timeline) => timeline,
        Err(refusal) => {
            println!("  REFUSED timeline-refused: {refusal:?}");
            return;
        }
    };
    let (cols, rows) = swf_import::emit::grid(&header);
    for (index, state) in timeline.iter().enumerate() {
        let lowering = swf_import::emit::lower(&state.placements, &inventory, cols, rows, index);
        let block = match &lowering.native_block {
            Some(block) => {
                let mut seen = std::collections::BTreeSet::new();
                for pixel in &block.pixels {
                    seen.insert([pixel[0], pixel[1], pixel[2]]);
                }
                format!("{} colours {}x{}", seen.len(), block.width, block.height)
            }
            None => "no raster".to_string(),
        };
        println!("  frame {index:>2}: {}   |  {block}", lowering.summary());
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
