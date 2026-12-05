//! Probe: are the elements scattered because a placement matrix is being applied in the wrong space?
//!
//! ## What the owner sees, and what the comparison says
//!
//! *"the elements of the character are scattered, we need to make sure that we don't drop ruffle as a comparison"*
//!
//! Ruffle 0.8.0 draws the same file assembled. Measured with one instrument on both captures:
//!
//!     Ruffle   #cccccc 62.9%   #8a5f4a 5.4%   #c2937c ...   4234 colours
//!     mine     #cccccc 83.1%   #8a5f4a 6.1%   #c2937c ...   2586 colours
//!
//! **The palette matches and the coverage does not.** Mine leaves 20 more points of background, so the same coloured
//! pieces are drawn smaller or spread further apart. That is a geometry fault, not a colour or decode fault — which is the
//! same signature as the bitmap-fill matrix this session already fixed, one level up.
//!
//! ## What this measures
//!
//! Per frame, for every placement: the character id, the raw matrix, and **the box that matrix puts the character in**.
//! Then the union of those boxes against the stage. Three outcomes are distinguishable and they need different fixes:
//!
//!   * every box lands inside the stage and they overlap  -> the picture is assembled, so the fault is in painting
//!   * boxes are spread far apart with big gaps           -> a translate is being applied in the wrong units (twips vs px)
//!   * boxes are tiny relative to the stage               -> a scale is being applied in the wrong units
//!
//! The scatter percentage — how much of the stage's area the union of all boxes covers — is the number that separates
//! those, and it is the number Ruffle's own coverage says the answer should be near.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("44a5c0896c8c1bc31fd437395e39aa76.swf");

    println!("are the elements scattered, and is a matrix in the wrong units\n");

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
    println!("  stage {stage_w} x {stage_h} = {stage_area:.0} px, background {:?}\n", movie.background);

    // Look at a frame in the middle, where a scene is fully assembled rather than fading in.
    let frame_index = movie.frames.len() / 2;
    let Some(frame) = movie.frames.get(frame_index) else {
        println!("  REFUSED no-frames");
        std::process::exit(2);
    };
    println!("  frame {frame_index} of {}: {} placement(s)\n", movie.frames.len(), frame.placements.len());
    println!(
        "  {:>6} {:>8} {:>8} {:>8} {:>9}  {}",
        "depth", "char", "tx", "ty", "scale", "box in pixels"
    );

    let mut min_x = f32::INFINITY;
    let mut min_y = f32::INFINITY;
    let mut max_x = f32::NEG_INFINITY;
    let mut max_y = f32::NEG_INFINITY;
    let mut outside = 0usize;
    let mut shown = 0usize;
    for (depth, placement) in frame.placements.iter() {
        let Some(shape) = shape_for(&movie, &placement.character) else { continue };
        let matrix = placement.matrix;
        // The shape's own bounds are in twips; the placement maps them to stage space in twips; `to_pixels` then divides.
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
            let point = matrix.apply(swf_cell_runtime::geom::Point::new(x, y));
            let pixel = swf_cell_runtime::raster::to_pixels(point);
            left = left.min(pixel.x);
            top = top.min(pixel.y);
            right = right.max(pixel.x);
            bottom = bottom.max(pixel.y);
        }
        if left >= stage_w as f32 || top >= stage_h as f32 || right <= 0.0 || bottom <= 0.0 {
            outside += 1;
        }
        min_x = min_x.min(left);
        min_y = min_y.min(top);
        max_x = max_x.max(right);
        max_y = max_y.max(bottom);
        if shown < 14 {
            println!(
                "  {depth:>6} {:>8} {:>8.0} {:>8.0} {:>9.3}  ({left:.0},{top:.0})..({right:.0},{bottom:.0})",
                character_id(&placement.character),
                matrix.tx,
                matrix.ty,
                matrix.a,
            );
        }
        shown += 1;
    }

    println!();
    println!("  placements measured           {shown}");
    println!("  entirely outside the stage    {outside}");
    if shown == 0 {
        println!("  REFUSED nothing-measured");
        std::process::exit(2);
    }
    println!("  union of every box            ({min_x:.0},{min_y:.0})..({max_x:.0},{max_y:.0})");
    let union_w = (max_x - min_x).max(0.0);
    let union_h = (max_y - min_y).max(0.0);
    let union_area = f64::from(union_w) * f64::from(union_h);
    println!(
        "  union covers                  {:.0} x {:.0} = {union_area:.0} px ({:.1}% of the stage)",
        union_w,
        union_h,
        100.0 * union_area / stage_area
    );

    // The claim, stated only as far as the numbers support it.
    println!();
    if union_area > 1.5 * stage_area {
        println!("  **The boxes cover more than the stage by a wide margin.** A placement translate or scale is being applied");
        println!("  in twips where pixels are expected: the same fault already fixed for bitmap FILL matrices, one level up.");
    } else if outside * 2 > shown {
        println!("  **Most placements land off the stage.** Their content cannot appear where the file puts it.");
    } else if union_area < 0.4 * stage_area {
        println!("  **The boxes cover less than half the stage.** The elements are drawn too small, which is a scale fault.");
    } else {
        println!("  The boxes are the right size for the stage, so the scatter is inside the painting, not the placement.");
        println!("  Ruffle covers 62.9% of its window while this renderer covers 83.1% background, so compare the two");
        println!("  captures directly rather than reading this total as a verdict.");
    }
}

fn character_id(character: &swf_cell_runtime::display::Character) -> String {
    use swf_cell_runtime::display::Character;
    match character {
        Character::Shape(id) => format!("s{id}"),
        Character::Sprite(id) => format!("p{id}"),
        Character::Image(id) => format!("i{id}"),
        Character::Unresolved(id) => format!("u{id}"),
        Character::Mask(_) => "MASK".to_string(),
    }
}

fn shape_for<'a>(
    movie: &'a swf_cell_runtime::swf::Movie,
    character: &swf_cell_runtime::display::Character,
) -> Option<&'a swf_cell_runtime::shape::Shape> {
    use swf_cell_runtime::display::Character;
    match character {
        Character::Shape(id) => movie.shapes.get(id),
        Character::Unresolved(id) | Character::Sprite(id) => movie.shapes.get(id),
        _ => None,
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
