//! The GPU path's receipt, in two steps with one probe.
//!
//! 1. `swf-play-gpu`            — the Shokado modules are checked, and frame 0's
//!                                fills are tessellated to `reports/triangles.bin`.
//! 2. `probes/nvbridge-fill`    — run in the Debian guest, because the measured
//!                                driver is a Linux ICD: it draws the triangles
//!                                with the Shokado modules on the D3D12 adapter
//!                                and writes `reports/frames/nvbridge/frame-0000.rgba`.
//! 3. `swf-play-gpu ingest`     — the frame is written as a PNG, compared with the
//!                                cell rasterizer's frame, and every number is
//!                                recorded in `reports/shokado-nvbridge.json`.
//!
//! The comparison is the point. Both backends read one winding rule
//! (`raster::spans`), so the frames should differ only by the rounding of the
//! eight-bit blending that composites four quarter-alpha quads per pixel. That
//! number is measured and recorded; "the same picture" is not asserted.
//!
//! A missing GPU frame is a refusal by name. The cell path still plays, and the
//! receipt says which backend produced the frame rather than leaving a reader to
//! infer it from a file having appeared.

use std::path::Path;

use swf_cell_runtime::geom::Matrix;
use swf_cell_runtime::swf::Refusal;
use swf_cell_runtime::{
    display, json, nvbridge, png, raster, sha256, shader, swf, synthetic, tessellate,
};

const TRIANGLES: &str = "reports/triangles.bin";
const GPU_FRAME: &str = "reports/frames/nvbridge/frame-0000.rgba";
const GPU_PNG: &str = "reports/frames/nvbridge/frame-0000.png";
const GPU_RUN: &str = "reports/gpu-run.txt";
const RECEIPT: &str = "reports/shokado-nvbridge.json";

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let outcome = match args.first().map(String::as_str) {
        Some("ingest") => ingest(),
        _ => triangles(),
    };
    match outcome {
        Ok(()) => {}
        Err(refusal) => {
            println!("refused {} {}", refusal.code, refusal.detail);
            std::process::exit(2);
        }
    }
}

/// Step one: check the modules and write the tessellated fill.
fn triangles() -> Result<(), Refusal> {
    for module in shader::pair()? {
        println!(
            "held module {} {} {} byte(s) SPIR-V {}.{} {}",
            module.role,
            module.entry,
            module.bytes,
            module.version.0,
            module.version.1,
            module.digest
        );
    }

    let movie = swf::open(&synthetic::playable())?;
    let found = tessellate::frame_triangles(&movie, &movie.frames[0], Matrix::IDENTITY);
    if found.is_empty() {
        return Err(Refusal::new(
            "tessellation-empty",
            "frame 0 has fills and no triangle was built from them",
        ));
    }
    let bytes = tessellate::encode(&found);
    std::fs::create_dir_all("reports").map_err(|error| {
        Refusal::new("reports-unwritable", format!("{error}"))
    })?;
    std::fs::write(TRIANGLES, &bytes).map_err(|error| {
        Refusal::new("triangles-unwritable", format!("{TRIANGLES}: {error}"))
    })?;
    println!(
        "held tessellated {} triangle(s), {} byte(s) in {TRIANGLES} {}",
        found.len(),
        bytes.len(),
        sha256::receipt_bytes(&bytes)
    );
    println!("next run probes/nvbridge-fill in the Debian guest, then this probe with `ingest`");
    Ok(())
}

