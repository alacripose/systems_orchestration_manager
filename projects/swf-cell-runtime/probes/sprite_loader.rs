//! Probe: where is swf1's loader? The owner says frame 2, and the main timeline has no record there.
//!
//! The owner, twice:
//!
//! > *"nodude, swf1 uses its own loader on frame 2"*
//!
//! > *"bloons td 1 never reaches past frame 2 naturally"*
//!
//! Measured against the main timeline, that is puzzling: swf1 carries **5** action records, on frames
//! `[0, 3, 4, 9, 11]`. There is no record on frame 2. So either the owner means a different frame numbering, or the
//! loader is not on the main timeline at all.
//!
//! ## The second possibility, and why the format makes it likely
//!
//! A SWF sprite (a `DefineSprite`) has **its own timeline and its own action records**, and a movie's loader is
//! classically a sprite: a bar with a `stop()` and a percentage, placed on the main timeline, running its own frames.
//! A sprite's records live inside its `Sprite.tags`, which this renderer keeps but never scans for actions —
//! `display.rs` calls `self.frames(&sprite.tags)` and collects the placements only.
//!
//! So the question this probe answers is exact: **how many action records are inside sprites, on which sprite frames,
//! and does any sprite have one on its own frame 2?** If the answer is "yes, many", then the owner's "frame 2" is a
//! sprite frame, the loader is real, and the reason it never ran is that the renderer only ever read the main
//! timeline.
//!
//! ## Reported per sprite rather than as a total
//!
//! A total tells you records exist. A row per sprite with its frame index tells you which one is the loader, which is
//! the thing that can be acted on.

use swf_cell_runtime::swf::Tag;
use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("where is swf1's loader? sprites carry their own timelines\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal}");
            std::process::exit(2);
        }
    };

    // The main timeline, for contrast.
    let main_records: Vec<usize> = movie.scripts.keys().copied().collect();
    println!("  main timeline: {} frame(s), {} action record(s) on frames {:?}", movie.frames.len(), main_records.len(), main_records);
    println!("  sprites:       {}\n", movie.sprites.len());

    // Walk every sprite's tags, counting its ShowFrames and its action records, and note which sprite frame each
    // record lands on. A ShowFrame closes a sprite frame, so the count before it is the frame index.
    let mut sprites_with_actions = 0usize;
    let mut total_records = 0usize;
    let mut records_on_frame_2 = Vec::new();
    let mut rows: Vec<(u16, u16, Vec<(usize, usize)>, Vec<String>)> = Vec::new();

    for (id, sprite) in movie.sprites.iter() {
        let mut frame = 0usize;
        let mut records: Vec<(usize, usize)> = Vec::new();
        let mut ops: Vec<String> = Vec::new();
        for tag in &sprite.tags {
            match tag {
                Tag::ShowFrame => frame += 1,
                Tag::Actions { init, instructions, .. } => {
                    let _ = init;
                    records.push((frame, instructions.len()));
                    // Name the opcodes, because "which instruction" is what makes a record identifiable.
                    for instruction in instructions.iter().take(6) {
                        ops.push(format!("{:#04x} {}", instruction.code, instruction.name));
                    }
                }
                _ => {}
            }
        }
        if !records.is_empty() {
            sprites_with_actions += 1;
            total_records += records.len();
            for (record_frame, count) in &records {
                if *record_frame == 2 {
                    records_on_frame_2.push((*id, *count));
                }
            }
            rows.push((*id, sprite.frame_count, records, ops));
        }
    }

    println!("  action records inside sprites: {total_records}, in {sprites_with_actions} of {} sprite(s)\n", movie.sprites.len());

    // The sprites whose records land on their own frame 2, which is where the owner says the loader is.
    println!("  sprite action records, by sprite frame:");
    let mut shown = 0;
    for (id, frame_count, records, ops) in rows.iter() {
        if shown >= 200 {
            println!("    ... and {} more sprite(s) with records", rows.len() - shown);
            break;
        }
        let frames: Vec<String> = records.iter().map(|(frame, count)| format!("frame {frame} ({count} ins)")).collect();
        println!("    sprite {id:>4}  {frame_count:>2} frame(s)  {}", frames.join(", "));
        if !ops.is_empty() {
            println!("               first ops: {}", ops.iter().take(5).cloned().collect::<Vec<_>>().join(", "));
        }
        shown += 1;
    }

    println!();
    if !records_on_frame_2.is_empty() {
        println!("  held  a sprite DOES carry an action record on its own frame 2");
        println!("        sprites {:?}", records_on_frame_2.iter().map(|(id, _)| *id).collect::<Vec<_>>());
        println!();
        println!("        That is where the owner's loader is. The main timeline has no record on frame 2 because");
        println!("        the loader is not on the main timeline: it is a sprite with its own frames and its own");
        println!("        scripts, placed on the main timeline and expected to run itself.");
        println!();
        println!("        So \"swf1 uses its own loader on frame 2\" is exact, and the reason it never ran is that");
        println!("        this renderer keeps `Sprite.tags` but only ever extracts placements from them:");
        println!("        `display.rs` calls `self.frames(&sprite.tags)` and collects no action records at all.");
        println!("        A sprite's clock, its `stop` and its `goto` have never been read.");
    } else if total_records > 0 {
        println!("  no sprite record lands on frame 2, but {total_records} sprite record(s) exist.");
        println!("        The rows above name which sprite frames they are on. The owner's \"frame 2\" may be a");
        println!("        different numbering (one-based, or a label), and the rows are what to check it against.");
    } else if total_records == 0 {
        println!("  REFUSED no-sprite-action-records");
        println!("        no sprite carries an action record at all. Then the loader is not a sprite script, and the");
        println!("        main timeline's 5 records are all the code this movie has. The owner's frame 2 must then be");
        println!("        one of the main timeline's frames under a numbering this probe has not matched.");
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
