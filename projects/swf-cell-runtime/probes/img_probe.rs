//! Probe: are the pictures this renderer holds the pictures the file states?
//!
//! `695f50aa881e7e903d32300a4d5526d3.swf` draws **horizontal bands across the screen**, and the cause is now narrow enough
//! to name: the file's fills reference three bitmap characters, and two of them decode to **degenerate** sizes —
//!
//!     1 x 107
//!     137 x 1
//!
//! A one-pixel-wide strip stretched across a shape is a set of vertical bands; a one-pixel-tall strip stretched across a
//! shape is a set of horizontal bands. So either those sizes are what the file states (and the renderer must TILE rather
//! than stretch, because a fill pattern repeats by its matrix), or this decoder is producing the wrong size for a real
//! picture and the bands are a decode fault.
//!
//! Those are different fixes and the difference is the whole unit, so this probe prints what is actually held: each
//! bitmap's id, stated size, format how it was read, and how many distinct colours its texels carry. A strip that really
//! is one colour per texel and one texel wide is a fill pattern; a strip that holds a row of a real photograph is a
//! decoder that lost the rest of it.
//!
//! ## Why every bitmap and not just the three
//!
//! The office rule is that a sweep reads everything. Reporting only the ids a previous probe happened to name would be a
//! hand-picked subset, and the corpus has 341 image characters across it — some of which may be degenerate in the same
//! way.

use std::collections::BTreeMap;
use std::path::Path;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("695f50aa881e7e903d32300a4d5526d3.swf");

    println!("what pictures this renderer holds, and whether a strip is a pattern or a lost picture\n");

    let Some(path) = find(Path::new(folder), want) else {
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

    println!("  {want}");
    println!("  {} image character(s) held\n", movie.images.len());
    println!(
        "  {:>6} {:>6} {:>6} {:>8} {:>9} {:>10}  {}",
        "id", "width", "height", "texels", "colours", "format", "shape"
    );

    let mut degenerate = 0usize;
    let mut strips = Vec::new();
    for (id, image) in movie.images.iter() {
        let mut seen: BTreeMap<[u8; 3], usize> = BTreeMap::new();
        for pixel in &image.pixels {
            *seen.entry([pixel[0], pixel[1], pixel[2]]).or_insert(0) += 1;
        }
        let shape = if image.width <= 1 && image.height <= 1 {
            "single texel"
        } else if image.width <= 1 || image.height <= 1 {
            degenerate += 1;
            strips.push((*id, image.width, image.height, seen.len()));
            "STRIP"
        } else {
            "picture"
        };
        println!(
            "  {id:>6} {:>6} {:>6} {:>8} {:>9} {:>10}  {shape}",
            image.width,
            image.height,
            image.pixels.len(),
            seen.len(),
            image.colormap
        );
    }

    println!();
    if degenerate == 0 {
        println!("  no strip: every bitmap this file holds is at least 2x2, so a band cannot come from one.");
    } else {
        println!("  {degenerate} strip(s), which is what a stretched fill becomes:");
        for (id, width, height, colours) in &strips {
            let verdict = if *colours <= 2 {
                "one or two colours: this is a FILL PATTERN, and the renderer must TILE it, not stretch it"
            } else {
                "many colours: a real picture in a one-pixel line, which suggests a decode that lost a dimension"
            };
            println!("    id {id}: {width} x {height}, {colours} colour(s) -- {verdict}");
        }
    }

    // What the fill matrices say, since a pattern is tiled by its matrix and a stretched strip has no repetition.
    let mut matrices = 0usize;
    let mut identity = 0usize;
    for shape in movie.shapes.values() {
        for fill in &shape.fills {
            if let Some((_bitmap, matrix)) = fill.fill_bitmap {
                matrices += 1;
                if matrix.a.abs() < 1.0e-4 && matrix.d.abs() < 1.0e-4 {
                    identity += 1;
                }
            }
        }
    }
    println!();
    println!("  bitmap fills carrying a matrix   {matrices}");
    println!("  of those with a ~zero scale      {identity}   (a zero scale means the matrix states no repetition)");
}

fn find(directory: &Path, want: &str) -> Option<std::path::PathBuf> {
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
