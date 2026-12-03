//! `swf-cell-runtime`: play an SWF file.
//!
//! The new renderer for the `swf-cell-runtime` family project, written to the
//! orchestration devkit's shape: one Rust binary, its own gate, a named refusal
//! for everything it cannot do, and a receipt for everything it can.
//!
//! ## Playability first
//!
//! The order of work is deliberate. An SWF renderer that parses every tag and
//! draws none is a validator. So the first thing that works end to end is a
//! file that opens, a display list that stages, a rasterizer that paints and a
//! PNG a person can look at. Everything else is declared against that.
//!
//! ## Ruffle as the example
//!
//! Ruffle is the reference: an `swf` parser, a `core` runtime and a render
//! backend that takes a triangle list. This crate is the same three parts at the
//! size of one session's work, with the render backend split into the cell
//! rasterizer that always runs and the devkit's `nvbridge` path that refuses
//! by name.
//!
//! ## The gates
//!
//! | gate | question | state |
//! |---|---|---|
//! | parse | does the file open, `FWS` or `CWS` | held |
//! | stage | do the tags become frames | held |
//! | paint | does the cell rasterizer paint them | held |
//! | gpu | does the Shokado module draw them on nvbridge | measured in `reports/shokado-nvbridge.json` |
//!
//! The GPU path is Shokado's: `shaders/fill.bento` is compiled by `bto-c
//! --gen=spirv` to the two modules beside it, and `probes/nvbridge_fill.c`
//! draws the tessellated fill with them on the D3D12 adapter. The cell
//! rasterizer is the fallback, and the state is read from that run's receipt
//! rather than from a constant in either project.

pub mod action;
/// The family's AVM1 runtime, vendored byte for byte from `testport1/crates/avm1`.
///
/// **This is a vendored module, not a reimplementation.** The renderer's own `script` module was a bounded stack
/// machine that refused `call-function` and every object operation, so it could not run a game's loader even when it
/// read the records correctly. `testport1/crates/avm1` is a real AVM1: values, scope chain, interpreter, function
/// calls, and an event loop. Measured before vendoring: it lowers and executes all 37 of swf1's action records (777
/// instructions) with zero refusals.
///
/// It is vendored rather than depended on because it is std-only (its declared `swf-import` dependency is never used
/// in `lib.rs`) and this crate is deliberately zero-dependency. The source digest is recorded in
/// `reports/avm1-audit.json`; a vendored copy that drifts from that digest is a defect, not an upgrade.
///
/// Writing a second interpreter here would have been the third implementation of one thing, which the family rule
/// against a second implementation forbids and which I was about to commit.
pub mod avm1;
pub mod bitmap;
pub mod display;
pub mod geom;
pub mod inflate;
pub mod json;
pub mod nvbridge;
pub mod png;
pub mod player;
pub mod stage;
pub mod stage_live;
pub mod raster;
pub mod script;
pub mod reader;
pub mod selftest;
pub mod shader;
pub mod shape;
pub mod sha256;
pub mod swf;
pub mod synthetic;
pub mod tessellate;

use geom::Rect;
use std::path::{Path, PathBuf};

/// What `play` did, which is what a receipt records.
pub struct Played {
    pub frames: usize,
    pub pngs: Vec<PathBuf>,
    pub digests: Vec<String>,
    pub reports: Vec<display::PaintReport>,
    pub missing_characters: usize,
    /// How many action instructions the movie's records ran.
    pub executed: usize,
    /// How many records refused, by name.
    pub refusals: usize,
    /// What each record's timeline answered, one row per frame that ran one.
    pub timelines: Vec<String>,
    pub report: String,
}

