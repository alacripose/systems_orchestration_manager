//! Probe: is the movie's own stage rectangle honoured, or is its ORIGIN being dropped?
//!
//! ## The measurement that points here
//!
//! Ruffle 0.8.0 and this renderer were captured on the same file, cropped to the same 328-row stage, and their content
//! measured in eight horizontal bands. Ruffle is stable across four moments (`0 2 13 26 22 33 29 26%`), so this is not a
//! frame mismatch:
//!
//!     band:    1   2   3   4   5   6   7   8
//!     Ruffle   0   2  13  26  22  33  29  26%
//!     mine     0   4  28  28  16  20  22  16%
//!
//! Mine draws **more** than Ruffle in bands 3-4 and **less** in bands 6-8. Content that is present but sits higher than
//! it should is a translation, not a lost fill: nothing is missing, everything is displaced upward. That is the owner's
//! "the elements of the character are scattered", and it is a single offset rather than many small faults.
//!
//! ## The candidate this tests
//!
//! A SWF's `RECT` is not always at the origin — `FrameSize` states xMin, xMax, yMin, yMax in twips and a movie may start
//! at a negative or non-zero offset. If `pixels()` returns only the WIDTH and HEIGHT and the painter places content from
//! the rect's own origin rather than translating it to (0,0), every element moves by that origin.
//!
//! This probe prints the rect's four corners, the size, and the offset, so the number is in the record either way.
//! A zero origin means this is not the cause and the search continues; a non-zero one, with content displaced by exactly
//! that amount, names the fix.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("44a5c0896c8c1bc31fd437395e39aa76.swf");

    println!("the movie's own stage rectangle, and whether its origin is zero\n");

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
    let rect = movie.header.rect;
    let (width, height) = rect.pixels();
    println!("  {want}");
    println!("  FrameSize in twips   xmin {}  xmax {}  ymin {}  ymax {}", rect.xmin, rect.xmax, rect.ymin, rect.ymax);
    println!("  size in pixels       {width} x {height}");
    println!("  origin in pixels     ({}, {})", rect.xmin / 20.0, rect.ymin / 20.0);
    println!("  background           {:?}", movie.background);
    println!();

    let origin_x = rect.xmin / 20.0;
    let origin_y = rect.ymin / 20.0;
    if origin_x.abs() < 0.5 && origin_y.abs() < 0.5 {
        println!("  The origin IS zero, so a dropped origin cannot explain a displaced picture in this file.");
    } else {
        println!(
            "  **The origin is ({origin_x:.0}, {origin_y:.0}) pixels, not zero.** A painter that places content from the"
        );
        println!("  rect's own coordinates while drawing into a canvas that starts at (0,0) shifts every element by that");
        println!("  amount. Ruffle subtracts it (`ruffle` subtracts the shape bounds offset when it builds the mesh), which");
        println!("  is why its picture sits where the file puts it.");
    }

    // And what the first frame's placements say, so the offset can be compared against real geometry.
    if let Some(frame) = movie.frames.first() {
        let mut min_x = f32::INFINITY;
        let mut min_y = f32::INFINITY;
        let mut max_x = f32::NEG_INFINITY;
        let mut max_y = f32::NEG_INFINITY;
        for placement in frame.placements.values() {
            let matrix = placement.matrix;
            // The placement's own translation, in pixels, is the cheapest signal of where content lands.
            let point = swf_cell_runtime::raster::to_pixels(swf_cell_runtime::geom::Point::new(matrix.tx, matrix.ty));
            min_x = min_x.min(point.x);
            min_y = min_y.min(point.y);
            max_x = max_x.max(point.x);
            max_y = max_y.max(point.y);
        }
        if min_x.is_finite() {
            println!();
            println!("  frame 0 placements land between ({min_x:.0},{min_y:.0}) and ({max_x:.0},{max_y:.0}) px");
            let stage_bottom = height as f32;
            if min_y >= 0.0 && max_y <= stage_bottom {
                println!("  ... all inside the {width} x {height} stage, so the placement TRANSLATIONS are fine.");
                println!("  The displacement is therefore in how a shape's own points are mapped, not in where it is placed:");
                println!("  a shape's bounds may carry their own offset, the way Ruffle's `DistilledShape` does.");
            } else {
                println!("  ... and some land OUTSIDE the stage, which is the thing to chase first.");
            }
        }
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
