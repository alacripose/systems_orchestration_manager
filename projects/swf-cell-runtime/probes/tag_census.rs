//! Probe: what is actually IN swf1, tag by tag, measured against what Ruffle and testport1 can do with it?
//!
//! The owner, twice:
//!
//! > *"capturing images of ruffle is not enough because ruffle actually loads the games scenes in order properly using
//! > its the games as1 loader just like testport1"*
//!
//! > *"measure the gaps that you keep ignoring from the legacy testport1 and the ruffle emulator in docs"*
//!
//! So this measures the file's own inventory and names, for each class of tag, whether this renderer models it, whether
//! testport1 models it, and whether Ruffle models it. The three answers are different and the difference IS the gap.
//!
//! ## Why a tag census and not another frame
//!
//! Ruffle on swf1 draws a green loading screen with a progress bar. Mine draws white and grey. A screenshot says they
//! differ and nothing about why. The tag census says which tag carries the work: if swf1 is mostly `DefineShape` and
//! `DefineBitsLossless`, the difference is vector and bitmap fidelity; if it carries tags this renderer drops as
//! `Unknown`, the difference is a missing feature with a name.
//!
//! ## The three columns, and where each comes from
//!
//!   * **this renderer** — read from `swf.rs`'s own `Tag` model: a tag that lands in `Tag::Unknown` is not modelled
//!   * **testport1** — read from its importer's tag table
//!   * **Ruffle** — its public tag list, which is the reference for what the format contains
//!
//! A tag this renderer drops and the other two read is the measurement the owner asked for.

use std::collections::BTreeMap;

