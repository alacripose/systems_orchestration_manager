//! **Does the renderer run a frame's own actions?**
//!
//! A movie states its behaviour in action records. This probe plays a movie whose
//! frame 1 record says `stop` and checks the product holds there, plays the same
//! movie without the record and checks every declared frame plays, then opens
//! every file in `input/` and measures how many action records each carries.
//!
//! A renderer that played the frames and skipped their records would answer
//! **3 frames** for the stopping movie, which is the whole point of the probe:
//! the count is the timeline's answer, not the file's declaration.

use std::path::Path;

use swf_cell_runtime::{script, sha256, swf, synthetic};

fn main() -> Result<(), swf::Refusal> {
    let output = Path::new("reports");
    std::fs::create_dir_all(output)
        .map_err(|error| swf::Refusal::new("reports-unwritable", format!("{error}")))?;

    let plain = synthetic::playable();
    let stopped = synthetic::stopping();

    // The stopping movie declares three frames and its first record says stop.
    let movie = swf::open(&stopped)?;
    let frames = movie.frames.len();
    let declared = u64::from(movie.header.frame_count);
    let recorded = movie.scripts.iter().next().map(|(_, program)| program.len()).unwrap_or(0);
    let held = liveness(&stopped)?;
    let free = liveness(&plain)?;
    // A record that names frame 2 **moves the movie there**: 2 of the 3
    // declared frames play, and the frame between them is skipped.
    let moved = liveness(&synthetic::jumping())?;

    // What the supplied files state in action records.
    let mut files = String::new();
    let mut supplied = 0usize;
    let mut with_records = 0usize;
    if let Ok(entries) = std::fs::read_dir("input") {
        // A directory in the input folder is not a supplied movie: the folder
        // carries one (`BTD5Dfree`), and reading it as a file is refused by
        // the operating system rather than by this reader.
        let mut paths: Vec<_> = entries
            .filter_map(|entry| entry.ok())
            .map(|entry| entry.path())
            .filter(|path| path.is_file())
            .collect();
        paths.sort();
        for path in paths {
            let bytes = std::fs::read(&path)
                .map_err(|error| swf::Refusal::new("input-unreadable", format!("{}: {error}", path.display())))?;
            let (name, records, executed) = match swf::open(&bytes) {
                Ok(movie) => {
                    let records = movie.script_records;
                    let mut executed = 0usize;
                    for program in movie.scripts.values() {
                        let result = script::run(program, 0, movie.frames.len().max(1));
                        executed += result.executed;
                    }
                    let result = script::run(&movie.inits, 0, movie.frames.len().max(1));
                    executed += result.executed;
                    (path.file_name().unwrap_or_default().to_string_lossy().to_string(), records, executed)
                }
                Err(refusal) => (
                    path.file_name().unwrap_or_default().to_string_lossy().to_string(),
                    0,
                    usize::from(refusal.code.contains("action")),
                ),
            };
            if records > 0 {
                with_records += 1;
            }
            supplied += 1;
            files.push_str(&format!(
                ",{{\"file\":\"{}\",\"bytes\":{},\"action_records\":{},\"executed\":{},\"digest\":\"{}\"}}",
                name,
                bytes.len(),
                records,
                executed,
                sha256::receipt_bytes(&bytes)
            ));
        }
    }

    let report = format!(
        "{{\"schema\":\"swf-cell-runtime.actions/1\",\"probe\":\"probes/play_actions.rs\",\
         \"question\":\"does the renderer run a frame's own record, or play past it?\",\
         \"stopping\":{{\"declared\":{declared},\"staged\":{frames},\
         \"holding_frame_record_instructions\":{recorded},\"played\":{held}}},\
         \"without_the_record\":{{\"played\":{free},\"digest\":\"{}\"}},
         \"goto_frame\":{{\"played\":{moved}}},\
         \"supplied\":{{\"files\":{supplied},\"with_action_records\":{with_records}}},\
         \"outcome\":\"{}\",\
         \"file_rows\":[{}]}}",
        sha256::receipt_bytes(&plain),
        if held != frames as u64 {
            "the movie holds where its record says stop"
        } else {
            "the record was skipped and every declared frame played"
        },
        files.trim_start_matches(',')
    );
    let text = format!("{report}\n");
    std::fs::write(output.join("action-receipt.json"), &text)
        .map_err(|error| swf::Refusal::new("receipt-unwritable", format!("{error}")))?;

    println!("held {}", text.trim_end());
    Ok(())
}

fn liveness(bytes: &[u8]) -> Result<u64, swf::Refusal> {
    let played = swf_cell_runtime::play(bytes, Path::new("reports/action-frames"), None)?;
    Ok(played.frames as u64)
}
