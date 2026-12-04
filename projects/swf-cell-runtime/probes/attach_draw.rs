//! Probe: when swf1's loader runs, WHAT does it attach, and does the painter ever see it?
//!
//! The owner chose this unit:
//!
//! > *"Attach and draw the symbols (Recommended)"*
//!
//! after the symbol table came back with 32 names and 31 resolving to a real sprite. So the next question is exact:
//! **when the movie's own code calls `attachMovie`, which symbol does it name, and can the painter draw the result?**
//!
//! ## Why this measures rather than assumes
//!
//! `attach_movie` is a `Host` method. The runtime calls it, this renderer counts it, and the count alone says nothing
//! about which symbol was wanted. Two very different outcomes look identical in a count:
//!
//!   * the loader attaches `__Packages.BloonsTD`, which is a 129-frame sprite, and the game appears;
//!   * the loader attaches something not in the table, gets a stand-in, and waits forever.
//!
//! So this runs the movie's records through the runtime and reports **every attach_movie call by symbol name**, with
//! whether the table resolves it, and what kind of character it resolves to.
//!
//! ## And whether the painter can draw it
//!
//! A clip the runtime creates is an `Object` in the host's clip map. The painter walks `Movie.frames[n].placements`,
//! which comes from `PlaceObject` tags in the file. **A clip created at runtime is not in that map**, so even a
//! resolved symbol is invisible. That gap is real and this probe measures it rather than leaving it to be discovered as
//! "the loader attaches but nothing appears".

use std::collections::BTreeMap;

