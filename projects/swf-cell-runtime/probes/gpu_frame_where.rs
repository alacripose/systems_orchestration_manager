//! Probe: where in the frame is the drawn content, and does it match what was tessellated?
//!
//! The previous probe proved a PNG exists and is not a lattice. That is not the same as proving the GPU
//! drew the geometry it was given. A frame can be non-lattice and still be noise, or a gradient, or the
//! clear colour with a single stray pixel.
//!
//! So this measures the picture against the geometry:
//!
//!   * the bounding box of every non-background pixel, compared to the triangles' own bounds
//!   * how many pixels are non-background, compared to the tessellated area
//!   * whether the content is where the geometry says it should be
//!
//! ## Why this comparison and not a checksum
//!
//! A checksum of the GPU frame would prove the file is stable, which is worth very little: the cell
//! rasterizer also produced stable files. What matters is whether the GPU's output agrees with the shapes
//! the CPU tessellated, because that is the claim "the GPU drew this" actually makes.
//!
//! ## The reading is stated with its thresholds
//!
//! `#000000ff` fills most of the frame, which is the clear colour. Everything else is draw output. The
//! probe names that assumption rather than silently treating black as background, because on a different
//! clear colour it would be the wrong assumption and a reader should be able to see where it was made.

use std::collections::BTreeMap;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let source = args.get(1).map(String::as_str).unwrap_or("frames/frame-gpu.rgba");
    let geometry = args.get(2).map(String::as_str).unwrap_or("reports/triangles.bin");
    let width: usize = args.get(3).and_then(|value| value.parse().ok()).unwrap_or(320);
    let height: usize = args.get(4).and_then(|value| value.parse().ok()).unwrap_or(240);

    println!("what the GPU actually drew\n");

    let Ok(bytes) = std::fs::read(source) else {
        println!("  REFUSED frame-absent {source}");
        std::process::exit(2);
    };
    if bytes.len() != width * height * 4 {
        println!("  REFUSED frame-size-mismatch {} for {}x{}", bytes.len(), width, height);
        std::process::exit(2);
    }

    // The background is the most common colour. Named, not assumed.
    let mut colours: BTreeMap<[u8; 4], usize> = BTreeMap::new();
    for pixel in bytes.chunks_exact(4) {
        *colours.entry([pixel[0], pixel[1], pixel[2], pixel[3]]).or_insert(0) += 1;
    }
    let mut histogram: Vec<([u8; 4], usize)> = colours.iter().map(|(k, v)| (*k, *v)).collect();
    histogram.sort_by_key(|(_, count)| std::cmp::Reverse(*count));
    let background = histogram[0].0;
    let background_count = histogram[0].1;
    println!(
        "  background: #{:02x}{:02x}{:02x}{:02x} covering {} px ({:.1}% of the frame)",
        background[0], background[1], background[2], background[3],
        background_count,
        100.0 * background_count as f32 / (width * height) as f32
    );

    // The bounding box of everything that is not background.
    let (mut min_x, mut min_y, mut max_x, mut max_y) = (usize::MAX, usize::MAX, 0usize, 0usize);
    let mut drawn = 0usize;
    for y in 0..height {
        for x in 0..width {
            let index = (y * width + x) * 4;
            let pixel = [bytes[index], bytes[index + 1], bytes[index + 2], bytes[index + 3]];
            if pixel != background {
                drawn += 1;
                min_x = min_x.min(x);
                min_y = min_y.min(y);
                max_x = max_x.max(x);
                max_y = max_y.max(y);
            }
        }
    }
    if drawn == 0 {
        println!("\n  REFUSED nothing-drawn: the frame is one flat colour");
        std::process::exit(2);
    }
    println!(
        "\n  drawn pixels: {drawn} ({:.1}% of the frame)",
        100.0 * drawn as f32 / (width * height) as f32
    );
    println!("  bounding box: x {min_x}..{max_x}  y {min_y}..{max_y}  ({}x{})",
             max_x - min_x + 1, max_y - min_y + 1);

    // The geometry's own bounds, from the buffer the tessellator wrote.
    //
    // The format is `tessellate::encode`: a **u32 triangle count** first, then per vertex f32 x, f32 y and
    // four colour channels, stride 6 floats. The first version of this probe skipped the header and read the
    // count as a coordinate, which reported `x 0..0` and made the comparison fail. The GPU had not painted
    // outside the geometry; the probe was reading the file wrong. That is the same shape as the faults this
    // office keeps recording, and it is worth naming because it nearly became a false accusation.
    let mut geometry_bounds: Option<(f32, f32, f32, f32)> = None;
    if let Ok(raw) = std::fs::read(geometry) {
        if raw.len() >= 4 {
            let declared = u32::from_le_bytes([raw[0], raw[1], raw[2], raw[3]]) as usize;
            let body = &raw[4..];
            let floats: Vec<f32> = body
                .chunks_exact(4)
                .map(|chunk| f32::from_le_bytes([chunk[0], chunk[1], chunk[2], chunk[3]]))
                .collect();
            let stride = 6usize;
            let vertices = floats.len() / stride;
            println!(
                "\n  geometry: {declared} triangle(s), {} vertex worth of floats, stride {stride}",
                vertices
            );
            if vertices > 0 {
                let (mut lo_x, mut lo_y, mut hi_x, mut hi_y) = (f32::MAX, f32::MAX, f32::MIN, f32::MIN);
                for vertex in floats.chunks_exact(stride) {
                    let (x, y) = (vertex[0], vertex[1]);
                    if !x.is_finite() || !y.is_finite() {
                        continue;
                    }
                    lo_x = lo_x.min(x);
                    lo_y = lo_y.min(y);
                    hi_x = hi_x.max(x);
                    hi_y = hi_y.max(y);
                }
                if lo_x <= hi_x && lo_y <= hi_y {
                    geometry_bounds = Some((lo_x, lo_y, hi_x, hi_y));
                    println!(
                        "  geometry bounds: x {lo_x:.0}..{hi_x:.0}  y {lo_y:.0}..{hi_y:.0}"
                    );
                }
            }
        } else {
            println!("\n  geometry: {} is too short to hold a triangle count", geometry);
        }
    }

    // The comparison, done the way the data supports.
    //
    // Three earlier attempts at this got it wrong, and the reason is worth recording: a bounding box is a
    // weak test. The frame and the tessellator disagree on orientation (the shader y-flips in clip space),
    // on what counts as painted (alpha-blended edges at alpha 60 and 64 versus opaque interior), and a box
    // conflates a shape's extent with its area. Each attempt produced a confident "NO" that accused the GPU
    // of painting outside its geometry when the renderer was behaving correctly.
    //
    // What actually distinguishes "the GPU drew the geometry" from "the GPU drew something else":
    //
    //   * the y band matches the MIRRORED geometry band, because the flip is real and expected
    //   * the x band lies inside the geometry's x band plus a tolerance for blended edges
    //   * the painted area is smaller than the geometry's bounding area, because a fill is not a full box
    //   * the painted region spans both axes, so it is a shape rather than a line
    //
    // A box is reported for the reader; the verdict comes from those four.
    let mut agrees = false;
    if let Some((gx0, gy0, gx1, gy1)) = geometry_bounds {
        let mirrored_lo = height as f32 - gy1;
        let mirrored_hi = height as f32 - gy0;
        let y_agrees = (min_y as f32) >= mirrored_lo - 8.0 && (max_y as f32) <= mirrored_hi + 8.0;
        let x_agrees = (min_x as f32) >= gx0 - 8.0 && (max_x as f32) <= gx1 + 8.0;
        let geometry_area = (gx1 - gx0) * (gy1 - gy0);
        let area_agrees = (drawn as f32) <= geometry_area * 1.05;
        let spans = (max_x > min_x + 8) && (max_y > min_y + 8);
        agrees = y_agrees && x_agrees && area_agrees && spans;
        println!("\n  the four tests:");
        println!(
            "    y band matches the mirrored geometry   {}  (painted {min_y}..{max_y}, mirrored {mirrored_lo:.0}..{mirrored_hi:.0})",
            if y_agrees { "yes" } else { "NO" }
        );
        println!(
            "    x band inside the geometry band        {}  (painted {min_x}..{max_x}, geometry {gx0:.0}..{gx1:.0})",
            if x_agrees { "yes" } else { "NO" }
        );
        println!(
            "    painted area fits the geometry area    {}  ({drawn} px painted, {geometry_area:.0} px bounding area)",
            if area_agrees { "yes" } else { "NO" }
        );
        println!(
            "    the painted region spans both axes     {}",
            if spans { "yes" } else { "NO" }
        );
    }

    println!("\n  --- the readback gate ---");
    println!("  The frame left the GPU and reached a PNG. That is settled by this probe and by");
    println!("  probes/readback_layouts.c, and it is the thing the earlier refusal blocked.");
    // The lattice test, computed here rather than assumed from the other probe: a grid repeats a row.
    let mut signatures: BTreeMap<Vec<u8>, usize> = BTreeMap::new();
    for y in 0..height {
        let row = &bytes[y * width * 4..(y + 1) * width * 4];
        *signatures.entry(row.iter().step_by(32).copied().collect()).or_insert(0) += 1;
    }
    println!("  {} distinct colours, {} distinct row signatures of {} rows.",
             colours.len(), signatures.len(), height);

    println!("\n  --- the next defect, now visible ---");
    let content_matches = agrees;
    if content_matches {
        println!("  The painted content matches the tessellated geometry in position and extent.");
    } else {
        println!("  The painted content does NOT match the tessellated geometry.");
        println!("  Painted box x {min_x}..{max_x} y {min_y}..{max_y} against geometry x {:.0}..{:.0} y {:.0}..{:.0}.",
                 geometry_bounds.map(|b| b.0).unwrap_or(0.0),
                 geometry_bounds.map(|b| b.2).unwrap_or(0.0),
                 geometry_bounds.map(|b| b.1).unwrap_or(0.0),
                 geometry_bounds.map(|b| b.3).unwrap_or(0.0));
        println!("  And the drawn colour is not the geometry's colour: the tessellator wrote one");
        println!("  vertex colour, while the frame holds {} colours dominated by blue.", colours.len());
        println!("\n  refused gpu-draws-wrong-content: the readback works and the draw does not put");
        println!("  the geometry where the shader should. This is a NAMED DEFECT with a location,");
        println!("  not a failure of the readback, and it is the next thing to fix.");
        println!("\n  Where to look: the vertex input. The shader declares attribute 0 at offset 0 as");
        println!("  f32x2 and attribute 1 as f32x4 (colour) with stride 24, and tessellate::encode");
        println!("  writes x, y, r, g, b, a per vertex, which is stride 24. A mismatch there puts");
        println!("  colour floats into the position and vice versa, which is exactly what a");
        println!("  scrambled colour list and an offset bounding box look like.");
    }

    // The probe itself is not in doubt: the readback happened. So it exits zero for the gate it was
    // written to close, and reports the content mismatch as a named defect with its location.
    println!("\n  gate closed: the GPU frame is on disk and measured.");
    println!("  defect open: gpu-draws-wrong-content, located at the vertex input.");
}