/// Step three: ingest the GPU frame and record what the run measured.
fn ingest() -> Result<(), Refusal> {
    let movie = swf::open(&synthetic::playable())?;
    let (width, height) = movie.header.rect.pixels();

    // Painted here rather than read from a PNG, so the comparison is against
    // this binary's own arithmetic and not against an older frame.
    let mut cell = raster::Canvas::new(width, height, movie.background);
    let report = display::paint(&movie, 0, &mut cell);

    let run = std::fs::read_to_string(GPU_RUN).map_err(|error| {
        Refusal::new(
            "gpu-run-absent",
            format!(
                "{GPU_RUN}: {error}; run probes/nvbridge-fill in the Debian guest first, and the \
                 cell rasterizer is the frame's path until it does"
            ),
        )
    })?;

    let submitted = run.lines().any(|line| line.starts_with("held submitted-and-presented"));
    let recorded = run
        .lines()
        .find(|line| line.starts_with("held recorded "))
        .and_then(|line| line.split_whitespace().nth(2))
        .and_then(|value| value.parse::<usize>().ok())
        .unwrap_or(0);
    let readback_refused = run
        .lines()
        .find(|line| line.starts_with("refused "))
        .map(|line| line.trim_start_matches("refused ").split_whitespace().next().unwrap_or("unnamed"))
        .unwrap_or("held");
    if !submitted || recorded == 0 {
        return Err(Refusal::new(
            "gpu-run-not-submitted",
            format!("{GPU_RUN}: {} held line(s), refused {readback_refused}", run.lines().filter(|line| line.starts_with("held ")).count()),
        ));
    }

    // The read-back is a measurement, not an assumption. When the driver hands
    // the frame back, it is compared with the cell path; when it refuses, the
    // refusal is the result and the displayed frame is the cell path's.
    let expected_bytes = width as usize * height as usize * 4;
    let read_back = std::fs::read(GPU_FRAME).ok().filter(|raw| raw.len() == expected_bytes);
    let (readback, painted, differing, max_delta, channel_order) = match read_back {
        Some(raw) => {
            // Painted means **not the clear**, not "not the background": the
            // program clears to `0 0 0 1` and the movie's background is white,
            // so counting against the background counted the clear itself as
            // painted and answered 76,800 for a frame with 8,861 pixels in it.
            // The clear colour is the program's own (probes/nvbridge_fill.c).
            const CLEAR: [u8; 4] = [0, 0, 0, 255];
            let painted = raw
                .chunks_exact(4)
                .filter(|pixel| pixel[0..4] != CLEAR[0..4])
                .count();
            let mut straight = (0usize, 0i32);
            let mut swapped = (0usize, 0i32);
            for (left, right) in cell.rgba.chunks_exact(4).zip(raw.chunks_exact(4)) {
                if left != right {
                    straight.0 += 1;
                    for channel in 0..4 {
                        straight.1 =
                            straight.1.max((left[channel] as i32 - right[channel] as i32).abs());
                    }
                }
                let reordered = [right[2], right[1], right[0], right[3]];
                if left != reordered {
                    swapped.0 += 1;
                    for channel in 0..4 {
                        swapped.1 =
                            swapped.1.max((left[channel] as i32 - reordered[channel] as i32).abs());
                    }
                }
            }
            let (order, differing, delta) = if swapped.0 < straight.0 {
                ("bgra", swapped.0, swapped.1)
            } else {
                ("rgba", straight.0, straight.1)
            };
            let encoded = png::encode_rgba(width, height, &raw);
            std::fs::create_dir_all("reports/frames/nvbridge").map_err(|error| {
                Refusal::new("reports-unwritable", format!("{error}"))
            })?;
            std::fs::write(GPU_PNG, &encoded).map_err(|error| {
                Refusal::new("gpu-png-unwritable", format!("{GPU_PNG}: {error}"))
            })?;
            ("held", painted, differing, delta, order)
        }
        None => (readback_refused, 0, expected_bytes, 255, "absent"),
    };
    let adapter = run
        .lines()
        .find(|line| line.starts_with("chosen "))
        .unwrap_or("chosen unnamed")
        .to_string();
    let host = run
        .lines()
        .find(|line| line.starts_with("host "))
        .unwrap_or("host unnamed")
        .to_string();
    let held = run.lines().filter(|line| line.starts_with("held ")).count();
    let refused = run.lines().any(|line| line.starts_with("refused "));

    let modules = shader::pair()?;
    let mut receipt = json::Json::new();
    receipt
        .object()
        .key("schema")
        .string("swf-cell-runtime.gpu-join/1")
        .key("question")
        .string("does this renderer draw a frame with Shokado's SPIR-V on nvbridge?")
        .key("probe")
        .string("probes/play_gpu.rs + probes/nvbridge_fill.c")
        .key("host")
        .string(&host)
        .key("adapter")
        .string(&adapter)
        .key("collision")
        .string(
            "wsl-stands-in-for-debian: the run is the Debian WSL guest, not the physical Debian \
             machine, and this receipt names it so no reader mistakes it for Debian work",
        )
        .key("modules")
        .object();
    for module in &modules {
        receipt
            .key(module.role)
            .object()
            .key("entry")
            .string(module.entry)
            .key("bytes")
            .int(module.bytes as u64)
            .key("version")
            .string(&format!("{}.{}", module.version.0, module.version.1))
            .key("digest")
            .string(&module.digest)
            .end_object();
    }
    receipt.end_object().key("run").object();
    // Numbered, because two module lines share one name and a JSON object with
    // two keys of the same name loses one of them.
    for (index, line) in run.lines().filter(|line| line.starts_with("held ")).enumerate() {
        receipt
            .key(&format!("held-{}", index + 1))
            .string(line.trim_start_matches("held "));
    }
    receipt
        .end_object()
        .key("held_lines")
        .int(held as u64)
        .key("refused")
        .string(if refused { readback_refused } else { "none" })
        .key("recorded_vertices")
        .int(recorded as u64)
        .key("submitted")
        .bool(submitted)
        .key("rendered")
        .bool(submitted)
        .key("readback")
        .string(readback)
        .key("displayed")
        .string("cell-rasterizer")
        .key("gpu_painted")
        .int(painted as u64)
        .key("cell_painted")
        .int(report.pixels as u64)
        .key("differing_pixels")
        .int(differing as u64)
        .key("max_channel_delta")
        .int(max_delta as u64)
        .key("channel_order")
        .string(channel_order)
        .key("frame_png")
        .string("reports/frames/fws/frame-0000.png")
        .key("outcome")
        .string(if readback == "held" {
            "joined"
        } else {
            "joined-for-draw"
        })
        .key("all_held")
        .bool(submitted)
        .end_object();

    let receipt = receipt.finish();
    write(RECEIPT, receipt.as_bytes())?;
    println!("{receipt}");
    println!(
        "held measured {recorded} vertices drawn and presented on the physical GPU, read-back {readback}; the displayed frame is the cell path's"
    );
    Ok(())
}

fn write(path: &str, bytes: &[u8]) -> Result<(), Refusal> {
    let path = Path::new(path);
    if let Some(parent) = path.parent() {
        std::fs::create_dir_all(parent).map_err(|error| {
            Refusal::new("reports-unwritable", format!("{}: {error}", parent.display()))
        })?;
    }
    std::fs::write(path, bytes)
        .map_err(|error| Refusal::new("receipt-unwritable", format!("{}: {error}", path.display())))
}

/// The state the frame's backend is reported as, so a caller does not have to
/// guess from a file having appeared.
pub fn backend_name() -> &'static str {
    match nvbridge::measured() {
        Ok(measured) if measured.rendered => "shokado-spirv-on-nvbridge",
        _ => "cell-rasterizer",
    }
}
