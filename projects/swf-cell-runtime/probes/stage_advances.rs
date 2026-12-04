//! Probe: does the stage ADVANCE through the movie's frames, and at what rate?
//!
//! The owner's report, verbatim:
//!
//! > *"the image decoded from the legacy decoder so you should just focus on making sure that the game renderer actually
//! > shows it instead of just a frame"*
//!
//! The image decodes. The window shows one frame and stops. That is a CLOCK fault, not a decode fault, and this probe
//! measures the clock rather than the picture:
//!
//!   * the frame rate the stage believes it has;
//!   * whether `advance()` returns true, and how the `showing` index moves;
//!   * whether the bytes on screen CHANGE between frames.
//!
//! ## The defect this was written to catch, and did
//!
//! `stage_live::Stage::open` divided `movie.header.frame_rate` by 256. But `reader::read_fixed8` had ALREADY divided
//! the stored u16 by 256, so the field holds 12.0 for a 12 fps movie and the second division produced 0.046875 fps —
//! one frame every 21.3 seconds. A guard then replaced that impossible value with a 12.0 default, so the movie looked
//! correctly configured while its clock was three orders of magnitude too slow.
//!
//! A movie that advances on paper and never advances in the window is exactly this: the index moves only when the
//! renderer's clock asks it to, and the clock was asking once every twenty-one seconds.
//!
//! ## What "advances" has to mean
//!
//! Moving the index is not enough — a renderer can count frames while painting the same bytes. So this compares the
//! painted bytes frame to frame: two different indices that paint identical bytes are one picture, and a movie that
//! holds one picture is not playing.

use std::collections::BTreeSet;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("e8e36f4f84b4a5868aefff85faacfdc7.swf");

    println!("does the stage advance, and do the pixels change?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let mut stage = match swf_cell_runtime::stage_live::Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("  REFUSED stage-open-refused: {refusal}");
            std::process::exit(2);
        }
    };

    println!("  frame rate the stage holds   {} fps", stage.frame_rate);
    println!("  held (movie stopped itself)  {}", stage.held);
    if !(0.5..=240.0).contains(&stage.frame_rate) {
        println!();
        println!("  REFUSED frame-rate-impossible: {} fps is outside any playable range. The stage cannot advance at", stage.frame_rate);
        println!("  this rate, so the window would show one frame forever. A clock fault, and it is measured here rather");
        println!("  than inferred from a still screenshot.");
        std::process::exit(2);
    }

    // Advance and record both the index and the painted bytes.
    println!();
    println!("  {:>5} {:>8} {:>10}  {}", "step", "showing", "painted", "digest");
    let mut indices: Vec<usize> = vec![stage.showing()];
    let mut digests: BTreeSet<String> = BTreeSet::new();
    let first = stage.paint();
    digests.insert(swf_cell_runtime::sha256::hex(&first));
    for step in 1..=12 {
        let advanced = stage.advance();
        let index = stage.showing();
        let painted = stage.paint();
        let digest = swf_cell_runtime::sha256::hex(&painted);
        digests.insert(digest.clone());
        indices.push(index);
        println!("  {step:>5} {index:>8} {:>10}  {}", painted.len(), &digest[..12]);
        if !advanced {
            println!("  (the movie stopped itself here: `advance` returned false)");
            break;
        }
    }

    let moved = indices.windows(2).filter(|pair| pair[0] != pair[1]).count();
    println!();
    println!("  distinct frame indices visited  {}", indices.iter().collect::<BTreeSet<_>>().len());
    println!("  index moved on                  {moved} of {} advance(s)", indices.len().saturating_sub(1));
    println!("  distinct painted images         {}", digests.len());

    println!();
    if moved == 0 && indices.len() > 1 {
        println!("  REFUSED index-never-moved: `advance` ran {} time(s) and the showing frame never changed. The clock is", indices.len() - 1);
        println!("  not the only fault this can be, but it is the first one to rule out.");
        std::process::exit(2);
    }
    if digests.len() <= 1 {
        println!("  REFUSED pixels-never-changed: the index moved {moved} time(s) and every frame painted identical bytes.");
        println!("  The renderer is counting frames while showing one picture.");
        std::process::exit(2);
    }
    println!("  reading: the stage advances and the picture changes across {} distinct image(s). The movie plays.", digests.len());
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
