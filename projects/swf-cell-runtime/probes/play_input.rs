//! Play every `.swf` under `input/`, including the game folders, and record
//! what each one did.
//!
//! This is the instrument for the one question a synthetic fixture cannot
//! answer: whether a file an exporter — or a game's own install — wrote plays.
//! A refusal is a result and it is recorded by its own code, so a game whose
//! asset is not a SWF, whose record states an act this renderer does not
//! perform, or whose frames are bitmaps, is a row with its own name rather
//! than a file quietly skipped.
//!
//! A directory the input folder carries (`BTD5Dfree`, a game's own install) is
//! walked: its `.swf` files are the game's, and a probe that only read the top
//! level would answer "the supplied files" while the game was never opened.
//!
//! Every file is played through `swf_cell_runtime::play`, the product path, so
//! the probe's answer and a person's are the same run: each frame is painted
//! on a fresh canvas, the file's own records run before its frame is painted,
//! a record that refuses is recorded with its name, and a stop holds the movie
//! where the record says it holds.
use std::path::{Path, PathBuf};

use swf_cell_runtime::{json, sha256, swf};

/// No frame cap is handed to `play`: the movie's own records name the frames
/// it runs, so `swf1` walks its own twelve rather than a count the probe
/// picked. A movie whose records loop is bounded inside `play`, where the
/// bound belongs, because the bound is the player's and not the probe's.
const MAX_DEPTH: usize = 4;
const GAME_FOLDER: &str = "BTD5Dfree";

/// The build this probe is, emitted by `build.rs` at compile time and printed
/// first, so a receipt can never be produced by an old executable without
/// saying so and the identity names the actual build rather than a constant.
const PROBE_BUILD: &str = env!("SWF_BUILD_ID");

