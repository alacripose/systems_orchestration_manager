//! What does `Stage::paint` actually return for a frame the trace says has content?
//!
//! **The contradiction this resolves.** `FILL_TRACE=1` on `2bb0165d` shows two full-stage bitmap fills landing on the canvas:
//!
//!     TRACE drawing bitmap 30 1200x1215 onto 1200x1215
//!     TRACE layer after fill_image: 1458000 non-transparent px
//!     TRACE mask_loops 1 loop(s) 4860 span(s)
//!     TRACE after over(): 1458000 non-bg
//!
//! and `film` reports `colours: 1`, `dominant: #ff0000`, `painted_by: cell-rasterizer`. Both readings come from this crate and
//! they cannot both be right. One of them is measuring something other than the frame the window shows.
//!
//! So this prints the painted buffer itself: the first rows, a histogram of who painted what, and the corner and centre
//! pixels. A single-colour buffer and a covered buffer are different readings, and this tells them apart by content rather than
//! by a counter.

use swf_cell_runtime::stage_live::Stage;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.is_empty() {
        println!("usage: swf-paint-buffer <file.swf> [frame]");
        std::process::exit(2);
    }
    let frame: usize = args.get(1).and_then(|v| v.parse().ok()).unwrap_or(0);

    let bytes = match std::fs::read(&args[0]) {
        Ok(bytes) => bytes,
        Err(error) => {
            println!("REFUSED unreadable {}: {error}", args[0]);
            std::process::exit(2);
        }
    };
    let mut stage = match Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("REFUSED stage-refused: {refusal}");
            std::process::exit(2);
        }
    };

    for _ in 0..frame {
        if !stage.advance() {
            break;
        }
    }

    let painted = stage.paint();
    let width = stage.width() as usize;
    let height = stage.height() as usize;
    println!(
        "{}  {}x{}  frame {} of {}",
        args[0],
        width,
        height,
        stage.showing,
        stage.frame_count()
    );
    println!(
        "painted_by={}  family_colours={}  local_pixels={}  buffer={} bytes",
        stage.painted_by,
        stage.family_colours,
        stage.local_pixels,
        painted.len()
    );
    if painted.len() != width * height * 4 {
        println!(
            "REFUSED buffer-size: {} bytes for {}x{} = {}",
            painted.len(),
            width,
            height,
            width * height * 4
        );
        std::process::exit(2);
    }

    // A histogram, not a count. The top colours and their shares are what separate a wash from a picture.
    let mut counts: Vec<([u8; 3], usize)> = Vec::new();
    for pixel in painted.chunks_exact(4) {
        let key = [pixel[0], pixel[1], pixel[2]];
        match counts.iter_mut().find(|(colour, _)| *colour == key) {
            Some((_, count)) => *count += 1,
            None => {
                if counts.len() < 8192 {
                    counts.push((key, 1));
                }
            }
        }
    }
    counts.sort_by_key(|(_, count)| std::cmp::Reverse(*count));
    let total = width * height;
    println!("distinct colours: {}", counts.len());
    for (colour, count) in counts.iter().take(6) {
        let share = (*count as f64) * 100.0 / (total as f64);
        println!("  #{:02x}{:02x}{:02x}  {share:6.2}%  ({count} px)", colour[0], colour[1], colour[2]);
    }

    // Named pixels: the four corners and the centre. A wash has the same value everywhere; a picture does not.
    let at = |x: usize, y: usize| {
        let index = (y * width + x) * 4;
        format!(
            "#{:02x}{:02x}{:02x}{:02x}",
            painted[index],
            painted[index + 1],
            painted[index + 2],
            painted[index + 3]
        )
    };
    println!("corners:");
    println!("  top-left     {}", at(0, 0));
    println!("  top-right    {}", at(width - 1, 0));
    println!("  bottom-left  {}", at(0, height - 1));
    println!("  bottom-right {}", at(width - 1, height - 1));
    println!("  centre       {}", at(width / 2, height / 2));

    println!();
    println!(
        "first row, 12 pixels: {}",
        (0..12.min(width))
            .map(|x| at(x, 0))
            .collect::<Vec<_>>()
            .join(" ")
    );
}
