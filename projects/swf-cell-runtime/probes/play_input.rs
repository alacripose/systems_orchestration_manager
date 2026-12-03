//! Play every `.swf` in `input/` and record what each one did.
//!
//! This is the instrument for the one question a synthetic fixture cannot answer:
//! whether a file an exporter wrote, rather than this project, plays. A refusal
//! is a result and it is recorded by its own code, so "the parser has not met a
//! real tag" is a row rather than a file quietly skipped.
//!
//! Every frame is painted on a fresh canvas, because a canvas is a frame's, not
//! its history: `display::paint` clears the one it is handed in the product, and
//! this probe does not depend on that clear to measure one frame.
use std::path::PathBuf;

use swf_cell_runtime::{display, json, png, raster, sha256, swf};

const FRAMES_PER_FILE: usize = 2;

fn main() {
    let root = std::env::args()
        .nth(1)
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("input"));
    let reports = PathBuf::from("reports");
    let frames_dir = reports.join("frames").join("input");
    let receipt_path = reports.join("input-receipt.json");

    if let Err(error) = std::fs::create_dir_all(&frames_dir) {
        eprintln!("refused output-unwritable: {}: {error}", frames_dir.display());
        std::process::exit(2);
    }

    let mut files: Vec<PathBuf> = match std::fs::read_dir(&root) {
        Ok(entries) => entries
            .filter_map(|entry| entry.ok().map(|entry| entry.path()))
            .filter(|path| {
                path.extension()
                    .and_then(|extension| extension.to_str())
                    .map(|extension| extension.eq_ignore_ascii_case("swf"))
                    .unwrap_or(false)
            })
            .collect(),
        Err(error) => {
            eprintln!("refused input-unreadable: {}: {error}", root.display());
            std::process::exit(2);
        }
    };
    files.sort();

    let mut rows = String::new();
    let mut played_files = 0usize;
    let mut refused_files = 0usize;

    for (index, path) in files.iter().enumerate() {
        let name = path
            .file_name()
            .and_then(|name| name.to_str())
            .unwrap_or("unnamed")
            .to_string();
        let stem = path
            .file_stem()
            .and_then(|stem| stem.to_str())
            .unwrap_or("unnamed");
        if index > 0 {
            rows.push(',');
        }

        let bytes = match std::fs::read(path) {
            Ok(bytes) => bytes,
            Err(error) => {
                rows.push_str(&format!(
                    "{{\"file\":\"{name}\",\"bytes\":0,\"refused\":\"input-unreadable\",\
                     \"detail\":\"{error}\"}}"
                ));
                refused_files += 1;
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

        // A detail is another program's text, so a quote or a backslash in it is
        // escaped rather than being written into the receipt raw: one quote in a
        // refusal detail made the receipt unreadable to every JSON reader.
        let quote = |detail: &str| {
            detail
                .replace('\\', "/")
                .replace('"', "'")
                .replace(['\n', '\r', '\t'], " ")
        };

        let movie = match swf::open(&bytes) {
            Ok(movie) => movie,
            Err(refusal) => {
                rows.push_str(&format!(
                    "{{\"file\":\"{name}\",\"bytes\":{},\"signature\":\"{signature}\",\
                     \"digest\":\"{file_digest}\",\"refused\":\"{}\",\"detail\":\"{}\"}}",
                    bytes.len(),
                    refusal.code,
                    quote(&refusal.detail)
                ));
                refused_files += 1;
                continue;
            }
        };

        let unreadable = movie.unreadable_shapes.clone();
        let unreadable_text = unreadable
            .iter()
            .map(|reason| format!("\"{}\"", quote(reason)))
            .collect::<Vec<_>>()
            .join(",");
        let (width, height) = movie.header.rect.pixels();
        let count = FRAMES_PER_FILE.min(movie.frames.len());
        let mut frame_rows = String::new();
        let mut frame_pixels = Vec::new();
        let mut frame_digests = Vec::new();
        let mut played_ok = true;
        for frame in 0..count {
            let movie_dir = frames_dir.join(stem);
            if let Err(error) = std::fs::create_dir_all(&movie_dir) {
                eprintln!("refused output-unwritable: {}: {error}", movie_dir.display());
                played_ok = false;
                break;
            }
            let mut canvas = raster::Canvas::new(width, height, movie.background);
            let report = display::paint(&movie, frame, &mut canvas);
            let encoded = png::encode_rgba(canvas.width, canvas.height, &canvas.rgba);
            let frame_path = movie_dir.join(format!("frame-{frame:04}.png"));
            if let Err(error) = std::fs::write(&frame_path, &encoded) {
                eprintln!("refused frame-unwritable: {}: {error}", frame_path.display());
                played_ok = false;
                break;
            }
            frame_pixels.push(report.pixels);
            frame_digests.push(sha256::receipt_bytes(&encoded));
            if frame > 0 {
                frame_rows.push(',');
            }
            frame_rows.push_str(&format!(
                "{{\"frame\":{frame},\"pixels\":{},\"digest\":\"{}\",\"path\":\"{}\"}}",
                report.pixels,
                frame_digests[frame],
                frame_path.display().to_string().replace('\\', "/")
            ));
        }

        if played_ok {
            rows.push_str(&format!(
                "{{\"file\":\"{name}\",\"bytes\":{},\"signature\":\"{signature}\",\
                 \"digest\":\"{file_digest}\",\"frames\":{},\"played\":{count},\
                 \"width\":{width},\"height\":{height},\
                 \"unreadable_shapes\":{},\"unreadable\":[{unreadable_text}],\
                 \"frames_detail\":[{frame_rows}]}}",
                bytes.len(),
                movie.frames.len(),
                unreadable.len()
            ));
            played_files += 1;
            println!(
                "played {name}: {count} of {} frame(s) at {width}x{height}, {} pixel(s) in frame 0, {} unreadable shape(s)",
                movie.frames.len(),
                frame_pixels.first().copied().unwrap_or(0),
                unreadable.len()
            );
        } else {
            rows.push_str(&format!(
                "{{\"file\":\"{name}\",\"bytes\":{},\"signature\":\"{signature}\",\
                 \"digest\":\"{file_digest}\",\"frames\":{},\"refused\":\"frame-unwritable\"}}",
                bytes.len(),
                movie.frames.len()
            ));
            refused_files += 1;
        }
    }

    let mut receipt = json::Json::new();
    receipt
        .object()
        .key("schema")
        .string("swf-cell-runtime.input-receipt/1")
        .key("probe")
        .string("probes/play_input.rs")
        .key("folder")
        .string(root.display().to_string().replace('\\', "/").as_str())
        .key("why")
        .string(
            "a synthetic fixture cannot say whether a file an exporter wrote plays, so every real \
             file is played and a refusal is its own row",
        )
        .key("counts")
        .object()
        .key("files")
        .int(files.len() as u64)
        .key("played")
        .int(played_files as u64)
        .key("refused")
        .int(refused_files as u64)
        .end_object()
        .key("files")
        .raw(&format!("[{rows}]"))
        .end_object();

    let receipt_text = receipt.finish();
    if let Err(error) = std::fs::write(&receipt_path, receipt_text) {
        eprintln!("refused receipt-unwritable: {}: {error}", receipt_path.display());
        std::process::exit(2);
    }
    println!(
        "{} of {} real file(s) played; {} refused by name",
        played_files,
        files.len(),
        refused_files
    );
    println!("receipt {} written", receipt_path.display());
}
