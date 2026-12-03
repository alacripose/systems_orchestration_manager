//! The kept probe: play a movie and write the receipt, with digests.
//!
//! A probe is a kept Rust file under `probes/`, not a Python script, and it
//! states what was attempted and what was measured so the diff shows what
//! happened. Nothing here is deleted.
//!
//! It writes two things:
//!
//!     reports/frames/frame-0000.png ... one PNG per frame, so a frame can be
//!                                         looked at rather than described
//!     reports/play-receipt.json        the digests, counts and refusals
//!
//! The last line it prints is the receipt's own digest, so a caller can check
//! the file it just wrote without reading it back.

use std::path::PathBuf;
use std::process::ExitCode;
use swf_cell_runtime::{json, selftest, sha256, synthetic};

fn main() -> ExitCode {
    let root = std::env::args()
        .nth(1)
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("reports"));

    let frames_dir = root.join("frames");
    let receipt_path = root.join("play-receipt.json");

    if let Err(error) = std::fs::create_dir_all(&frames_dir) {
        eprintln!("refused output-unwritable: {}: {error}", frames_dir.display());
        return ExitCode::from(2);
    }

    // Two files, so the probe measures both compression paths rather than the
    // one that happens to be built first.
    let plain = synthetic::playable();
    let compressed = synthetic::playable_compressed(false);

    let mut rows = String::new();
    let mut all_played = true;
    // Read once, so the receipt's state and its backend are one run's.
    let measured = swf_cell_runtime::nvbridge::measured();
    let mut first_digest = String::new();

    for (label, bytes) in [("FWS", &plain), ("CWS", &compressed)] {
        let output = frames_dir.join(label.to_lowercase());
        let played = match swf_cell_runtime::play(bytes, &output, None) {
            Ok(played) => played,
            Err(refusal) => {
                eprintln!("refused {label}: {refusal}");
                return ExitCode::from(2);
            }
        };
        if first_digest.is_empty() {
            first_digest = played.digests.first().cloned().unwrap_or_default();
        }
        if label != "FWS" {
            // The compressed file must produce byte-identical frames, or the
            // compression path changed what the movie is.
            if played.digests != {
                let mut reference = Vec::new();
                for index in 0..played.frames {
                    let path = frames_dir.join("fws").join(format!("frame-{index:04}.png"));
                    match std::fs::read(&path) {
                        Ok(bytes) => reference.push(sha256::receipt_bytes(&bytes)),
                        Err(error) => {
                            eprintln!("refused frame-unreadable: {}: {error}", path.display());
                            all_played = false;
                            break;
                        }
                    }
                }
                reference
            } {
                all_played = false;
            }
        }

        let mut frame_rows = String::new();
        for (index, digest) in played.digests.iter().enumerate() {
            if index > 0 {
                frame_rows.push(',');
            }
            let report = &played.reports[index];
            frame_rows.push_str(&format!(
                "{{\"frame\":{index},\"digest\":\"{digest}\",\"placements\":{},\
                 \"shapes\":{},\"loops_painted\":{},\"loops_unpainted\":{},\
                 \"characters_missing\":{},\"pixels\":{}}}",
                report.placements,
                report.shapes_painted,
                report.loops_painted,
                report.loops_unpainted,
                report.characters_missing,
                report.pixels
            ));
        }

        rows.push_str(&format!(
            "{{\"file\":\"{label}\",\"digest\":\"{}\",\"frames\":{},\"missing\":{},\
             \"frames_detail\":[{frame_rows}]}}",
            sha256::receipt_bytes(bytes),
            played.frames,
            played.missing_characters
        ));
        if label == "FWS" {
            rows.push(',');
        }
    }

    let selftest_rows = selftest::rows();
    let refused: Vec<&str> = selftest_rows
        .iter()
        .filter(|row| !row.held)
        .map(|row| row.check)
        .collect();
    let held = selftest_rows.len() - refused.len();
    let mut refusals = String::new();
    for (index, check) in refused.iter().enumerate() {
        if index > 0 {
            refusals.push(',');
        }
        refusals.push_str(&format!("\"{check}\""));
    }

    let mut receipt = json::Json::new();
    receipt
        .object()
        .key("schema")
        .string("swf-cell-runtime.play-receipt/1")
        .key("probe")
        .string("probes/play_receipt.rs")
        .key("why")
        .string(
            "playability is a measurement, so the probe plays two movies and \
             records the digest of every frame it produced",
        )
        .key("files")
        .raw(&format!("[{rows}]"))
        .key("selftest")
        .object()
        .key("held")
        .int(held as u64)
        .key("total")
        .int(selftest_rows.len() as u64)
        .key("refused")
        .raw(&format!("[{refusals}]"))
        .end_object()
        .key("cws_matches_fws")
        .bool(all_played)
        .key("first_frame")
        .string(&first_digest)
        .key("nvbridge")
        .object()
        .key("join")
        .string(swf_cell_runtime::nvbridge::JOIN)
        .key("state")
        .string(swf_cell_runtime::nvbridge::state_name(&measured))
        .key("receipt")
        .string(swf_cell_runtime::nvbridge::RECEIPT)
        .key("rendered")
        .bool(measured.as_ref().map(|run| run.rendered).unwrap_or(false))
        // The frame's backend and the draw's backend are two facts: the GPU
        // draw ran with Shokado's modules and its frame cannot be read back on
        // this driver, so the frame a reader opens is the cell path's.
        .key("frame_backend")
        .string("cell-rasterizer")
        .key("draw_backend")
        .string(match &measured {
            Ok(run) if run.submitted => "shokado-spirv-on-nvbridge",
            _ => "not-measured",
        })
        .end_object();

    // The report the `play` path builds, so the receipt carries it too rather
    // than only the probe's own summary.
    let report = match swf_cell_runtime::play(&plain, &frames_dir.join("report"), None) {
        Ok(played) => played.report,
        Err(refusal) => {
            eprintln!("refused report: {refusal}");
            return ExitCode::from(2);
        }
    };
    receipt
        .key("play_report_digest")
        .string(&sha256::receipt_bytes(report.as_bytes()))
        .end_object();
    let receipt = receipt.finish();

    match std::fs::write(&receipt_path, &receipt) {
        Ok(()) => {
            println!("wrote {}", receipt_path.display());
            println!("frames in {}", frames_dir.display());
            println!("selftest {held}/{} held", selftest_rows.len());
            println!("cws matches fws {all_played}");
            println!("{}", sha256::receipt_bytes(receipt.as_bytes()));
            if held == selftest_rows.len() && all_played {
                ExitCode::SUCCESS
            } else {
                ExitCode::from(2)
            }
        }
        Err(error) => {
            eprintln!(
                "refused receipt-unwritable: {}: {error}",
                receipt_path.display()
            );
            ExitCode::from(2)
        }
    }
}
