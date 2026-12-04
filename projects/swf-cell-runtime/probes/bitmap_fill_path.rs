//! Probe: does the shape reader actually SET `fill_bitmap`, and does the paint path reach the image?
//!
//! Two measurements already agree that something changed and that the pictures are still absent:
//!
//!   * `#a0a0a0` covered 73.1% of the window before, and 0% after — so the flat placeholder no longer paints;
//!   * the window is still 90.3% background, so no picture paints either.
//!
//! Those two facts together mean the shape is no longer drawing its grey bounds rectangle, and the bitmap-fill branch is
//! not drawing the image. This probe finds which of the three possible breaks it is:
//!
//!   1. the shape's `FillStyle.fill_bitmap` is `None`, so the parser never reached the bitmap-fill branch and the loops
//!      fall through to solid `rgba` `[0,0,0,0]` — which paints nothing;
//!   2. `fill_bitmap` is `Some((id, _))` but `movie.images` has no character with that id;
//!   3. both are fine and the mask drops the coverage.
//!
//! ## Why this must be measured rather than reasoned
//!
//! Each of the three has the same visible symptom: nothing drawn. They have different fixes, and picking by guesswork is
//! how this session has already spent units on the wrong defect twice.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("is the bitmap fill set, and does it name a character we hold?\n");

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
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    println!("  shapes {}  images {}", movie.shapes.len(), movie.images.len());
    println!();

    // 1. Does any shape carry a bitmap fill?
    let mut with_bitmap_fill = 0usize;
    let mut without = 0usize;
    let mut fill_ids: BTreeMap<u16, usize> = BTreeMap::new();
    let mut unpainted_reasons: BTreeMap<&'static str, usize> = BTreeMap::new();
    let mut resolves = 0usize;
    let mut does_not_resolve = 0usize;
    for shape in movie.shapes.values() {
        for style in &shape.fills {
            if let Some(reason) = style.unpainted {
                *unpainted_reasons.entry(reason).or_insert(0) += 1;
            }
            match style.fill_bitmap {
                Some((id, _matrix)) => {
                    with_bitmap_fill += 1;
                    *fill_ids.entry(id).or_insert(0) += 1;
                    if movie.images.contains_key(&id) {
                        resolves += 1;
                    } else {
                        does_not_resolve += 1;
                    }
                }
                None => without += 1,
            }
        }
    }

    println!("  fill styles carrying a BITMAP reference: {with_bitmap_fill}");
    println!("  fill styles with no bitmap reference:    {without}");
    println!("    of the bitmap fills, the id resolves to a held image: {resolves}");
    println!("    of the bitmap fills, the id resolves to nothing:      {does_not_resolve}");
    if !fill_ids.is_empty() {
        let sample: Vec<String> = fill_ids.iter().take(8).map(|(id, count)| format!("{id}x{count}")).collect();
        println!("    bitmap ids named by fills: {}", sample.join(" "));
    }
    if !unpainted_reasons.is_empty() {
        println!("  fill styles read and NOT painted, by reason:");
        for (reason, count) in unpainted_reasons.iter() {
            println!("    {reason:<32} {count}");
        }
    }

    // 2. The loops: does a shape's loop actually reference a fill, and is that fill index in range?
    let mut loops_with_fill = 0usize;
    let mut loops_with_bitmap_fill = 0usize;
    let mut loops_out_of_range = 0usize;
    for shape in movie.shapes.values() {
        for loop_ in &shape.loops {
            if let Some(fill) = loop_.fill {
                loops_with_fill += 1;
                match shape.fills.get(fill) {
                    Some(style) if style.fill_bitmap.is_some() => loops_with_bitmap_fill += 1,
                    Some(_) => {}
                    None => loops_out_of_range += 1,
                }
            }
        }
    }
    println!();
    println!("  loops referencing a fill            {loops_with_fill}");
    println!("  loops whose fill is a BITMAP fill   {loops_with_bitmap_fill}");
    println!("  loops whose fill index is out of range {loops_out_of_range}");

    // 3. The placements: which shape does the one visible placement name, and what fills does it have?
    println!();
    println!("  the first frame's placements, with the shape's own fills:");
    for frame in movie.frames.iter().take(1) {
        for (depth, placement) in frame.placements.iter() {
            match placement.character {
                swf_cell_runtime::display::Character::Shape(id) => match movie.shapes.get(&id) {
                    Some(shape) => {
                        let kinds: Vec<String> = shape
                            .fills
                            .iter()
                            .map(|style| match style.fill_bitmap {
                                Some((bitmap, _)) => format!("bitmap:{bitmap}"),
                                None => format!("solid:{:?}", style.rgba),
                            })
                            .collect();
                        println!(
                            "    depth {depth} -> Shape({id}), {} loop(s), fills [{}]",
                            shape.loops.len(),
                            kinds.join(", ")
                        );
                        println!("      fill count {} loop count {}", shape.fills.len(), shape.loops.len());
                        println!("      unpainted on shape: {:?}", shape.unpainted);
                        for (i, l) in shape.loops.iter().enumerate() {
                            println!("      loop {i}: {} points, fill {:?}, line {:?}", l.points.len(), l.fill, l.line);
                        }
                        if let Some(bounds) = Some(shape.bounds) {
                            println!(
                                "      bounds {}x{} twips",
                                bounds.xmax - bounds.xmin,
                                bounds.ymax - bounds.ymin
                            );
                        }
                    }
                    None => println!("    depth {depth} -> Shape({id}) which is NOT held"),
                },
                other => println!("    depth {depth} -> {other:?}"),
            }
        }
    }

    println!();
    if with_bitmap_fill == 0 {
        println!("  DIAGNOSIS 1: no fill style carries a bitmap reference. The shape reader is not reaching the");
        println!("  0x40..0x43 branch, so every bitmap-filled shape falls through to a solid fill. The parser is the");
        println!("  place to look, not the painter.");
    } else if does_not_resolve > 0 && resolves == 0 {
        println!("  DIAGNOSIS 2: the fills name bitmap ids that no held character has. The ids are wrong, not the paint.");
    } else if loops_with_bitmap_fill == 0 {
        println!("  DIAGNOSIS 3: the fills are right and no LOOP references one. The shape's geometry does not use the");
        println!("  bitmap fill, so the painter never enters that branch.");
    } else {
        println!("  DIAGNOSIS 4: a loop references a bitmap fill whose character is held, so the painter SHOULD draw it.");
        println!("  The break is in the paint path or the mask, not in the reader. `fill_shape` and `mask_loops` are the");
        println!("  places to look, and the spans the mask computes are the next thing to measure.");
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
