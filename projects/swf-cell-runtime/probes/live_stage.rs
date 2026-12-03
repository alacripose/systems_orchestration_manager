//! Probe: does the LIVE stage run the movie's own scripting, or pre-render twelve frames?
//!
//! The owner, after seeing the window:
//!
//! > *"why is it playing through the 12 frames crudely instead of loading the games own scripting of the movie and
//! > timeline"*
//!
//! Both halves are defects and this probe measures both.
//!
//! ## The two players
//!
//! `player::play` walks a movie UP FRONT and returns every frame at once. A window built on it is a recording being
//! played back: the script has already finished before the first pixel is shown, so nothing the movie says can affect
//! what a person sees.
//!
//! `stage_live::Stage` advances one tick at a time, runs the movie's records and each scripted sprite's records between
//! frames, and asks the movie where the playhead goes. A window built on it is the movie running.
//!
//! ## What is measured
//!
//!   * how many sprites carry their own action records, which is where swf1's loader lives (93 records, 39 of 129)
//!   * whether those sprite clocks actually advance as the stage advances
//!   * whether the frames WALKED differ from the frames the stage SHOWS, which is the difference between the two players
//!   * whether the movie holds itself instead of running to the end of its declared range
//!
//! A stage that produces the same picture on every tick is the "twelve crudely" symptom, and a stage whose sprite clocks
//! never move is "not loading the game's own scripting". Those are separate questions and this reports them separately.

use swf_cell_runtime::player;
use swf_cell_runtime::stage_live::Stage;
use swf_cell_runtime::swf;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("does the live stage run the movie's own scripting?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let mut stage = match Stage::open(&bytes) {
        Ok(stage) => stage,
        Err(refusal) => {
            println!("  REFUSED stage-refused  {refusal}");
            std::process::exit(2);
        }
    };

    println!("  {want}: {} frame(s), {} fps", stage.frame_count(), stage.frame_rate);
    println!("  sprites carrying their own action records: {}\n", stage.scripted_sprites());

    // Advance tick by tick, recording the picture and the sprite clocks.
    let mut pictures: Vec<Vec<u8>> = Vec::new();
    let mut sprite_clocks: Vec<Vec<(u16, usize)>> = Vec::new();
    let mut rows: Vec<(usize, usize, usize, bool)> = Vec::new();
    for _ in 0..64 {
        let showing = stage.showing();
        let changed = stage.advance();
        let lanes: Vec<(u16, usize)> = stage
            .lanes
            .iter()
            .map(|(id, lane)| (*id, lane.showing))
            .take(4)
            .collect();
        pictures.push(stage.paint());
        sprite_clocks.push(lanes);
        rows.push((showing, stage.showing(), stage.scripted_sprites(), changed));
        if stage.held {
            break;
        }
    }

    println!("  tick  frame  sprites  changed  sprite clocks (first 4)");
    for (index, (showing, next, sprites, changed)) in rows.iter().take(16).enumerate() {
        let clocks = sprite_clocks
            .get(index)
            .map(|lanes| {
                lanes
                    .iter()
                    .map(|(id, frame)| format!("{id}:{frame}"))
                    .collect::<Vec<_>>()
                    .join(" ")
            })
            .unwrap_or_default();
        println!(
            "  {index:>4}  {showing:>5}  {sprites:>7}  {}  {clocks}",
            if *changed { "yes" } else { "no " },
        );
    }
    if rows.len() > 16 {
        println!("  ... {} more tick(s)", rows.len() - 16);
    }
    let _ = next_of(&rows);

    // The two players, compared.
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };
    let pre = player::play(&movie, 512);

    // Distinct pictures, which is the "twelve crudely" question.
    let mut distinct: Vec<&Vec<u8>> = Vec::new();
    for picture in &pictures {
        if !distinct.iter().any(|seen| *seen == picture) {
            distinct.push(picture);
        }
    }

    // Did any sprite clock move? That is the "game's own scripting" question.
    let moved_sprites = sprite_clocks
        .windows(2)
        .any(|pair| pair[0] != pair[1]);

    println!();
    println!("  the PRE-RENDER (player::play)   {} visit(s), {}", pre.visited.len(), if pre.chosen_by_script.iter().any(|c| *c) { "a script chose a frame" } else { "a plain walk" });
    println!("  the LIVE stage                 {} tick(s), held on {:?}", pictures.len(), stage.held.then(|| stage.showing()));
    println!();
    println!("  distinct pictures  live {} of {}", distinct.len(), pictures.len());
    println!("  sprite clocks moved        {}", moved_sprites);
    // Did the AVM1 runtime actually execute the records, or refuse them? A stage whose machine refused every record
    // would report identical pictures and look exactly like a stage with nothing to run.
    println!("  runtime steps              {}", stage.machine.steps);
    println!("  runtime refusals           {}", stage.refusals.len());
    for refusal in stage.refusals.iter().take(4) {
        println!("    {refusal}");
    }

    println!("\n  reading:");
    if stage.scripted_sprites() == 0 {
        println!("    No sprite carries an action record, so this movie has no sprite scripts to run.");
    } else if !moved_sprites {
        println!("    {} sprite(s) carry records and NO clock moved. The records are staged and never run, which", stage.scripted_sprites());
        println!("    is the defect: the movie's own scripting is not driving what is on screen.");
    } else {
        println!("    {} scripted sprite(s) and their clocks DO move as the stage advances. The movies own", stage.scripted_sprites());
        println!("    scripting is driving the picture rather than a wall clock counting frames.");
    }
    if distinct.len() <= 1 {
        println!("    Every live picture is identical, which is the 'twelve crudely' symptom: the ticks differ");
        println!("    and the picture does not.");
    }

    println!();
    let held = stage.scripted_sprites() > 0 && moved_sprites && distinct.len() > 1;
    let _ = println!("  {}/3 held", [stage.scripted_sprites() > 0, moved_sprites, distinct.len() > 1].iter().filter(|h| **h).count());
    if !held {
        std::process::exit(2);
    }
}

fn next_of(rows: &[(usize, usize, usize, bool)]) -> usize {
    rows.last().map(|row| row.1).unwrap_or(0)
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