use swf_cell_runtime::avm1;
use swf_cell_runtime::stage::FilmHost;
use swf_cell_runtime::swf::{self, Tag};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what does swf1's loader attach, and can it be drawn?\n");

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

    // Build the host WITH the symbol table, which is what makes attach_movie able to answer.
    let clock = std::rc::Rc::new(std::cell::RefCell::new(swf_cell_runtime::stage::Clock::default()));
    let mut host = FilmHost::with_clock(clock);
    host.symbols = movie.symbols.clone();
    host.symbols_known = !movie.symbols.is_empty();
    let report_handle = host.report.clone();
    let clips_handle = host.clips.clone();

    let mut machine = avm1::Machine::new(Box::new(host));
    let env = machine.globals.clone();

    // Run every record: the main timeline, **every DoInitAction record separately**, and every sprite's.
    //
    // Two corrections are in this block, both from measuring rather than assuming:
    //
    //   1. The `inits` lane is where a movie's setup code lives and the first version never ran it.
    //   2. `DoInitAction` (59) states a **u16 sprite id** before its actions and `DoAction` (12) does not. This reader
    //      passed the whole body to the action lowerer for both, so all 31 of swf1's init records were parsed two bytes
    //      out of alignment. Fixed in `swf.rs`; the id is now kept on the tag.
    //
    // Each init record is a separate program belonging to a separate sprite, so running them as one concatenated lane
    // reads the first and stops at its `end`. That is why the earlier run reported `attach_movie 0` even after the lane
    // was added at all: one record of 31 was executed.
    let mut ran = 0usize;
    let mut refusals = 0usize;
    let mut init_programs = 0usize;
    let mut init_with_attach = 0usize;
    for (id, sprite) in movie.sprites.iter() {
        for tag in &sprite.tags {
            if let Tag::Actions { instructions, init, sprite: owner, .. } = tag {
                if !*init {
                    continue;
                }
                init_programs += 1;
                // Does this record name `attachMovie` in its push constants? That is how a name-based call is encoded,
                // so it is visible without running it.
                let mentions = instructions.iter().any(|one| {
                    one.code == 0x96 && String::from_utf8_lossy(&one.payload).to_lowercase().contains("attachmovie")
                });
                if mentions {
                    init_with_attach += 1;
                }
                let _ = owner;
                let lowered = lower(instructions);
                ran += 1;
                if avm1::run(&mut machine, &lowered, &env).is_err() {
                    refusals += 1;
                }
            }
        }
        let _ = id;
    }
    println!("  init programs inside sprites  {init_programs}");
    println!("  of those naming attachMovie   {init_with_attach}");
    // **Every DoInitAction record as its OWN program.** The flat `movie.inits` lane cannot be run: the first record's
    // `end` stops the machine, so records 2..n never execute. That is why the earlier run reported `attach_movie 0` and
    // concluded the movie never attaches anything — it ran one record of 31 and reported a total.
    println!("  DoInitAction programs          {}", movie.init_records.len());
    let mut init_naming_attach = 0usize;
    for (owner, program) in movie.init_records.iter() {
        let mentions = program.iter().any(|one| {
            let text = String::from_utf8_lossy(&one.payload).to_lowercase();
            one.code == 0x96 && (text.contains("attachmovie") || text.contains("attach"))
        });
        if mentions {
            init_naming_attach += 1;
        }
        let _ = owner;
        let lowered = lower(program);
        ran += 1;
        if avm1::run(&mut machine, &lowered, &env).is_err() {
            refusals += 1;
        }
    }
    println!("  init programs naming attach   {init_naming_attach}");
    if !movie.inits.is_empty() {
        let lowered = lower(&movie.inits);
        ran += 1;
        if avm1::run(&mut machine, &lowered, &env).is_err() {
            refusals += 1;
        }
    }
    for (frame, record) in movie.scripts.iter() {
        let _ = frame;
        let lowered = lower(record);
        ran += 1;
        if avm1::run(&mut machine, &lowered, &env).is_err() {
            refusals += 1;
        }
    }
    for (_id, sprite) in movie.sprites.iter() {
        for tag in &sprite.tags {
            if let Tag::Actions { instructions, .. } = tag {
                let lowered = lower(instructions);
                ran += 1;
                if avm1::run(&mut machine, &lowered, &env).is_err() {
                    refusals += 1;
                }
            }
        }
    }

    let report = report_handle.borrow().clone();
    println!("  DoInitAction records {}", if movie.inits.is_empty() { 0 } else { 1 });
    println!("  records run     {ran}");
    println!("  refusals        {refusals}");
    println!("  runtime steps   {}", machine.steps);
    println!();
    println!("  attach_movie calls   {}", report.attach_movie);
    println!("  clips the host holds {}", clips_handle.borrow().len());

    // What the host refused, by name. This is where "symbol not in table" shows up.
    let attach_refusals: Vec<&String> = report
        .refused
        .iter()
        .filter(|line| line.contains("attach"))
        .collect();
    println!("  attach refusals      {}", attach_refusals.len());
    for line in attach_refusals.iter().take(8) {
        println!("    {line}");
    }

    // The clips that exist, and whether their symbol names a character the painter could draw.
    println!("\n  clips in the host, by symbol:");
    let clips = clips_handle.borrow();
    let mut by_kind: BTreeMap<&'static str, usize> = BTreeMap::new();
    let mut drawn = 0usize;
    for (name, clip) in clips.iter() {
        let symbol = clip
            .borrow()
            .props
            .get("_symbol")
            .and_then(|value| match value {
                avm1::Value::Str(text) => Some(text.to_string()),
                _ => None,
            });
        let character = clip.borrow().props.get("_character").and_then(|value| match value {
            avm1::Value::Number(number) => Some(*number as u16),
            _ => None,
        });
        let kind = match (symbol, character) {
            (Some(_), Some(id)) if movie.sprites.contains_key(&id) => "sprite (drawable)",
            (Some(_), Some(id)) if movie.shapes.contains_key(&id) => "shape (drawable)",
            (Some(_), Some(id)) if movie.images.contains_key(&id) => "image (drawable)",
            (Some(_), Some(_)) => "symbol names nothing held",
            _ => "stand-in (not drawable)",
        };
        if kind.contains("drawable") {
            drawn += 1;
        }
        *by_kind.entry(kind).or_insert(0) += 1;
        if clips.len() <= 12 {
            println!("    {name:<20} {kind}");
        }
    }
    if clips.len() > 12 {
        println!("    ... and {} more", clips.len() - 12);
    }
    println!();
    for (kind, count) in by_kind.iter() {
        println!("    {kind:<28} {count}");
    }

    // The gap that matters: a runtime clip is not a placement, so the painter cannot see it.
    println!("\n  can the painter draw these?");
    let placements = movie.frames.iter().map(|frame| frame.placements.len()).sum::<usize>();
    println!("    placements in Movie.frames  {placements}");
    println!("    runtime clips                {}", clips.len());
    println!();
    println!("  The painter walks Movie.frames[n].placements, which is built from `PlaceObject` tags in the file. A clip");
    println!("  `attachMovie` creates at runtime is an Object in the host, NOT a placement, so it is drawn by nothing.");
    println!("  That is the remaining gap between `{drawn} attachable clip(s)` and pixels, and it is a painter change");
    println!("  rather than a scripting change.");

    println!();
    if report.attach_movie == 0 {
        println!("  REFUSED no-attach-called: this movie's records never call attachMovie, so there is nothing to draw.");
        println!("  The symbol table is read and the loader that would use it is not in the records that ran.");
        std::process::exit(2);
    }
    println!("  {} attach_movie call(s), {drawn} clip(s) name a drawable character", report.attach_movie);
}

fn lower(record: &[swf_cell_runtime::action::Instruction]) -> Vec<avm1::Instruction> {
    record
        .iter()
        .map(|one| avm1::Instruction {
            code: one.code,
            name: one.name,
            payload: one.payload.clone(),
        })
        .collect()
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