fn main() {
    println!("probe build {PROBE_BUILD}");
    let root = std::env::args()
        .nth(1)
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("input"));
    let reports = PathBuf::from("reports");
    let frames_dir = reports.join("frames").join("input");
    // The receipt path is absolute and printed: a probe started from another
    // directory (the devkit runs it from its own root) must not leave the
    // receipt the operator reads untouched. An explicit second argument names
    // the file to write.
    let receipt_path = std::env::args()
        .nth(2)
        .map(std::path::PathBuf::from)
        .unwrap_or_else(|| reports.join("input-receipt.json"));
    let receipt_path = std::path::absolute(&receipt_path).unwrap_or(receipt_path);
    println!("receipt target {}", receipt_path.display());

    if let Err(error) = std::fs::create_dir_all(&frames_dir) {
        eprintln!("refused output-unwritable: {}: {error}", frames_dir.display());
        std::process::exit(2);
    }
    if let Err(error) = std::fs::read_dir(&root) {
        eprintln!("refused input-unreadable: {}: {error}", root.display());
        std::process::exit(2);
    }

    let mut files: Vec<PathBuf> = Vec::new();
    let mut unreadable_folders: Vec<String> = Vec::new();
    gather(&root, &mut files, &mut unreadable_folders, 0);
    files.sort();

    let mut rows = String::new();
    let mut played_files = 0usize;
    let mut refused_files = 0usize;
    let mut game_files = 0usize;
    let mut game_played = 0usize;
    let mut game_refused = 0usize;
    // One compact row per played file, printed last so the devkit's capped
    // stdout still carries the playability result for every game.
    let mut playability: Vec<String> = Vec::new();

    for (index, path) in files.iter().enumerate() {
        // The name the receipt and the frames directory use: the path below
        // `input/`, with `/` for the separators, so a game's own folder is in
        // its name rather than in a note beside it.
        let name = path
            .strip_prefix(&root)
            .map(|relative| relative.to_string_lossy().replace('\\', "/"))
            .unwrap_or_else(|_| path.to_string_lossy().replace('\\', "/"));
        let game = name.starts_with(GAME_FOLDER);
        if game {
            game_files += 1;
        }
        if index > 0 {
            rows.push(',');
        }
        let output = frames_dir.join(name.trim_end_matches(".swf"));

        let bytes = match std::fs::read(path) {
            Ok(bytes) => bytes,
            Err(error) => {
                rows.push_str(&format!(
                    "{{\"file\":\"{name}\",\"game\":{game},\"bytes\":0,\"refused\":\"input-unreadable\",\
                     \"detail\":\"{error}\"}}"
                ));
                refused_files += 1;
                if game {
                    game_refused += 1;
                }
                continue;
            }
        };
        let signature = match bytes.get(0..3) {
            Some(b"FWS") => "FWS",
            Some(b"CWS") => "CWS",
            Some(b"ZWS") => "ZWS",
            _ => "none",
        };
        let file_digest = sha256::receipt_bytes(&bytes);

        // What the header says, so a row for a file `play` refuses still says
        // what was read from it.
        let (frames, width, height, unreadable_shapes, placeholder_shapes, records) = match swf::open(&bytes) {
            Ok(movie) => {
                let (width, height) = movie.header.rect.pixels();
                (
                    movie.frames.len(),
                    width,
                    height,
                    movie.unreadable_shapes.len(),
                    movie.placeholder_shapes,
                    movie.script_records,
                )
            }
            Err(_) => (0, 0, 0, 0, 0, 0),
        };

        match swf_cell_runtime::play(&bytes, &output, None) {
            Ok(played) => {
                let mut frame_rows = String::new();
                let first_pixels = played.reports.first().map(|report| report.pixels).unwrap_or(0);
                // Playability is whether the movie draws, not whether its first
                // frame draws: a game that shows a static preloader and then
                // its content is two distinct images on frames 10 and 11.
                let drawing = played.reports.iter().filter(|report| report.pixels > 0).count();
                let distinct = played
                    .digests
                    .iter()
                    .collect::<std::collections::BTreeSet<_>>()
                    .len();
                for (frame, digest) in played.digests.iter().enumerate() {
                    if frame > 0 {
                        frame_rows.push(',');
                    }
                    let report = &played.reports[frame];
                    let placeholder_ids = report
                        .placeholder_ids
                        .iter()
                        .map(u16::to_string)
                        .collect::<Vec<_>>()
                        .join("+");
                    let placeholder_reasons = report.placeholder_reasons.join("+");
                    frame_rows.push_str(&format!(
                        "{{\"frame\":{frame},\"pixels\":{},\"shapes\":{},\"sprites\":{},\
                         \"characters_missing\":{},\"placeholders\":{},\"placeholder_ids\":\"{placeholder_ids}\",\"placeholder_reasons\":\"{placeholder_reasons}\",\"digest\":\"{digest}\"}}",
                        report.pixels,
                        report.shapes_painted,
                        report.sprites_painted,
                        report.characters_missing,
                        report.placeholders
                    ));
                }
                rows.push_str(&format!(
                    "{{\"file\":\"{name}\",\"game\":{game},\"bytes\":{},\"signature\":\"{signature}\",\
                     \"digest\":\"{file_digest}\",\"frames\":{frames},\"played\":{},\"drew\":{drawing},\"distinct\":{distinct},\
                     \"width\":{width},\"height\":{height},\
                     \"action_records\":{records},\"executed\":{},\"refusals\":{},\
                     \"unreadable_shapes\":{unreadable_shapes},\"placeholder_shapes\":{placeholder_shapes},\
                     \"frames_detail\":[{frame_rows}]}}",
                    bytes.len(),
                    played.frames,
                    played.executed,
                    played.refusals
                ));
                playability.push(format!(
                    "playability {name}: {drawing} of {} frame(s) drew, {distinct} distinct image(s)",
                    played.frames
                ));
                played_files += 1;
                if game {
                    game_played += 1;
                }
                println!(
                    "played {name}: {} of {frames} frame(s) at {width}x{height}, {first_pixels} \
                     pixel(s) in frame 0, {drawing} drew, {distinct} distinct image(s), \
                     {}-{} act(s) run/refused, {unreadable_shapes} unreadable shape(s)",
                    played.frames, played.executed, played.refusals
                );
            }
            Err(refusal) => {
                rows.push_str(&format!(
                    "{{\"file\":\"{name}\",\"game\":{game},\"bytes\":{},\"signature\":\"{signature}\",\
                     \"digest\":\"{file_digest}\",\"refused\":\"{}\",\"detail\":\"{}\"}}",
                    bytes.len(),
                    refusal.code,
                    quote(&refusal.detail)
                ));
                refused_files += 1;
                if game {
                    game_refused += 1;
                }
                println!("refused {name}: {refusal}");
            }
        }
    }

    let mut receipt = json::Json::new();
    receipt
        .object()
        .key("schema")
        .string("swf-cell-runtime.input-receipt/2")
        .key("probe_build")
        .string(PROBE_BUILD)
        .key("probe")
        .string("probes/play_input.rs")
        .key("folder")
        .string(root.display().to_string().replace('\\', "/").as_str())
        .key("why")
        .string(
            "a synthetic fixture cannot say whether a file an exporter or a game's own install \
             wrote plays, so every file below the folder is played through `play` and a refusal \
             is its own row with its own name",
        )
        .key("counts")
        .object()
        .key("files")
        .int(files.len() as u64)
        .key("played")
        .int(played_files as u64)
        .key("refused")
        .int(refused_files as u64)
        .key("games")
        .object()
        .key("files")
        .int(game_files as u64)
        .key("played")
        .int(game_played as u64)
        .key("refused")
        .int(game_refused as u64)
        .end_object()
        .end_object()
        .key("unreadable_folders")
        .strings(&unreadable_folders.iter().map(String::as_str).collect::<Vec<_>>())
        .key("files")
        .raw(&format!("[{rows}]"))
        .end_object();

    let receipt_text = receipt.finish();
    if let Err(error) = std::fs::write(&receipt_path, receipt_text) {
        eprintln!("refused receipt-unwritable: {}: {error}", receipt_path.display());
        std::process::exit(2);
    }
    println!(
        "{} of {} file(s) played, {} refused by name; game folder: {} file(s), {} played, {} refused",
        played_files,
        files.len(),
        refused_files,
        game_files,
        game_played,
        game_refused
    );
    for row in &playability {
        println!("{row}");
    }
    println!("receipt {} written", receipt_path.display());
}

/// Every `.swf` below `dir`, at most `MAX_DEPTH` levels down.
///
/// A folder the operating system refuses is a row in the receipt rather than a
/// silent hole: a game's install can carry a folder this account cannot read,
/// and "every file played" would then be a claim about a folder never opened.
fn gather(dir: &Path, files: &mut Vec<PathBuf>, unreadable: &mut Vec<String>, depth: usize) {
    let entries = match std::fs::read_dir(dir) {
        Ok(entries) => entries,
        Err(error) => {
            unreadable.push(format!("{}: {error}", dir.display()));
            return;
        }
    };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            if depth < MAX_DEPTH {
                gather(&path, files, unreadable, depth + 1);
            }
            continue;
        }
        let is_swf = path
            .extension()
            .and_then(|extension| extension.to_str())
            .map(|extension| extension.eq_ignore_ascii_case("swf"))
            .unwrap_or(false);
        if is_swf {
            files.push(path);
        }
    }
}

/// A detail is another program's text, so a quote or a backslash in it is
/// escaped rather than written into the receipt raw.
fn quote(detail: &str) -> String {
    detail
        .replace('\\', "/")
        .replace('"', "'")
        .replace(['\n', '\r', '\t'], " ")
}
