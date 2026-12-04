//! Play one real SWF frame by frame and record whether the movie advances.
//!
//! This is the instrument for the question a receipt of totals cannot answer: whether the frames the
//! player reports are *different frames* or one frame painted N times. A run that paints the same image
//! every frame and a run that plays a movie look identical in a total, and they are not the same result.
//!
//! Each frame's row carries what the staged frame holds (its placements, which are the tags that frame
//! is built from), what the cell rasterizer painted, and the digest of the pixels. Progression is the
//! claim that those rows move: more than one frame, more than one distinct image, and a placement count
//! that changes or a timeline record that ran. If nothing moves the probe prints `progressed: false`
//! and exits `1`, because a stub is a finding and not a pass.
//!
//! The GPU path is asked through the devkit's `nvbridge` record: `check_claim` refuses a claim that
//! names no measurement, and the state reported is the devkit's own word for the path.
//!
//! Run: `cargo run --offline --bin swf-play-progress -- "input/MSA2 Rainbow.swf" 24`
use std::path::PathBuf;

/// The build this probe is, emitted by `build.rs` at compile time: a receipt names the tree that wrote
/// it, so a table can never cite a receipt of a build that no longer exists without saying so.
const PROBE_BUILD: &str = env!("SWF_BUILD_ID");

use swf_cell_runtime::{nvbridge, sha256, swf};

