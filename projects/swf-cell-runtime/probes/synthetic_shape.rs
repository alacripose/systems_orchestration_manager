//! Probe: what does the SYNTHETIC movie's shape actually parse to, and why does the paint report zero pixels?
//!
//! `raster::tests::the_synthetic_movie_paints_its_fill_and_keeps_its_hole` reports
//! `PaintReport { placements: 1, shapes_painted: 1, loops_painted: 1, loops_unpainted: 0, pixels: 0 }` — the painter
//! says it painted a loop and then no pixel changed. Two readings are possible and they need different fixes:
//!
//!   1. the shape's fill is now a BITMAP fill naming a character the movie does not hold, so the branch reports
//!      `bitmap_fills_missing` and skips — but the report shows `bitmap_fills_missing: 0`, so this is not it;
//!   2. the loop's points are degenerate after transform, so `spans` finds no coverage and paints nothing.
//!
//! The report already rules out (1) by its own counter. So this probe prints the shape's fills and its loop's points,
//! which is what decides (2) without guessing.
//!
//! ## Why the synthetic movie matters at all
//!
//! It is the one movie whose bytes this repository controls, so it is the only fixture that can prove the reader and the
//! writer agree. When they disagree, either could be wrong — and this session has now had a real file show the reader
//! was wrong about `nbits`, which means the WRITER was wrong too and had been hiding it.

fn main() {
    println!("the synthetic movie's shape, and whether its loop can paint\n");

    let bytes = swf_cell_runtime::synthetic::playable();
    println!("  synthetic movie {} byte(s)", bytes.len());
    let movie = match swf_cell_runtime::swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused: {refusal:?}");
            std::process::exit(2);
        }
    };

    println!("  shapes {}  images {}  frames {}", movie.shapes.len(), movie.images.len(), movie.frames.len());
    println!();
    for (id, shape) in movie.shapes.iter() {
        println!("  shape {id}: {} fill(s), {} loop(s)", shape.fills.len(), shape.loops.len());
        for (index, style) in shape.fills.iter().enumerate() {
            println!(
                "    fill {index}: rgba {:?} unpainted {:?} bitmap {:?}",
                style.rgba,
                style.unpainted,
                style.fill_bitmap.map(|(bitmap, _)| bitmap)
            );
        }
        for (index, loop_) in shape.loops.iter().enumerate() {
            println!("    loop {index}: fill {:?} line {:?} {} point(s)", loop_.fill, loop_.line, loop_.points.len());
            for point in loop_.points.iter().take(8) {
                println!("      ({:.1}, {:.1}) twips", point.x, point.y);
            }
        }
        println!("    unpainted reasons {:?}", shape.unpainted);
    }

    println!();
    println!("  the first frame's placements:");
    for (index, frame) in movie.frames.iter().enumerate().take(2) {
        println!("    frame {index}: {} placement(s)", frame.placements.len());
        for (depth, placement) in frame.placements.iter() {
            println!("      depth {depth} -> {:?}", placement.character);
        }
    }

    // Now paint it and read the report, so the numbers above and the pixels are side by side.
    println!();
    let (width, height) = movie.header.rect.pixels();
    println!("  canvas {width}x{height}");
    let mut canvas = swf_cell_runtime::raster::Canvas::new(width.max(1), height.max(1), [0, 0, 0, 255]);
    let report = swf_cell_runtime::display::paint(&movie, 0, &mut canvas);
    println!("  PaintReport {report:?}");
    let painted = canvas.non_background([0, 0, 0, 255]);
    println!("  non-background pixels {painted}");

    println!();
    if painted == 0 {
        println!("  REFUSED nothing-painted: the report counts a painted loop and the canvas is untouched. Either the");
        println!("  loop's transformed points are degenerate or the fill is skipped in the paint path; the rows above say");
        println!("  which, because a degenerate loop has duplicate or collinear points and a skipped fill has a reason.");
    } else {
        println!("  reading: the synthetic movie paints {painted} pixel(s) and the fixture's disagreement is not in the");
        println!("  paint path.");
    }
}