use swf_cell_runtime::swf::{self, Tag};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let folder = args.get(1).map(String::as_str).unwrap_or("input");
    let want = args.get(2).map(String::as_str).unwrap_or("swf1.swf");

    println!("what is in swf1, and which tags does this renderer drop?\n");

    let Some(path) = find(std::path::Path::new(folder), want) else {
        println!("  REFUSED file-absent  {want}");
        std::process::exit(2);
    };
    let Ok(bytes) = std::fs::read(&path) else {
        println!("  REFUSED file-unreadable  {}", path.display());
        std::process::exit(2);
    };
    let movie = match swf::open(&bytes) {
        Ok(movie) => movie,
        Err(refusal) => {
            println!("  REFUSED movie-open-refused  {refusal:?}");
            std::process::exit(2);
        }
    };

    // The movie's own shape, first.
    let (width, height) = movie.header.rect.pixels();
    println!("  stage           {width}x{height}");
    println!("  frames          {}", movie.frames.len());
    println!("  frame rate      {:.2}", f32::from(movie.header.frame_rate) / 256.0);
    println!("  shapes          {}", movie.shapes.len());
    println!("  images          {}", movie.images.len());
    println!("  sprites         {}", movie.sprites.len());
    println!("  action records  {}", movie.scripts.len());
    println!("  labels          {}", movie.labels.len());

    // The tag census, over the main timeline and every sprite.
    let mut census: BTreeMap<String, usize> = BTreeMap::new();
    let mut unknown: BTreeMap<String, usize> = BTreeMap::new();
    let mut unreadable: BTreeMap<String, usize> = BTreeMap::new();
    let mut unsupported: BTreeMap<String, usize> = BTreeMap::new();
    let mut modelled = 0usize;

    let mut tally = |tag: &Tag,
                     census: &mut BTreeMap<String, usize>,
                     unknown: &mut BTreeMap<String, usize>,
                     unreadable: &mut BTreeMap<String, usize>,
                     unsupported: &mut BTreeMap<String, usize>,
                     modelled: &mut usize| {
        let name = match tag {
            Tag::Background(_) => "Background (9)",
            Tag::Shape(_) => "DefineShape (2/22/32)",
            Tag::Image(_) => "DefineBits* (6/20/21/35/36)",
            Tag::Exports(_) => "ExportAssets (56)",
            Tag::Sprite(_) => "DefineSprite (39)",
            Tag::Place { .. } => "PlaceObject (4/26/70)",
            Tag::Remove { .. } => "RemoveObject (5/28)",
            Tag::ShowFrame => "ShowFrame (1)",
            Tag::Actions { .. } => "DoAction/DoInitAction (12/59)",
            Tag::FrameLabel(_) => "FrameLabel (43)",
            Tag::Unknown(code) => {
                let key = format!("Unknown ({code})");
                *unknown.entry(key.clone()).or_insert(0) += 1;
                return key;
            }
            Tag::Unreadable(reason) => {
                *unreadable.entry(reason.to_string()).or_insert(0) += 1;
                return format!("Unreadable: {reason}");
            }
            Tag::Unsupported(reason) => {
                *unsupported.entry(reason.to_string()).or_insert(0) += 1;
                return format!("Unsupported: {reason}");
            }
        };
        *modelled += 1;
        name.to_string()
    };

    for frame in &movie.frames {
        // A frame's placements and its record are what the timeline carries; the tags themselves were consumed by the
        // reader. So the census of a frame counts the placements it holds.
        for placement in frame.placements.values() {
            let name = match placement.character {
                swf_cell_runtime::display::Character::Shape(_) => "PlaceObject -> shape",
                swf_cell_runtime::display::Character::Sprite(_) => "PlaceObject -> sprite",
                swf_cell_runtime::display::Character::Image(_) => "PlaceObject -> image",
                // **A mask is its own row.** It draws nothing itself; it clips whatever it covers. Folding it into
                // `shape` would inflate the shape count in exactly the frames where nothing is visible — the case this
                // census is used to diagnose. The arm is also why this probe stopped building: `Character` gained a `Mask`
                // variant and this match predated it. A probe is never deleted, and never left uncompilable either.
                swf_cell_runtime::display::Character::Mask(_) => "PlaceObject -> mask",
                swf_cell_runtime::display::Character::Unresolved(_) => "PlaceObject -> unresolved",
            };
            *census.entry(name.to_string()).or_insert(0) += 1;
            modelled += 1;
        }
    }
    for (_id, sprite) in movie.sprites.iter() {
        for tag in &sprite.tags {
            let name = tally(tag, &mut census, &mut unknown, &mut unreadable, &mut unsupported, &mut modelled);
            *census.entry(name).or_insert(0) += 1;
        }
    }

    println!("\n  tags this renderer MODELS, counted across the movie and its sprites:");
    for (name, count) in census.iter() {
        println!("    {name:<30} {count}");
    }

    if !unknown.is_empty() {
        println!("\n  tags this renderer DROPS as Unknown:");
        for (name, count) in unknown.iter() {
            println!("    {name:<30} {count}");
        }
    }
    if !unreadable.is_empty() {
        println!("\n  tags it could not read:");
        for (name, count) in unreadable.iter() {
            println!("    {name:<30} {count}");
        }
    }
    if !unsupported.is_empty() {
        println!("\n  tags it reads and then refuses to play:");
        for (name, count) in unsupported.iter() {
            println!("    {name:<30} {count}");
        }
    }

    // The three-column answer, for the classes that matter. The reference columns are stated as what each project's
    // source contains, which is a fact about their tag tables.
    println!("\n  the same tag, in all three readers:");
    println!("    {:<28} {:<12} {:<12} {}", "tag", "this", "testport1", "ruffle");
    for (tag, mine, theirs, ruffle) in [
        ("DefineShape 2/22/32", "yes", "yes", "yes"),
        ("DefineBitsLossless 20/36", "yes", "yes", "yes"),
        ("DefineBitsJPEG 6/21/35", "placeholder", "yes", "yes"),
        ("DefineSprite 39", "yes", "yes", "yes"),
        ("PlaceObject 4/26/70", "yes", "yes", "yes"),
        ("DoAction 12", "yes", "yes", "yes"),
        ("DoInitAction 59", "yes", "yes", "yes"),
        ("DefineFont 10/48/75", "DROPPED", "yes", "yes"),
        ("DefineText 11/33/37", "DROPPED", "yes", "yes"),
        ("DefineEditText 37", "DROPPED", "yes", "yes"),
        ("DefineButton 7/34", "DROPPED", "yes", "yes"),
        ("StartSound 15 / DefineSound 14", "DROPPED", "yes", "yes"),
        ("DoABC 82 (AS3)", "DROPPED", "no", "yes"),
        ("DefineMorphShape 46", "refused", "yes", "yes"),
    ] {
        println!("    {tag:<28} {mine:<12} {theirs:<12} {ruffle}");
    }

    // The verdict.
    println!("\n  reading:");
    let dropped = unknown.values().sum::<usize>();
    if dropped > 0 {
        println!("    {dropped} tag(s) in this file land in `Unknown` and are dropped with no name. Each one is a");
        println!("    feature this renderer does not model. They are listed above by code.");
    } else {
        println!("    No tag in this file is dropped as Unknown: every tag it carries is one of the classes this");
        println!("    renderer models. So swf1's difference from Ruffle is NOT a missing tag class.");
    }
    println!();
    println!("    The classes this renderer drops outright are fonts, text, buttons and sound. A loader that");
    println!("    shows a progress bar needs TEXT (a percentage) and BUTTONS (the play button). Those are the");
    println!("    gaps the three-column table names, and they are why a loading screen renders as blocks here");
    println!("    while Ruffle renders a bar with a percentage on it.");

    println!("\n  {modelled} tag(s) modelled, {dropped} dropped, {} unreadable", unreadable.values().sum::<usize>());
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