/// Open a movie and write one PNG per frame.
///
/// The report is the JSON a probe or a person reads, and every digest in it is
/// over the bytes on disk, so nothing in it is a recollection.
pub fn play(bytes: &[u8], output: &Path, frames: Option<usize>) -> Result<Played, swf::Refusal> {
    let movie = swf::open(bytes)?;
    // Playability does not depend on a module. A playback that refuses because
    // the GPU's shader is not SPIR-V is a frame no reader ever sees: the cell
    // path paints the same frames, and the module check belongs to the GPU run
    // (`swf-play-gpu`), which is where a draw needs it. The checkout's state is
    // still reported in the receipt, as `not measured` rather than as a refusal.
    if let Some(limit) = frames {
        if limit == 0 {
            return Err(swf::Refusal::new(
                "play-zero-frames",
                "no frame was asked for, so no frame is a result",
            ));
        }
    }

    std::fs::create_dir_all(output).map_err(|error| {
        swf::Refusal::new("output-unwritable", format!("{}: {error}", output.display()))
    })?;

    // Read once, so the receipt and the state cannot describe two runs.
    let gpu = nvbridge::measured();

    let mut count = frames
        .unwrap_or(movie.frames.len())
        .min(movie.frames.len());
    let (width, height) = movie.header.rect.pixels();
    let mut canvas = raster::Canvas::new(width, height, movie.background);

    let mut pngs = Vec::new();
    let mut digests = Vec::new();
    let mut reports = Vec::new();
    let mut missing = 0usize;
    let mut frame_rows = String::new();

    // The movie's own actions run **before its frame is painted**, so the frame
    // a `stop` names is the frame that is shown: a renderer that painted first
    // and read the timeline after would show the frame the movie holds past.
    //
    // A record that refuses is recorded **as refused** and the movie holds
    // there: painting on would show frames whose behaviour the file states in
    // an act this renderer did not perform, and a receipt that named a
    // timeline for a refused record would claim a behaviour it never ran.
    let mut timelines: Vec<String> = Vec::new();
    let mut executed = 0usize;
    let mut refusals = 0usize;
    let mut stopped_at: Option<usize> = None;
    // An init record exists only when the file states one: a row for a record
    // the movie does not carry is a claim the receipt cannot stand behind.
    if !movie.inits.is_empty() {
        let held = crate::script::run(&movie.inits, 0, movie.frames.len());
        executed += held.executed;
        let mut row = format!(
            "{{\"frame\":\"init\",\"executed\":{},\"timeline\":\"{}\"",
            held.executed,
            held.timeline.name()
        );
        if let Some(refusal) = &held.refused {
            refusals += 1;
            row.push_str(&format!(",\"refused\":{}", quote(refusal)));
        }
        row.push('}');
        timelines.push(row);
        if held.refused.is_some() {
            // The movie's behaviour is unknown, so no frame is claimed.
            count = 0;
        }
    }

    // A record that names a frame **moves the movie there**: the timeline is a
    // result the product performs, or it is not claimed at all.
    let mut frame = 0usize;
    let mut move_to: Option<usize> = None;
    // The movie's own records decide where the walk goes next: a `goto` is a
    // record the movie states, so the player performs it. A step bound here
    // was the player presuming the platform would fail, which the family's
    // "trust the platform" rule refuses.
    while frame < count {
        // A frame's record states what the movie does after that frame shows.
        if let Some(program) = movie.scripts.get(&frame) {
            let result = crate::script::run(program, frame, movie.frames.len());
            executed += result.executed;
            let refused = result.refused.clone();
            let mut row = format!(
                "{{\"frame\":{frame},\"executed\":{},\"timeline\":\"{}\"",
                result.executed,
                result.timeline.name()
            );
            if let Some(refusal) = &refused {
                refusals += 1;
                row.push_str(&format!(",\"refused\":{}", quote(refusal)));
            }
            row.push('}');
            timelines.push(row);
            if refused.is_some() {
                // The record's act was not performed, so the movie holds on
                // this frame rather than playing a behaviour never read.
                stopped_at = Some(frame);
            } else {
                match result.timeline {
                    crate::script::Timeline::Stop => stopped_at = Some(frame),
                    crate::script::Timeline::Frame(next) if next != frame && next < count => {
                        move_to = Some(next)
                    }
                    _ => {}
                }
            }
        }
        let report = display::paint(&movie, frame, &mut canvas);
        missing += report.characters_missing;

        let encoded = png::encode_rgba(canvas.width, canvas.height, &canvas.rgba);
        let path = output.join(format!("frame-{frame:04}.png"));
        std::fs::write(&path, &encoded).map_err(|error| {
            swf::Refusal::new("frame-unwritable", format!("{}: {error}", path.display()))
        })?;

        let digest = sha256::receipt_bytes(&encoded);
        if frame > 0 {
            frame_rows.push(',');
        }
        frame_rows.push_str(&format!(
            "{{\"frame\":{frame},\"png\":\"{}\",\"bytes\":{},\"digest\":\"{}\",\
             \"placements\":{},\"shapes\":{},\"sprites\":{},\"loops_painted\":{},\
             \"loops_unpainted\":{},\"characters_missing\":{},\"pixels\":{}}}",
            path.file_name()
                .map(|name| name.to_string_lossy().to_string())
                .unwrap_or_default(),
            encoded.len(),
            digest,
            report.placements,
            report.shapes_painted,
            report.sprites_painted,
            report.loops_painted,
            report.loops_unpainted,
            report.characters_missing,
            report.pixels
        ));

        pngs.push(path);
        digests.push(digest);
        reports.push(report);
        if let Some(stop) = stopped_at {
            // The movie holds here: `count` was already sized, so the loop's own
            // end is what stops the frames after this one.
            count = stop + 1;
            break;
        }
        frame = move_to.take().unwrap_or(frame + 1);
    }

    let mut report = json::Json::new();
    report
        .object()
        .key("schema")
        .string("swf-cell-runtime.play/1")
        .key("file_digest")
        .string(&sha256::receipt_bytes(bytes))
        .key("compression")
        .string(movie.header.compression.name())
        .key("version")
        .int(u64::from(movie.header.version))
        .key("stage")
        .object()
        .key("width")
        .int(u64::from(width))
        .key("height")
        .int(u64::from(height))
        .end_object()
        .key("frame_rate")
        .number(f64::from(movie.header.frame_rate))
        .key("declared_frames")
        .int(u64::from(movie.header.frame_count))
        .key("staged_frames")
        .int(movie.frames.len() as u64)
        .key("played_frames")
        .int(count as u64)
        .key("action_records")
        .int(movie.script_records as u64)
        .key("action_instructions_executed")
        .int(executed as u64)
        .key("action_refusals")
        .int(refusals as u64)
        .key("timelines")
        .raw(&format!("[{}]", timelines.join(",")))
        .key("body_bytes")
        .int(movie.body_bytes as u64)
        .key("inflated_bytes")
        .int(movie.inflated_bytes as u64)
        .key("shapes")
        .int(movie.shapes.len() as u64)
        .key("sprites")
        .int(movie.sprites.len() as u64)
        .key("labels")
        .strings(&movie.labels.iter().map(String::as_str).collect::<Vec<_>>())
        .key("unsupported")
        .object();
    for (code, times) in &movie.unsupported {
        report.key(code).int(*times as u64);
    }
    report.end_object().key("unknown_tags").object();
    for (code, times) in &movie.unknown_tags {
        report.key(&code.to_string()).int(*times as u64);
    }
    report
        .end_object()
        .key("characters_missing")
        .int(missing as u64)
        .key("nvbridge")
        .object()
        .key("join")
        .string(nvbridge::JOIN)
        .key("state")
        .string(nvbridge::state_name(&gpu))
        .key("receipt")
        .string(nvbridge::RECEIPT)
        .key("rendered")
        .bool(gpu.as_ref().map(|run| run.rendered).unwrap_or(false))
        .end_object()
        .key("frames")
        .raw(&format!("[{frame_rows}]"))
        .end_object();
    let report = report.finish();

    Ok(Played {
        frames: count,
        pngs,
        digests,
        reports,
        missing_characters: missing,
        executed,
        refusals,
        timelines,
        report,
    })
}