fn main() {
    let mut args = std::env::args().skip(1);
    let file = args.next().unwrap_or_else(|| "input/MSA2 Rainbow.swf".to_string());
    let cap: usize = args.next().and_then(|n| n.parse().ok()).unwrap_or(24);
    // One receipt per file and cap, so a refused movie cannot overwrite the receipt a documented run wrote.
    // The name is derived from the file's own path, for the reason the frames directory is: last writer wins is
    // how a receipt and the run it names come apart.
    let slug: String = file
        .chars()
        .map(|c| if c.is_ascii_alphanumeric() { c.to_ascii_lowercase() } else { '-' })
        .collect::<String>()
        .trim_matches('-')
        .to_string();
    let receipt = args.next().map(PathBuf::from).unwrap_or_else(|| {
        PathBuf::from(format!("reports/playback-progress/{slug}-{cap}.json"))
    });
    // The frames' PNGs are intermediate renders, not receipts: the corpus run keeps them outside the
    // project so 39 files do not leave tens of thousands of images in the repository.
    let frames_dir = args
        .next()
        .map(PathBuf::from)
        // The temporary frames belong in the machine's temporary folder: a default under
        // `reports/` left 680 MB of intermediate PNGs inside the repository.
        .unwrap_or_else(|| std::env::temp_dir().join("swf-frames/progress"));

    let bytes = match std::fs::read(&file) {
        Ok(bytes) => bytes,
        Err(error) => {
            eprintln!("refused playback-file-unreadable: {file}: {error}");
            std::process::exit(2);
        }
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            eprintln!("refused playback-open-refused: {refusal}");
            std::process::exit(2);
        }
    };
    let (width, height) = movie.header.rect.pixels();
    println!(
        "movie {file} {} v{} {}x{} at {} fps, {} declared frame(s), {} staged, {} body byte(s)",
        movie.header.compression.name(),
        movie.header.version,
        width,
        height,
        movie.header.frame_rate,
        movie.header.frame_count,
        movie.frames.len(),
        movie.body_bytes
    );

    let output = frames_dir;
    let played = match swf_cell_runtime::play(&bytes, &output, Some(cap)) {
        Ok(played) => played,
        Err(refusal) => {
            eprintln!("refused playback-refused: {refusal}");
            std::process::exit(2);
        }
    };

    let mut rows = Vec::new();
    let mut digests = std::collections::BTreeSet::new();
    let mut staged = std::collections::BTreeSet::new();
    for (frame, digest) in played.digests.iter().enumerate() {
        let report = &played.reports[frame];
        let tags = movie.frames.get(frame).map(|frame| frame.placements.len()).unwrap_or(0);
        digests.insert(digest.as_str());
        staged.insert(tags);
        println!(
            "frame {frame:02} tags {tags:3} placements {:3} shapes {:3} sprites {:3} loops {} \
             pixels {:6} digest {}",
            report.placements,
            report.shapes_painted,
            report.sprites_painted,
            report.loops_painted,
            report.pixels,
            &digest[..16.min(digest.len())]
        );
        rows.push(format!(
            "{{\"frame\":{frame},\"tag_placements\":{tags},\"placements\":{},\"shapes\":{},\
             \"sprites\":{},\"loops_painted\":{},\"loops_unpainted\":{},\"pixels\":{},\
             \"characters_missing\":{},\"digest\":\"{digest}\"}}",
            report.placements,
            report.shapes_painted,
            report.sprites_painted,
            report.loops_painted,
            report.loops_unpainted,
            report.pixels,
            report.characters_missing
        ));
    }
    for row in played.timelines.iter() {
        println!("timeline {row}");
    }

    // The devkit's record is asked, not guessed: a claim naming no measurement is refused by name,
    // and the state reported for the path is the devkit's own word for the draw stage.
    let draw = match nvbridge::check_claim("build a graphics pipeline and submit", nvbridge::RECEIPT) {
        Ok(state) => state,
        Err(code) => {
            eprintln!("refused {code}");
            std::process::exit(2);
        }
    };
    let readback =
        nvbridge::check_claim("read the frame back with vkCmdCopyImageToBuffer", nvbridge::RECEIPT)
            .unwrap_or("refused");
    // The state is the *record's* state, not this run's: this run paints on the cell rasterizer, and a
    // run on Windows cannot draw on the GPU at all. Naming the receipt beside the state is what keeps the
    // two claims apart instead of folding one into the other.
    let record = nvbridge::measured();
    let state = nvbridge::state_name(&record);
    let rendered = match &record {
        Ok(run) => run.rendered,
        Err(_) => false,
    };
    println!(
        "nvbridge record {} draw {draw}, readback {readback}, state {state}, rendered {rendered} \
         ({} at {}); this run paints on the cell rasterizer, not on the GPU",
        nvbridge::RECEIPT,
        nvbridge::ADAPTER,
        nvbridge::DEVICE_NODE
    );

    // Progression: more than one frame, more than one image, **and** a staged frame that is not constant.
    // A movie whose first N frames are one image does not advance over those N frames, and an `executed` count
    // on its own is not a frame that moved: the first version accepted `executed > 0` in place of a changed
    // staged frame, so one image painted N times passed. Both counts have to move.
    let frames = played.digests.len();
    let progressed = frames > 1 && digests.len() > 1 && staged.len() > 1;
    println!(
        "frames {frames}, distinct images {}, distinct tag counts {}, instructions {}, refused records {}",
        digests.len(),
        staged.len(),
        played.executed,
        played.refusals
    );
    println!(
        "progressed {progressed}: {}",
        if progressed {
            "the frames differ, so playback advances"
        } else {
            "the frames are one image, so these frames do not advance"
        }
    );

    let body = format!(
        "{{\"build\":\"{build}\",\"schema\":\"swf-cell-runtime.playback-progress/1\",\"file\":\"{file}\",\
         \"file_digest\":\"{}\",\"frame_cap\":{cap},\"frames\":{frames},\
         \"declared_frames\":{},\"staged_frames\":{},\"distinct_images\":{},\
         \"distinct_tag_counts\":{},\"instructions\":{},\"refused_records\":{},\"playhead_loops\":{},\
         \"missing_characters\":{},\"width\":{width},\"height\":{height},\
         \"nvbridge\":{{\"draw\":\"{draw}\",\"readback\":\"{readback}\",\"state\":\"{}\",\
         \"adapter\":\"{}\",\"device_node\":\"{}\"}},\"progressed\":{progressed},\
         \"frames_rows\":[{}],\"timelines\":[{}]}}",
        sha256::receipt_bytes(&bytes),
        movie.header.frame_count,
        movie.frames.len(),
        digests.len(),
        staged.len(),
        played.executed,
        played.refusals,
        played.playhead_loops,
        played.missing_characters,
        nvbridge::state_name(&nvbridge::measured()),
        nvbridge::ADAPTER,
        nvbridge::DEVICE_NODE,
        rows.join(","),
        played.timelines.iter().map(|row| format!("{row}")).collect::<Vec<_>>().join(","),
        build = PROBE_BUILD
    );
    let body_digest = sha256::receipt_bytes(body.as_bytes());
    if let Err(error) = std::fs::create_dir_all(receipt.parent().unwrap_or(&PathBuf::from("."))) {
        eprintln!("refused receipt-unwritable: {}: {error}", receipt.display());
        std::process::exit(2);
    }
    if let Err(error) = std::fs::write(&receipt, &body) {
        eprintln!("refused receipt-unwritable: {}: {error}", receipt.display());
        std::process::exit(2);
    }
    let path = std::path::absolute(&receipt).unwrap_or_else(|_| receipt.clone());
    println!("receipt {} sha256 {body_digest}", path.display());
    if !progressed {
        std::process::exit(1);
    }
}
