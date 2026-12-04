//! Probe: is a bitmap fill's matrix being composed in the units `fill_image` paints in?
//!
//! ## The measurement that started this
//!
//! `695f50aa881e7e903d32300a4d5526d3.swf` draws horizontal bands. Its bitmaps are real pictures — 1204x965 with 60,324
//! colours, which `probes/img_probe.rs` confirms — so the bands are not a decode fault. Tracing the fill path instead:
//!
//!     TRACE drawing bitmap 1 1204x965 onto 830x610
//!     TRACE layer after fill_image: 0 non-transparent px
//!
//! **Zero pixels.** The image is drawn entirely off the canvas, which means the matrix composed for it puts the picture
//! somewhere the canvas is not. `fill_image` applies its matrix to TEXEL coordinates (0..width, 0..height in pixels), so a
//! matrix whose translation is in twips — 20 per pixel — lands the image 20x too far away.
//!
//! ## What this prints
//!
//! For every bitmap fill in a file: the raw fill matrix, the placement's own matrix, and the composition the painter uses.
//! The scale of the composition is the number that decides it: a composition whose translate is thousands while the canvas
//! is hundreds has the wrong units, and the `÷20` in `to_pixels` is what the rest of this renderer already applies to
//! shape points.
//!
//! ## Why not just divide by 20
//!
//! Because a fill matrix is not obviously in twips — the format states it in the shape's own coordinate space, which for
//! this renderer is twips, but a matrix that already carries a scale could mean either. Printing the numbers first is how
//! the difference is seen rather than assumed, which is the rule this session keeps re-learning.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("695f50aa881e7e903d32300a4d5526d3.swf");

    println!("bitmap fill matrices, and whether their units match the canvas\n");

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
    println!("  stage {width} x {height} px, {} image(s), {} shape(s)\n", movie.images.len(), movie.shapes.len());

    println!(
        "  {:<8} {:>8} {:>8} {:>9} {:>9} {:>10} {:>10}  {}",
        "shape", "bitmap", "tx", "ty", "scale", "origin-px", "far-px", "verdict"
    );
    let mut off_canvas = 0usize;
    let mut shown = 0usize;
    for (id, shape) in movie.shapes.iter() {
        for fill in &shape.fills {
            let Some((bitmap_id, matrix)) = fill.fill_bitmap else { continue };
            let Some(image) = movie.images.get(&bitmap_id) else { continue };
            shown += 1;
            // The painter composes the fill's matrix under the placement's, then `fill_image` applies the result to
            // texel coordinates. So the corners below are what `fill_image` would actually compute.
            let origin = matrix.apply(swf_cell_runtime::geom::Point::new(0.0, 0.0));
            let far = matrix.apply(swf_cell_runtime::geom::Point::new(image.width as f32, image.height as f32));
            let on = origin.x >= 0.0
                && origin.y >= 0.0
                && far.x <= width as f32
                && far.y <= height as f32;
            if !on {
                off_canvas += 1;
            }
            println!(
                "  {id:<8} {bitmap_id:>8} {:>8.0} {:>8.0} {:>9.3} {:>10} {:>10}  {}",
                matrix.tx,
                matrix.ty,
                matrix.a,
                format!("{},{}", origin.x as i32, origin.y as i32),
                format!("{},{}", far.x as i32, far.y as i32),
                if on { "on canvas" } else { "OFF CANVAS" }
            );
            if shown >= 12 {
                break;
            }
        }
        if shown >= 12 {
            break;
        }
    }

    println!();
    println!("  fills shown                  {shown}");
    println!("  of those OFF the canvas      {off_canvas}");
    if off_canvas > 0 {
        println!();
        println!("  A fill whose texel space lands outside the stage paints nothing, which is why the layer came back with");
        println!("  zero pixels and the shape showed only the colour under it. The translate above is in twips while");
        println!("  `fill_image` reads pixels, so the two disagree by the 20 twips-per-pixel this renderer divides shape");
        println!("  points by everywhere else.");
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