/// A refusal's text, as a JSON string: its own words can carry quotes or a
/// backslash, and one quote in a receipt makes the receipt unreadable.
fn quote(text: &str) -> String {
    let mut out = String::with_capacity(text.len() + 2);
    out.push('"');
    for character in text.chars() {
        match character {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            other => out.push(other),
        }
    }
    out.push('"');
    out
}

/// The story a person reads, which the JSON receipt stands behind.
pub fn summary(movie: &swf::Movie) -> String {
    let (width, height) = movie.header.rect.pixels();
    let mut lines = Vec::new();
    lines.push(format!(
        "{} v{} {}x{} at {} fps, {} declared frame(s), {} staged",
        movie.header.compression.name(),
        movie.header.version,
        width,
        height,
        movie.header.frame_rate,
        movie.header.frame_count,
        movie.frames.len()
    ));
    lines.push(format!(
        "{} shape(s), {} sprite(s), {} body byte(s) inflated to {}",
        movie.shapes.len(),
        movie.sprites.len(),
        movie.body_bytes,
        movie.inflated_bytes
    ));
    if !movie.labels.is_empty() {
        lines.push(format!("labels {:?}", movie.labels));
    }
    if !movie.unsupported.is_empty() {
        let named: Vec<String> = movie
            .unsupported
            .iter()
            .map(|(code, times)| format!("{code} x{times}"))
            .collect();
        lines.push(format!("read and not played: {}", named.join(", ")));
    }
    if !movie.unknown_tags.is_empty() {
        let named: Vec<String> = movie
            .unknown_tags
            .iter()
            .map(|(code, times)| format!("{code} x{times}"))
            .collect();
        lines.push(format!("unknown tags: {}", named.join(", ")));
    }
    lines.join("\n")
}

/// `info`: the header and the counts, with no frame painted.
pub fn info(bytes: &[u8]) -> Result<String, swf::Refusal> {
    let movie = swf::open(bytes)?;
    Ok(summary(&movie))
}

/// The stage size of a movie, for a caller that only wants the canvas.
pub fn stage_of(movie: &swf::Movie) -> (u32, u32) {
    movie.header.rect.pixels()
}

/// The stage rectangle a movie declares.
pub fn rect_of(movie: &swf::Movie) -> Rect {
    movie.header.rect
}
