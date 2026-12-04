//! Probe: what does a frame actually place, and which of those placements covered the whole stage in black?
//!
//! ## The measurement that points here
//!
//! `caf0a0f92f7ceb3e6d2ab4e2319370cd.swf` never reveals its picture: at frame 59 of 353 it is still a thin strip.
//! `probes/painter_only.rs` says the painter fills **351000 pixels — the whole 500x702 stage — on every frame**, and
//! `probes/frame_scan.rs` says **98.2% of that is black** while the movie's own background is white.
//!
//! So the frame is not under-filled; it is over-filled with black. Something paints the entire stage and everything else is
//! drawn under it. That is a z-order fault or a shape whose loops cover the stage, and the two look identical in a pixel
//! count.
//!
//! ## What this prints
//!
//! Per frame: each placement's depth, character, whether it is a mask, its matrix scale and translation in pixels, and the
//! **bounds of the shape's own loops in stage space**. A placement whose box is the whole stage is the one painting black.
//! Printing the box rather than a colour is what makes it visible, because the box is a fact about the geometry and the
//! colour is a fact about the style — and they need different fixes.
//!
//! ## Ordering matters and is printed
//!
//! `frame.placements` is a `BTreeMap` keyed by depth, so iteration is in depth order — which is the order `paint_frame`
//! draws in. A shape with a low depth draws FIRST and is covered by everything after it. That is correct for SWF, and it is
//! why a full-stage black shape at depth 1 hides everything at depth 2 and above.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("caf0a0f92f7ceb3e6d2ab4e2319370cd.swf");
    let frames: Vec<usize> = args
        .get(3)
        .map(|value| value.split(',').filter_map(|part| part.parse().ok()).collect())
        .unwrap_or_else(|| vec![0, 30, 59, 200]);

    println!("what each frame places, where it lands, and which box covers the stage\n");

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
    let (stage_w, stage_h) = movie.header.rect.pixels();
    let stage_area = f64::from(stage_w) * f64::from(stage_h);
    println!("  {want}");
    println!("  stage {stage_w} x {stage_h} = {stage_area:.0} px, background {:?}", movie.background);
    println!("  {} frame(s)\n", movie.frames.len());

    for index in frames {
        let Some(frame) = movie.frames.get(index) else {
            continue;
        };
        println!("  frame {index}: {} placement(s), drawn in depth order", frame.placements.len());
        println!(
            "    {:>6} {:>10} {:>7} {:>8} {:>8}  {}",
            "depth", "character", "mask?", "scale", "cover", "box in stage pixels"
        );
        for (depth, placement) in frame.placements.iter() {
            let character = match placement.character {
                swf_cell_runtime::display::Character::Shape(id) => format!("shape {id}"),
                swf_cell_runtime::display::Character::Sprite(id) => format!("sprite {id}"),
                swf_cell_runtime::display::Character::Image(id) => format!("image {id}"),
                swf_cell_runtime::display::Character::Unresolved(id) => format!("unresolved {id}"),
                swf_cell_runtime::display::Character::Mask(id) => format!("MASK {id}"),
            };
            // The box, from the character's own bounds through the placement matrix, in pixels.
            let mut box_text = "-".to_string();
            let mut cover = 0.0f64;
            let mut scale = placement.matrix.a;
            if let swf_cell_runtime::display::Character::Shape(id)
            | swf_cell_runtime::display::Character::Unresolved(id) = placement.character
            {
                if let Some(shape) = movie.shapes.get(&id) {
                    let corners = [
                        (shape.bounds.xmin, shape.bounds.ymin),
                        (shape.bounds.xmax, shape.bounds.ymin),
                        (shape.bounds.xmax, shape.bounds.ymax),
                        (shape.bounds.xmin, shape.bounds.ymax),
                    ];
                    let mut left = f32::INFINITY;
                    let mut top = f32::INFINITY;
                    let mut right = f32::NEG_INFINITY;
                    let mut bottom = f32::NEG_INFINITY;
                    for (x, y) in corners {
                        let point = swf_cell_runtime::raster::to_pixels(
                            placement.matrix.apply(swf_cell_runtime::geom::Point::new(x, y)),
                        );
                        left = left.min(point.x);
                        top = top.min(point.y);
                        right = right.max(point.x);
                        bottom = bottom.max(point.y);
                    }
                    box_text = format!("({left:.0},{top:.0})..({right:.0},{bottom:.0})");
                    let area = f64::from((right - left).max(0.0)) * f64::from((bottom - top).max(0.0));
                    cover = 100.0 * area / stage_area;
                    scale = placement.matrix.a;
                }
            }
            println!(
                "    {depth:>6} {character:>10} {:>7} {scale:>8.2} {cover:>7.1}%  {box_text}",
                if placement.clips.is_some() { "MASK" } else { "-" }
            );
        }
        println!();
    }

    println!("  A placement covering ~100% of the stage is the one hiding everything drawn after it. A frame whose only");
    println!("  large placement is a MASK is the case where the stencil, not the artwork, defines what is visible.");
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
