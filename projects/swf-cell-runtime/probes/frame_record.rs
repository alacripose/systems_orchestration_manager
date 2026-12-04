//! Probe: what do the frames of a file actually instruct, and which instruction stops the playhead?
//!
//! ## The question this answers
//!
//! `probes/lane_probe.rs` measured the owner's title screen advancing **0 -> 1 and then holding at 1 for eleven
//! further steps**, while frames `[0, 1, 2, 3]` carry their own action record. Frame 1 paints **one colour** — nothing —
//! so a movie that stops there looks frozen, and twice this session that was written down as "the file holds itself"
//! and then as "the renderer is broken". Neither was measured.
//!
//! So this prints, per frame that carries a record, the instructions it holds and the decision the runtime takes from
//! them. A `stop` and a `gotoAndPlay` are different facts and the difference is the whole question: a `stop` on frame 1
//! is the file saying "wait here", and a `gotoAndPlay` that fails to fire is a runtime that did not run it.
//!
//! ## Why the raw instructions and not just the decision
//!
//! A decision is this crate's reading of the record. The instructions are the record. Printing both means a disagreement
//! between them is visible in one row instead of being argued about, which is how the previous four faults on this file
//! stayed hidden.

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("0f7f17b06a21fbe58148c329972b3a45.swf");

    println!("what each recorded frame instructs, and where the playhead stops\n");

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
    println!("  {want}");
    println!("  {} frame(s), {} frame(s) carrying a record\n", movie.frames.len(), movie.scripts.len());

    let mut frames: Vec<usize> = movie.scripts.keys().copied().collect();
    frames.sort();
    for frame in frames {
        let record = &movie.scripts[&frame];
        // The record IS the instruction list; there is no separate lowering step to call.
        println!("  frame {frame}:");
        println!("    instructions   {}", record.len());
        for (index, instruction) in record.iter().enumerate().take(14) {
            println!("      [{index:>2}] {instruction:?}");
        }
        if record.len() > 14 {
            println!("      ... and {} more", record.len() - 14);
        }

        // And the timeline decision, which is what `advance` acts on.
        let run = swf_cell_runtime::script::run(record, frame, movie.frames.len());
        println!("    decision       {:?}", run.timeline);
        println!("    executed       {} of {} instruction(s)", run.executed, record.len());
        if let Some(refused) = &run.refused {
            println!("    refused        {refused}");
        }
        if !run.left.is_empty() {
            println!("    left the file  {:?}", run.left);
        }
        println!();
    }

    // The frames that would advance the movie, if the decision names them.
    println!("  summary:");
    let mut stopping = Vec::new();
    let mut going = Vec::new();
    for (frame, record) in movie.scripts.iter() {
        let run = swf_cell_runtime::script::run(record, *frame, movie.frames.len());
        match run.timeline {
            swf_cell_runtime::script::Timeline::Stop => stopping.push(*frame),
            swf_cell_runtime::script::Timeline::Frame(target) => going.push((*frame, target)),
            _ => {}
        }
    }
    stopping.sort();
    going.sort();
    println!("    frames that STOP the playhead     {stopping:?}");
    println!("    frames that SEND the playhead    {going:?}");
    if stopping.contains(&1) {
        println!();
        println!("    Frame 1 stops the movie. That is the file's own instruction, not a renderer failure:");
        println!("    a title screen that reaches a frame and stops is waiting for the user, and the window sends no input.");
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
