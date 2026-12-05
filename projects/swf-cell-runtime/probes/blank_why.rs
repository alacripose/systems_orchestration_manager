//! Why does a frame that holds placements paint only its background?
//!
//! **The question this answers.** Five corpus files paint a single colour across every frame. The tag census shows they hold
//! `DefineShape`, `PlaceObject2`, `DefineBitsJPEG2` and `DefineSprite` — so the content is there and the frame is empty. From
//! outside, "nothing is defined" and "everything is defined but nothing draws" are the same reading: one colour.
//!
//! This walks the display list of one file and reports, per placement: what character kind it is, whether that character
//! resolved, its depth, its matrix scale and translate, and whether the painter would draw anything for it. That separates the
//! three ways a placed character can be invisible:
//!
//!   * unresolved — the id names nothing in the movie's tables
//!   * off-stage — a translate or scale puts it outside the frame
//!   * degenerate — a scale of zero, or a shape with no paths
//!
//! Measured on `812babff`, which paints one colour for all 12 frames while holding `DefineShape`, `DefineBitsJPEG2`,
//! `PlaceObject2` and `DefineSprite`.

use swf_cell_runtime::display;
use swf_cell_runtime::stage_live::Stage;
use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.is_empty() {
        println!("usage: swf-blank-why <file.swf> [frames]");
        println!();
        println!("For each placement in each sampled frame: the character kind, whether it resolved, its");
        println!("depth, its transform, and whether the painter would draw anything for it. The three ways a");
        println!("placed character is invisible are named separately so a blank frame stops being one reading.");
        std::process::exit(2);
    }
    let frames: usize = args.get(1).and_then(|v| v.parse().ok()).unwrap_or(3);

    let bytes = match std::fs::read(&args[0]) {
        Ok(bytes) => bytes,
        Err(error) => {
            println!("REFUSED unreadable {}: {error}", args[0]);
            std::process::exit(2);
        }
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("REFUSED open-refused: {} {}", refusal.code, refusal.detail);
            std::process::exit(2);
        }
    };
    let mut stage = match Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("REFUSED stage-refused: {refusal}");
            std::process::exit(2);
        }
    };

    println!(
        "{}  {}x{}  {} frame(s)  {:.1} fps",
        args[0],
        stage.width(),
        stage.height(),
        stage.frame_count(),
        stage.frame_rate
    );
    println!(
        "inventory: {} shape(s), {} sprite(s), {} image(s), {} unsupported reason(s), {} unknown tag type(s)",
        movie.shapes.len(),
        movie.sprites.len(),
        movie.images.len(),
        movie.unsupported.len(),
        movie.unknown_tags.len(),
    );
    println!("text blocks: {}", movie.texts.len());
    for (id, text) in movie.texts.iter().take(4) {
        let glyphs: usize = text.records.iter().map(|r| r.glyphs.len()).sum();
        let fonts: Vec<u16> = text.records.iter().filter_map(|r| r.font_id).collect();
        let colours: Vec<[u8; 4]> = text.records.iter().filter_map(|r| r.rgba).collect();
        println!("  text {id}: {} record(s), {glyphs} glyph(s), fonts {fonts:?}, colours {colours:?}", text.records.len());
        for record in text.records.iter().take(2) {
            let first: Vec<String> = record.glyphs.iter().take(8).map(|(g, a)| format!("{g}/{a}")).collect();
            println!("    height {:?} at ({:?}, {:?}) glyph/advance: {}", record.height, record.x_offset, record.y_offset, first.join(" "));
        }
    }
    if !movie.unsupported.is_empty() {
        println!("unsupported: {:?}", movie.unsupported.keys().collect::<Vec<_>>());
    }
    if !movie.unknown_tags.is_empty() {
        println!("unknown tag codes: {:?}", movie.unknown_tags.keys().collect::<Vec<_>>());
    }
    println!();

    for frame_index in 0..=frames {
        let showing = stage.showing;
        let mut kinds = std::collections::BTreeMap::new();
        let mut unresolved = 0usize;
        let mut zero_scale = 0usize;
        let mut off_stage = 0usize;
        let mut drawn = 0usize;
        let mut empty_shapes = 0usize;
        let mut detail = Vec::new();

        // The placements of the current frame, read from the movie's own timeline so the report describes what the stage is
        // showing rather than what it will show.
        if let Some(frame) = movie.frames.get(showing) {
            for (depth, placement) in &frame.placements {
                let kind = match placement.character {
                    display::Character::Shape(_) => "shape",
                    display::Character::Sprite(_) => "sprite",
                    display::Character::Image(_) => "image",
                    display::Character::Mask(_) => "mask",
                    display::Character::Unresolved(_) => {
                        unresolved += 1;
                        "UNRESOLVED"
                    }
                };
                *kinds.entry(kind).or_insert(0usize) += 1;
                // A shape with no paths draws nothing however it is placed. Naming that count is what separates "the shape is
                // empty" from "the shape is elsewhere", which are the same one-colour frame from outside.
                if let display::Character::Shape(shape_id) = placement.character {
                    if let Some(shape) = movie.shapes.get(&shape_id) {
                        if detail.len() < 12 {
                            detail.push(format!(
                                "depth {depth:>3}  shape {shape_id}: {} loop(s), {} fill(s), {} line(s), bounds x{:.0}..{:.0} y{:.0}..{:.0}, unpainted {:?}",
                                shape.loops.len(), shape.fills.len(), shape.lines.len(),
                                shape.bounds.xmin, shape.bounds.xmax, shape.bounds.ymin, shape.bounds.ymax,
                                shape.unpainted
                            ));
                        }
                        // **What the fills themselves say.** `FillStyle::unpainted` carries the reason a fill was read and not
                        // drawn, which is one level below the shape and invisible from the frame: the shape is placed and
                        // on-stage and still paints nothing.
                        for fill in &shape.fills {
                            let what = match fill.unpainted {
                                Some(reason) => format!("NOT DRAWN ({reason})"),
                                None => format!("draws rgba {:?}", fill.rgba),
                            };
                            detail.push(format!(
                                "  fill -> {what}{}",
                                match fill.fill_bitmap {
                                    Some((bitmap, _)) => format!(", bitmap {bitmap}"),
                                    None => String::new(),
                                }
                            ));
                        }
                        if shape.loops.is_empty() {
                            empty_shapes += 1;
                            if detail.len() < 12 {
                                detail.push(format!(
                                    "depth {depth:>3}  shape {shape_id} has NO loops ({} fill(s), {} line(s), bounds {:?})",
                                    shape.fills.len(),
                                    shape.lines.len(),
                                    shape.bounds
                                ));
                            }
                        }
                    }
                }

                let m = &placement.matrix;
                // The scale on each axis is the length of that axis's basis vector, not the raw `a`/`d` fields. A rotation
                // writes `a` and `b` together, so reading `a` alone reports a shrinking scale on a movie that is only
                // turning. `hypot` is what the painter uses too.
                let scale = ((m.a * m.a + m.b * m.b).sqrt(), (m.c * m.c + m.d * m.d).sqrt());
                // A zero scale collapses the character to a point, which draws nothing. This is not a refusal: the movie asked
                // for it, usually as the first step of a tween.
                if scale.0.abs() < 0.001 || scale.1.abs() < 0.001 {
                    zero_scale += 1;
                }
                // A translate outside the stage bounds is the "off-stage" case — the content exists and the window does not
                // cover it.
                // **A matrix translate is in TWIPS; the stage is in PIXELS.** Comparing them directly reported
                // `2 placement(s) sit outside the 1200x1215 stage` for placements at (4835, 11660) and (8968, 13719) —
                // which divided by twenty are (241, 583) and (448, 685), both comfortably inside. Same fault family as the
                // click probe that compared a title-bar rect against client coordinates.
                let x = m.tx / 20.0;
                let y = m.ty / 20.0;
                if x < -1.0
                    || y < -1.0
                    || x > stage.width() as f32
                    || y > stage.height() as f32
                {
                    off_stage += 1;
                }
                drawn += 1;
                // **What the bitmap behind a bitmap fill actually holds.** A solid fill drawing one colour is the
                // movie stating one colour; a decoded photo drawing one colour is a decoder that lost its detail. Those are
                // different readings and only the average says which.
                let bitmap_note = match placement.character {
                    display::Character::Image(bitmap_id) => movie
                        .images
                        .get(&bitmap_id)
                        .map(|b| format!("  bitmap {bitmap_id} {}x{} avg {:?} colormap {}", b.width, b.height, b.average(), b.colormap))
                        .unwrap_or_else(|| format!("  bitmap {bitmap_id} NOT DECODED")),
                    _ => String::new(),
                };
                if detail.len() < 12 {
                    detail.push(format!(
                        "depth {depth:>3}  {kind:<10}  scale ({:.3}, {:.3})  at ({x:.0}, {y:.0}){bitmap_note}",
                        scale.0, scale.1
                    ));
                }
            }
        }

        println!("frame {showing}: {} placement(s) — {kinds:?}", drawn);
        for row in &detail {
            println!("  {row}");
        }
        if unresolved > 0 {
            println!("  {unresolved} placement(s) name a character that resolved to nothing");
        }
        if zero_scale > 0 {
            println!("  {zero_scale} placement(s) have a zero scale, so they collapse to a point");
        }
        if empty_shapes > 0 {
            println!("  {empty_shapes} placed shape(s) decoded with no paths, so nothing is drawn for them");
        }
        if off_stage > 0 {
            println!("  {off_stage} placement(s) sit outside the {0}x{1} stage", stage.width(), stage.height());
        }
        println!();

        if frame_index == frames || !stage.advance() {
            break;
        }
    }
}
