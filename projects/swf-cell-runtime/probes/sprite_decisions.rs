//! Probe: which sprite, if any, tells the movie what to do?
//!
//! The live stage now acts on a sprite's decision, and swf1 still walks its twelve frames. That means none of its 39
//! scripted sprites says `stop` or `goto` — they are the animation loops whose records begin
//! `define-function, push, push, modulo, push`. A picker, not a loader.
//!
//! So this probe asks the question the previous one could not: **what do the 93 sprite records actually decide?** Each
//! record is run through the decoder and its `Timeline` is reported. A sprite that says nothing on all its frames is a
//! loop. A sprite that says `stop` is a loader and this names it.
//!
//! ## Why the answer matters more than a count
//!
//! "39 sprites carry records" was the previous probe's headline and it was true and useless: it said where to look and
//! not what was there. The next step is decided by whether a loader exists in this file at all. If none does, then the
//! movie really is twelve frames of stub and the game is loaded by something this renderer does not model yet — which is
//! a different problem from a broken clock, and worth knowing before writing more clock code.

use swf_cell_runtime::script;
use swf_cell_runtime::swf::{self, Tag};
use swf_cell_runtime::display::Sprite;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what do swf1's sprite records decide?\n");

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
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    // Every sprite record, run, with its decision named.
    let mut counts: std::collections::BTreeMap<String, usize> = std::collections::BTreeMap::new();
    let mut loaders: Vec<(u16, usize, String)> = Vec::new();
    let mut with_decision = 0usize;
    let mut total = 0usize;

    for (id, sprite) in movie.sprites.iter() {
        let mut frame = 0usize;
        for tag in &sprite.tags {
            match tag {
                Tag::ShowFrame => frame += 1,
                Tag::Actions { instructions, .. } => {
                    total += 1;
                    let run = script::run(instructions, frame, sprite.frame_count.max(1) as usize);
                    let name = run.timeline.name();
                    *counts.entry(name.clone()).or_insert(0) += 1;
                    if run.timeline.decided() {
                        with_decision += 1;
                        // This is a loader candidate: it says where the movie goes.
                        loaders.push((*id, frame, name));
                    }
                }
                _ => {}
            }
        }
    }

    println!("  sprite records          {total}");
    println!("  records that DECIDE     {with_decision}\n");
    println!("  decisions, by kind:");
    for (name, count) in counts.iter() {
        println!("    {name:<12} {count}");
    }

    // The opcodes themselves, counted across every record. A decision needs an opcode; if `stop` (0x07) and
    // `goto-frame` (0x81) appear nowhere, then the absence of decisions is a fact about the FILE and not about the
    // executor's handling of them.
    let mut opcode_counts: std::collections::BTreeMap<u8, usize> = std::collections::BTreeMap::new();
    for (_id, sprite) in movie.sprites.iter() {
        for tag in &sprite.tags {
            if let Tag::Actions { instructions, .. } = tag {
                for instruction in instructions {
                    *opcode_counts.entry(instruction.code).or_insert(0) += 1;
                }
            }
        }
    }
    for (frame, program) in movie.scripts.iter() {
        let _ = frame;
        for instruction in program {
            *opcode_counts.entry(instruction.code).or_insert(0) += 1;
        }
    }
    println!("\n  opcodes present across every record (code, count, name):");
    for (code, count) in opcode_counts.iter() {
        let name = swf_cell_runtime::action::name_of(*code).unwrap_or("?");
        println!("    {code:#04x}  {count:>5}  {name}");
    }

    if loaders.is_empty() {
        println!("\n  no sprite record decides anything about the timeline");
        println!("        every one is `unstated`, which is what an animation loop looks like: it picks a frame and");
        println!("        jumps within itself, and never speaks to the movie.");
        println!();
        println!("        So swf1's twelve frames are NOT being walked past a loader. There is no sprite loader in");
        println!("        this file. The game arrives another way, and the next step is to find it rather than to add");
        println!("        more clock code on the assumption that a loader is waiting to be obeyed.");
    } else {
        println!("\n  held  a sprite record decides where the movie goes:");
        for (id, frame, name) in loaders.iter().take(16) {
            println!("        sprite {id} frame {frame} -> {name}");
        }
        if loaders.len() > 16 {
            println!("        ... and {} more", loaders.len() - 16);
        }
        println!();
        println!("        That is the loader, or one of them. The stage acts on these now: `stop` holds the movie and");
        println!("        a frame number sends it. If the movie still walks, the deciding sprite is not on screen, and");
        println!("        the placement is what to check next.");
    }

    // And what the main timeline itself decides, for contrast.
    let mut main_decisions = 0usize;
    for (frame, program) in movie.scripts.iter() {
        let run = script::run(program, *frame, movie.frames.len());
        if run.timeline.decided() {
            main_decisions += 1;
            println!("\n  main timeline frame {frame} -> {}", run.timeline.name());
        }
    }
    if main_decisions == 0 {
        println!("\n  main timeline: no record decides the timeline either. {} record(s), all unstated.", movie.scripts.len());
    }

    let held = with_decision > 0;
    println!("\n  {}/{} sprite records decide", with_decision, total);
    if !held {
        std::process::exit(2);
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

// Kept so the sprite type is named where it is used, rather than imported and unused.
const _: fn(&Sprite) = |_| {};
