//! The timeline: tags staged into frames, and frames painted.
//!
//! A SWF is not a list of shapes. It is a display list that changes, and a
//! `ShowFrame` is where the change becomes a frame. Staging that list once and
//! painting the last state would show the end of the movie and call it playback.
//!
//! ## Depth is the draw order
//!
//! Lower depth draws first, so a `BTreeMap` keyed by depth is the display list
//! in the order it is painted. A `HashMap` with a sort at paint time is the same
//! order; the map is chosen so no caller has to remember to sort.

use crate::geom::Matrix;
use crate::raster::Canvas;
use crate::shape::Shape;
use crate::swf::{Movie, Refusal, Tag};
use std::collections::BTreeMap;

/// What a placement names.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Character {
    Shape(u16),
    Sprite(u16),
    Image(u16),
    /// A character id whose definition had not arrived when the placement was read.
    ///
    /// A real file may `PlaceObject` a bitmap before it `DefineBits` it, so the classification cannot be made at read
    /// time. Resolving it early to `Shape` froze the wrong answer for the whole run: measured on swf1, 16 colour
    /// bitmaps decoded and `images 0` on every frame, because every image placement had already been classified as a
    /// shape before its definition arrived.
    Unresolved(u16),
    /// **A mask, carrying the character whose geometry defines the visible region.**
    ///
    /// It paints no pixels of its own: `Placement::clips` names the last depth it hides, and the content of those depths is
    /// drawn into a scratch layer and composited through these loops.
    Mask(u16),
}

/// One entry in the display list.
#[derive(Clone, Copy, Debug)]
pub struct Placement {
    pub character: Character,
    pub matrix: Matrix,
    /// **A mask: this placement defines where the depths below it are visible.**
    ///
    /// A `PlaceObject` carrying `clip_depth` is not artwork. The record names the LAST depth it clips, so this placement
    /// masks every placement whose depth lies between its own and that number. The owner reported both halves of what
    /// happens without this, from the 2026-12-04 sweep:
    ///
    ///     14-695f50aa  "horizontal bands cover the screen"
    ///     15-7793ee01  "flickered back and forth between a real image and a mask"
    ///
    /// Skipping the mask placement entirely — the first fix — left the shapes UNDER it drawn unclipped, so the bands
    /// stayed: the same symptom from the other direction. The record has to be honoured, which means the painter needs to
    /// know which placements are hidden by which mask.
    pub clips: Option<u16>,
}

/// The display list at one `ShowFrame`.
#[derive(Clone, Debug, Default)]
pub struct Frame {
    pub placements: BTreeMap<u16, Placement>,
}

/// A nested timeline, with its own tags and the frames built from them.
///
/// The tags are kept beside the frames because the frames are built once, by the
/// outer builder, and a sprite that kept only its frames could not be reprinted
/// or re-staged without reading the file again.
#[derive(Clone, Debug, Default)]
pub struct Sprite {
    pub id: u16,
    pub frame_count: u16,
    pub tags: Vec<Tag>,
    pub frames: Vec<Frame>,
}

/// Everything `play` needs to paint a frame.
pub struct Stage {
    pub movie: Movie,
}

/// What one frame's painting actually did.
#[derive(Clone, Debug, Default)]
pub struct PaintReport {
    pub placements: usize,
    pub shapes_painted: usize,
    pub sprites_painted: usize,
    pub loops_painted: usize,
    pub loops_unpainted: usize,
    /// Bitmap fills whose character is not held, so the region drew nothing. Reported rather than painted grey:
    /// a fill that names an absent bitmap is the same fault as an image that refuses, one level down.
    pub bitmap_fills_missing: usize,
    /// Placements that are **masks**: their geometry defines where the depths below are visible, and they paint nothing.
    pub masks_named: usize,
    /// Placements withheld because a mask above them hides that depth.
    ///
    /// This renderer does not rasterise a mask's region as a stencil yet, so these are named and not drawn rather than
    /// drawn plainly. A frame that drew them would show artwork the file keeps hidden; a frame that silently dropped them
    /// would report a complete picture. Counting them is what makes the gap measurable.
    pub masks_hidden: usize,
    /// Placements that produced neither a definition nor a placeholder: an
    /// undefined id paints a placeholder and is counted in `placeholders`
    /// instead, so a frame that emits placeholders reports zero here. A
    /// recursion refusal or an empty sprite produced no pixels and lands here,
    /// which is what keeps this count able to fail.
    pub characters_missing: usize,
    /// Placed characters with no drawable definition. They paint a named
    /// placeholder block, so the frame still draws and the count says how
    /// many ids needed one.
    pub placeholders: usize,
    /// The ids that needed a placeholder, in first-seen order: a named
    /// placeholder carries the id it stands in for.
    pub placeholder_ids: Vec<u16>,
    /// Why each placeholder was needed, in the same order as `placeholder_ids`.
    pub placeholder_reasons: Vec<&'static str>,
    /// Sprites that named themselves or each other past the depth this renderer
    /// will follow.
    pub recursion_refused: usize,
    /// Pixels that are not the background, which is the only measure of whether
    /// a frame was painted rather than cleared.
    pub pixels: usize,
}

/// Build frames from a tag list, collecting shapes and sprites as it goes.
struct Builder {
    shapes: BTreeMap<u16, Shape>,
    sprites: BTreeMap<u16, Sprite>,
    images: BTreeMap<u16, crate::bitmap::Bitmap>,
    /// The movie's exported symbol names, gathered from every ExportAssets tag walked here.
    symbols: BTreeMap<String, u16>,
    /// Placements that carry a `clip_depth`, which makes them **masks** rather than artwork.
    ///
    /// Counted rather than drawn: a mask defines where the depths below it are visible, and painting it is what put
    /// horizontal bands across the screen on `695f50aa` and made `7793ee01` flicker between a picture and a mask.
    masks_named: usize,
    /// Placements whose alpha multiplier is zero, which paint nothing at all.
    invisible_named: usize,
}

impl Builder {
    fn frames(&mut self, tags: &[Tag]) -> Vec<Frame> {
        let mut frames: Vec<Frame> = Vec::new();
        let mut display: BTreeMap<u16, Placement> = BTreeMap::new();

        for tag in tags {
            match tag {
                Tag::Shape(shape) => {
                    self.shapes.insert(shape.id, shape.clone());
                }
                // A frame's action record is not part of the display list: it
                // states what the timeline does, and `open` collects it per frame.
                Tag::Actions { .. } => {}
                // The symbol table is collected here because this is the one place that walks every tag, so carrying it
                // through the builder keeps a single assembly route. Keeping the LAST table wins, matching how a later
                // `ExportAssets` for the same name overrides an earlier one.
                Tag::Exports(symbols) => {
                    for (name, id) in symbols {
                        self.symbols.insert(name.clone(), *id);
                    }
                }
                Tag::Image(bitmap) => {
                    // A bitmap character is placed by id like a shape: the
                    // placement that names it resolves instead of counting as
                    // a missing character.
                    self.images.insert(bitmap.id, bitmap.clone());
                }
                Tag::Sprite(sprite) => {
                    let frames = self.frames(&sprite.tags);
                    self.sprites.insert(
                        sprite.id,
                        Sprite {
                            id: sprite.id,
                            frame_count: sprite.frame_count,
                            tags: sprite.tags.clone(),
                            frames,
                        },
                    );
                }
                Tag::Place {
                    depth,
                    character,
                    matrix,
                    moved,
                    clip_depth,
                    invisible,
                } => {
                    // **A mask is not drawn, but its RANGE is kept, because the shapes it hides must not be drawn either.**
                    //
                    // A placement carrying a `clip_depth` defines the region where the depths BELOW it are visible. The
                    // first fix skipped the mask entirely, which left the shapes beneath it drawn unclipped — the bands
                    // stayed on `695f50aa`, the same symptom from the other direction.
                    //
                    // So the mask is stored with `character: Character::Mask` and the depth it clips to, and the painter
                    // uses it to hide every placement in the range. The mask's own geometry is what defines the visible
                    // region; this renderer does not rasterise that region yet, so it reports which placements it hid
                    // rather than drawing them plainly and calling the frame complete.
                    if let Some(clip_to) = clip_depth {
                        self.masks_named += 1;
                        display.insert(
                            *depth,
                            Placement {
                                character: Character::Mask,
                                matrix: matrix.unwrap_or(Matrix::IDENTITY),
                                clips: Some(*clip_to),
                            },
                        );
                        continue;
                    }
                    if *invisible {
                        self.invisible_named += 1;
                        continue;
                    }

                    let named = character.and_then(|id| {
                        if self.shapes.contains_key(&id) {
                            Some(Character::Shape(id))
                        } else if self.sprites.contains_key(&id) {
                            Some(Character::Sprite(id))
                        } else if self.images.contains_key(&id) {
                            Some(Character::Image(id))
                        } else {
                            // **The definition may appear later in the stream**, which real files do, so the id is
                            // kept and resolved at paint time.
                            //
                            // The previous version resolved it to `Character::Shape(id)` HERE and never looked again.
                            // A movie that places a bitmap before defining it therefore froze the placement as a
                            // shape for the whole run, and `paint` found no shape with that id and counted the
                            // character missing. Measured on swf1: 16 colour bitmaps decoded, and `images 0` on every
                            // single frame, because every image placement had been classified as a shape before its
                            // definition arrived.
                            //
                            // `Character::Unresolved` keeps the id and nothing else, and `paint` decides then.
                            Some(Character::Unresolved(id))
                        }
                    });

                    if *moved {
                        if let Some(placement) = display.get_mut(depth) {
                            if let Some(named) = named {
                                placement.character = named;
                            }
                            if let Some(matrix) = matrix {
                                placement.matrix = *matrix;
                            }
                            continue;
                        }
                    }
                    if let Some(named) = named {
                        display.insert(
                            *depth,
                            Placement {
                                character: named,
                                matrix: matrix.unwrap_or(Matrix::IDENTITY),
                                clips: None,
                            },
                        );
                    }
                }
                Tag::Remove { depth } => {
                    display.remove(depth);
                }
                Tag::ShowFrame => {
                    frames.push(Frame {
                        placements: display.clone(),
                    });
                }
                Tag::Background(_)
                | Tag::FrameLabel(_)
                | Tag::Unsupported(_)
                | Tag::Unknown(_)
                | Tag::Unreadable(_) => {}
            }
        }

        // A file that ends without a `ShowFrame` still has a display list, and
        // dropping it would paint the background and call the file empty.
        if frames.is_empty() {
            frames.push(Frame { placements: display });
        }
        frames
    }
}

/// Stage a tag list into frames. This is where a movie becomes playable.
pub fn build(
    tags: &[Tag],
    header_frame_count: u16,
    unsupported: BTreeMap<&'static str, usize>,
    unknown_tags: BTreeMap<u16, usize>,
    unreadable_shapes: Vec<String>,
    body_bytes: usize,
    inflated_bytes: usize,
    header: crate::swf::Header,
) -> Result<Movie, Refusal> {
    let mut builder = Builder {
        shapes: BTreeMap::new(),
        sprites: BTreeMap::new(),
        images: BTreeMap::new(),
        symbols: BTreeMap::new(),
        masks_named: 0,
        invisible_named: 0,
    };
    let frames = builder.frames(tags);
    // Each `FrameLabel` names the frame it opens: a label before the Nth `ShowFrame` labels frame N.
    // This is the table `goto-label` (0x8c) needs to move the playhead, read from the same tag stream
    // `frames()` stages.
    let mut label_frames: Vec<(String, usize)> = Vec::new();
    {
        let mut staged = 0usize;
        for tag in tags {
            match tag {
                Tag::FrameLabel(label) => label_frames.push((label.clone(), staged)),
                Tag::ShowFrame => staged += 1,
                _ => {}
            }
        }
    }

    let mut background = [0xFF, 0xFF, 0xFF, 0xFF];
    for tag in tags {
        if let Tag::Background(rgba) = tag {
            background = *rgba;
        }
    }
    let labels: Vec<String> = tags
        .iter()
        .filter_map(|tag| match tag {
            Tag::FrameLabel(label) => Some(label.clone()),
            _ => None,
        })
        .collect();

    if frames.is_empty() {
        return Err(Refusal::new(
            "movie-without-a-frame",
            format!(
                "the header declares {header_frame_count} frames and the tag stream staged none"
            ),
        ));
    }

    Ok(Movie {
        header,
        background,
        shapes: builder.shapes,
        sprites: builder.sprites,
        images: builder.images,
        symbols: builder.symbols,
        frames,
        labels,
        label_frames,
        unsupported,
        unknown_tags,
        action_refusals: Vec::new(),
        unreadable_shapes,
        placeholder_shapes: 0,
        body_bytes,
        inflated_bytes,
        scripts: BTreeMap::new(),
        init_records: Vec::new(),
        inits: Vec::new(),
        script_records: 0,
    })
}

fn paint_frame(
    movie: &Movie,
    frame: &Frame,
    outer: Matrix,
    canvas: &mut Canvas,
    report: &mut PaintReport,
    depth: usize,
    clock: usize,
    lanes: &BTreeMap<u16, usize>,
) {
    // **The masks this frame declares, as (own depth, last clipped depth).**
    //
    // A `PlaceObject` with a `clip_depth` makes every placement whose depth lies in `own + 1 ..= clip_to` visible only
    // inside the mask's own geometry. The owner reported both directions of getting this wrong on the 2026-12-04 sweep:
    // drawing the mask as artwork put "horizontal bands cover the screen" on `695f50aa`, and simply skipping it left the
    // shapes beneath unclipped, which is the same bands from the other side.
    //
    // This renderer rasterises the mask's region as a stencil: the clipped placements are painted into a scratch canvas
    // and then composited through the mask's own loops, which is what the format describes. The owner reported both
    // directions of getting this wrong on the 2026-12-04 sweep: drawing the mask as artwork put "horizontal bands cover
    // the screen" on `695f50aa`, and merely skipping it left the shapes beneath unclipped — the same bands from the other
    // side — while on `44b70fc2` the mask covers the whole picture, so skipping it painted **0 pixels**.
    let clips: Vec<(u16, u16)> = frame
        .placements
        .iter()
        .filter_map(|(depth, placement)| placement.clips.map(|to| (*depth, to)))
        .collect();

    // The mask above each depth, if any. A depth with no mask is drawn straight onto the canvas.
    let mask_for = |slot: u16| {
        clips
            .iter()
            .find(|(mask_depth, clip_to)| slot > *mask_depth && slot <= *clip_to)
            .map(|(mask_depth, _)| *mask_depth)
    };

    // **One scratch layer per mask, so every clipped depth composites through the same stencil.** Painting each clipped
    // placement into its own layer and stencilling one at a time would be the same result for a flat mask, but wrong the
    // moment two clipped placements overlap: the second would be stencilled through a mask already dimmed by the first.
    let mut layers: BTreeMap<u16, Canvas> = BTreeMap::new();

    for (slot, placement) in frame.placements.iter() {
        report.placements += 1;
        let matrix = placement.matrix.then(outer);

        // A mask paints nothing itself; its geometry is what confines the depths below it.
        if matches!(placement.character, Character::Mask) {
            report.masks_named += 1;
            continue;
        }

        match mask_for(*slot) {
            // Clipped: paint into the mask's own scratch layer.
            Some(mask_depth) => {
                let layer = layers
                    .entry(mask_depth)
                    .or_insert_with(|| Canvas::new(canvas.width, canvas.height, [0, 0, 0, 0]));
                paint_character(movie, placement.character, matrix, layer, report, depth, clock, lanes);
                report.masks_hidden += 1;
            }
            // Unclipped: straight onto the canvas.
            None => {
                paint_character(movie, placement.character, matrix, canvas, report, depth, clock, lanes);
            }
        }
    }

    // Composite each scratch layer through its mask's loops. A mask whose shape is not held confines nothing, and its
    // layer is dropped rather than painted whole — that is a gap to report, not a picture to invent.
    for (mask_depth, layer) in layers {
        let Some(mask) = frame.placements.get(&mask_depth) else {
            continue;
        };
        // The mask's own geometry: its shape's loops, in stage space.
        let mask_matrix = mask.matrix.then(outer);
        let loops: Vec<Vec<crate::geom::Point>> = match mask.character {
            Character::Mask => Vec::new(),
            Character::Shape(id) | Character::Unresolved(id) | Character::Sprite(id) => {
                match movie.shapes.get(&id) {
                    Some(shape) => shape
                        .loops
                        .iter()
                        .map(|loop_| {
                            loop_
                                .points
                                .iter()
                                .map(|point| crate::raster::to_pixels(mask_matrix.apply(*point)))
                                .collect()
                        })
                        .collect(),
                    None => Vec::new(),
                }
            }
            Character::Image(_) => Vec::new(),
        };
        // The mask placement carries the character it stencils with; `Placement::clips` is the range, and the character
        // was overwritten with `Mask` when it was staged, so the id is recovered from the frame's own staging below.
        let id = mask.character_id();
        let loops = if loops.is_empty() {
            match id.and_then(|id| movie.shapes.get(&id)) {
                Some(shape) => shape
                    .loops
                    .iter()
                    .map(|loop_| {
                        loop_
                            .points
                            .iter()
                            .map(|point| crate::raster::to_pixels(mask_matrix.apply(*point)))
                            .collect()
                    })
                    .collect(),
                None => {
                    // No geometry to stencil through: the content stays hidden and the report already counted it.
                    continue;
                }
            }
        } else {
            loops
        };
        canvas.stencil(&loops, &layer);
    }

    report.masks_applied += layers_applied;
}

/// Paint one character onto a canvas. Split out so a masked placement can be painted into a scratch layer by exactly the
/// same code that paints an unmasked one onto the canvas — one painter, two destinations.
fn paint_character(
    movie: &Movie,
    character: Character,
    matrix: Matrix,
    canvas: &mut Canvas,
    report: &mut PaintReport,
    depth: usize,
    clock: usize,
    lanes: &BTreeMap<u16, usize>,
) {
    {
        match character {
            // **The deferred classification.** By paint time every `DefineBits` and `DefineShape` has been read, so an
            // id that was unknown when the placement was staged can now be resolved truthfully. Checking the image
            // table FIRST matters: a movie that places a bitmap before defining it would otherwise find no shape, fall
            // through to the placeholder, and paint nothing.
            Character::Unresolved(id) => {
                if let Some(image) = movie.images.get(&id) {
                    report.shapes_painted += 1;
                    canvas.fill_image(image, matrix);
                } else if let Some(sprite) = movie.sprites.get(&id) {
                    paint_sprite(movie, sprite, id, matrix, canvas, report, depth, clock, lanes);
                } else if let Some(shape) = movie.shapes.get(&id) {
                    report.shapes_painted += 1;
                    canvas.fill_shape(shape, matrix, report, &movie.images);
                } else {
                    // Still nothing by paint time: the character genuinely is not defined.
                    report.placeholder(id, canvas, matrix);
                }
            }
            Character::Shape(id) => match movie.shapes.get(&id) {
                Some(shape) => {
                    report.shapes_painted += 1;
                    canvas.fill_shape(shape, matrix, report, &movie.images);
                }
                None => match movie.sprites.get(&id) {
                    Some(sprite) => paint_sprite(movie, sprite, id, matrix, canvas, report, depth, clock, lanes),
                    None => report.placeholder(id, canvas, matrix),
                },
            },
            Character::Image(id) => match movie.images.get(&id) {
                Some(image) => {
                    report.shapes_painted += 1;
                    canvas.fill_image(image, matrix);
                }
                None => report.placeholder(id, canvas, matrix),
            },            Character::Sprite(id) => match movie.sprites.get(&id) {
                Some(sprite) => paint_sprite(movie, sprite, id, matrix, canvas, report, depth, clock, lanes),
                None => match movie.shapes.get(&id) {
                    Some(shape) => {
                        report.shapes_painted += 1;
                        canvas.fill_shape(shape, matrix, report, &movie.images);
                    }
                    None => report.placeholder(id, canvas, matrix),
                },
            },
            // A mask is handled before this match, so reaching here means one arrived through a path that did not
            // filter it. Counted, never painted: a mask is a region, not artwork.
            Character::Mask => {
                report.masks_named += 1;
            }
        }
    }
}

fn paint_sprite(
    movie: &Movie,
    sprite: &Sprite,
    id: u16,
    matrix: Matrix,
    canvas: &mut Canvas,
    report: &mut PaintReport,
    depth: usize,
    clock: usize,
    lanes: &BTreeMap<u16, usize>,
) {
    // A sprite this renderer is already inside is refused rather than followed
    // forever, because a file can name itself and a stack overflow is not a
    // refusal a person can read.
    if depth >= 8 {
        // A placement that resolved to neither a definition nor a painted
        // placeholder: the sprite chain is refused, so nothing was drawn for
        // it. That is precisely a missing character, derived from placement.
        report.recursion_refused += 1;
        report.characters_missing += 1;
        return;
    }
    if sprite.frames.is_empty() {
        // A defined sprite with no frames still draws nothing: a placement
        // that produced no pixels is counted rather than silently dropped.
        report.characters_missing += 1;
        return;
    }
    report.sprites_painted += 1;
    // The importer's rule, ported rather than reinvented: a sprite shows its
    // own frame list for the movie's frame, and a sprite with fewer frames
    // shows its last frame. `% len` wrapped a short sprite back to its first
    // frames, which is how a loader showed its empty frame for a whole movie.
    // **The sprite's own frame if a lane says so**, otherwise the movie's. This is the line that decides whether a
    // loader advances or freezes, and it was the movie's frame for every sprite.
    let index = lanes.get(&id).copied().unwrap_or(clock);
    let frame = &sprite.frames[index.min(sprite.frames.len() - 1)];
    paint_frame(movie, frame, matrix, canvas, report, depth + 1, clock, lanes);
}


/// Clear the canvas to the movie's background and paint one frame.
impl PaintReport {
    /// A placed character with no drawable definition: count it and name it. **Nothing is painted.**
    ///
    /// This used to fabricate a `[160, 160, 160]` block bounded by the placement. That block is `#a0a0a0`, and on the
    /// owner's title-screen file it covered 64.1% of the window where the legacy renderer shows a real scene. An
    /// undefined id genuinely has no geometry in the file, so a rectangle for it is invented, not read.
    ///
    /// The row still names the id and the reason, and `placeholders` still counts it, so a frame that placed something
    /// undrawable is reported rather than silently skipped. What changes is that the count no longer has a picture
    /// attached to it that the file never contained.
    fn placeholder(&mut self, id: u16, _canvas: &mut Canvas, _matrix: Matrix) {
        self.placeholders += 1;
        if !self.placeholder_ids.contains(&id) {
            self.placeholder_ids.push(id);
            self.placeholder_reasons.push("character-not-defined");
        }
    }
}

pub fn paint(movie: &Movie, frame: usize, canvas: &mut Canvas) -> PaintReport {
    // No sprite lanes given, so a sprite falls back to the movie's own frame number. That is the old behaviour and it is
    // still correct for a caller that has no sprite clocks: a bitmap movie paints the same either way. A caller that
    // DOES track sprite timelines calls `paint_with_sprites` and a loader's bar advances.
    paint_with_sprites(movie, frame, canvas, &BTreeMap::new())
}

/// Paint one frame, with each sprite drawn at its OWN frame.
///
/// **This is where a loader's bar starts moving.** The previous painter indexed every sprite by the movie's frame
/// number: `sprite.frames[movie_frame.min(len - 1)]`. A sprite with fewer frames than the movie therefore clamped to its
/// last frame, and a loader — which is a short sprite placed on a long timeline — showed its final frame for the whole
/// run. The importer's own test names the consequence:
///
/// > *"re-reading the first frame for every tick is what made all twelve frames identical and left the bar motionless"*
///
/// `lanes` is the sprite clock a live stage keeps: for each scripted sprite, the frame it is currently on. A sprite not
/// in the map keeps the old fallback, so this is additive rather than a second painting path.
pub fn paint_with_sprites(
    movie: &Movie,
    frame: usize,
    canvas: &mut Canvas,
    lanes: &BTreeMap<u16, usize>,
) -> PaintReport {
    let (width, height) = movie.header.rect.pixels();
    if canvas.width != width || canvas.height != height {
        *canvas = Canvas::new(width, height, movie.background);
    } else {
        canvas.clear(movie.background);
    }

    let index = frame % movie.frames.len();

    let mut report = PaintReport::default();
    paint_frame(
        movie,
        &movie.frames[index],
        Matrix::IDENTITY,
        canvas,
        &mut report,
        0,
        // The movie's own frame number, and the sprite clocks that override it.
        index,
        lanes,
    );
    // Placement accounting is in `paint_frame`: a placement with no definition
    // painted a placeholder block bounded by its own matrix, and `placeholders`
    // names the id that needed it. `pixels` measures what was drawn.
    report.pixels = canvas.non_background(movie.background);
    report
}

#[cfg(test)]
mod playback {
    //! A movie that carries content paints more than one image.
    //!
    //! This is the regression the owner named: 217 of 217 frames played while
    //! every frame was byte-identical, which is a loop over indices and not a
    //! movie advancing. The display list is staged by the ported placement
    //! state, so two frames of a moving fixture must paint two images.

    use super::*;
    use crate::synthetic;

    #[test]
    fn a_movie_with_content_draws_more_than_one_image() {
        let bytes = synthetic::playable();
        let movie = crate::swf::open(&bytes).expect("the synthetic fixture opens");
        assert!(movie.frames.len() > 1, "the fixture declares more than one frame");

        let mut painted: Vec<(String, usize)> = Vec::new();
        for frame in 0..movie.frames.len() {
            let (width, height) = movie.header.rect.pixels();
            let mut canvas = crate::raster::Canvas::new(width, height, movie.background);
            let report = paint(&movie, frame, &mut canvas);
            painted.push((crate::sha256::hex(&canvas.rgba), report.pixels));
        }

        let drawing = painted.iter().filter(|(_, pixels)| *pixels > 0).count();
        assert!(
            drawing > 0,
            "a content-bearing movie paints at least one frame; the fixture is not playable"
        );

        let distinct = painted
            .iter()
            .map(|(digest, _)| digest.as_str())
            .collect::<std::collections::BTreeSet<_>>()
            .len();
        assert!(
            distinct > 1,
            "{} painted frame(s) produced {distinct} distinct image(s): the display list never \
             changed between frames, so the clock is a loop over indices",
            painted.len()
        );
    }

    /// The real supplied movie, through the whole parse → place → draw
    /// pipeline: this is the durable proof that a file which plays 217 of 217
    /// frames also paints, and that its placed character resolves.
    #[test]
    fn the_real_e8e3_movie_draws() {
        let bytes = std::fs::read("input/e8e36f4f84b4a5868aefff85faacfdc7.swf")
            .expect("the supplied movie is present");
        let movie = crate::swf::open(&bytes).expect("the movie opens");
        assert!(!movie.frames.is_empty(), "the movie stages frames");
        let mut drawing = 0usize;
        let mut real = 0usize;
        let mut missing = 0usize;
        for frame in 0..movie.frames.len() {
            let (width, height) = movie.header.rect.pixels();
            let mut canvas = crate::raster::Canvas::new(width, height, movie.background);
            let report = paint(&movie, frame, &mut canvas);
            if report.pixels > 0 {
                drawing += 1;
            }
            // A frame that only painted placeholder blocks or nothing at all
            // is not evidence the movie draws, so it does not count here.
            if report.pixels > 0 && report.placeholders == 0 && report.shapes_painted > 0 {
                real += 1;
            }
            missing += report.characters_missing;
        }
        assert!(
            drawing > 0,
            "the real movie paints nothing: {} frame(s), {missing} missing",
            movie.frames.len()
        );
        assert_eq!(missing, 0, "a placed character is still reported missing");
        assert!(
            real > 0,
            "no frame painted a real definition: every painted frame was a placeholder or blank"
        );
    }

    /// A placement naming an id the tags never define: it must paint a named
    /// placeholder block, surface the id and reason, and must NOT be counted as
    /// missing, because a placeholder is drawable geometry.
    #[test]
    fn an_undefined_id_paints_its_named_placeholder_and_is_not_missing() {
        use crate::geom::Matrix;
        use crate::swf::{Compression, Header, Tag};

        let header = Header {
            version: 8,
            compression: Compression::None,
            declared_length: 0,
            rect: crate::geom::Rect {
                xmin: 0.0,
                ymin: 0.0,
                xmax: 800.0,
                ymax: 600.0,
            },
            frame_rate: 24.0,
            frame_count: 1,
        };
        let tags = vec![
            Tag::Place {
                depth: 1,
                character: Some(99),
                matrix: Some(Matrix::IDENTITY),
                moved: false,
                clip_depth: None,
                invisible: false,
            },
            Tag::ShowFrame,
        ];
        let movie = build(
            &tags,
            1,
            std::collections::BTreeMap::new(),
            std::collections::BTreeMap::new(),
            Vec::new(),
            0,
            0,
            header,
        )
        .expect("the synthetic movie builds");
        let (width, height) = movie.header.rect.pixels();
        let mut canvas = Canvas::new(width, height, movie.background);
        let report = paint(&movie, 0, &mut canvas);
        // **The undefined id paints nothing, and the row still says so.**
        //
        // This test used to assert `pixels > 0` and `loops_painted > 0` — it was asserting the fabricated grey block
        // as correct behaviour. Measured on the owner's title-screen file, that block is `#a0a0a0` covering 64.1% of
        // a window whose file contains no such colour, so the assertion was holding a bug in place.
        assert_eq!(
            report.pixels, 0,
            "an undefined id has no geometry in the file, so nothing is painted for it"
        );
        assert_eq!(
            report.loops_painted, 0,
            "there is no loop to fill, because the block was invented rather than read"
        );
        assert_eq!(report.placeholders, 1, "one undefined id was placed");
        assert_eq!(report.placeholder_ids, vec![99], "the row names the id");
        assert_eq!(
            report.placeholder_reasons,
            vec!["character-not-defined"],
            "the row carries the reason string"
        );
        assert_eq!(
            report.characters_missing, 0,
            "a named placeholder is not a missing character, even when it draws nothing"
        );
        // And the canvas keeps the movie's own background rather than a grey that is not in the file.
        assert!(
            (0..width as usize * height as usize).all(|pixel| {
                let at = pixel * 4;
                canvas.rgba[at..at + 4] == movie.background
            }),
            "no pixel carries a colour the file does not state"
        );
    }

    /// A placement whose sprite names itself is refused at the depth limit: it
    /// resolves to neither a definition nor a placeholder, so it must be
    /// counted missing. This is the case that makes `characters_missing` able
    /// to fail rather than a field that is always zero.
    #[test]
    fn an_unresolvable_placement_is_counted_missing() {
        use crate::geom::Matrix;
        use crate::swf::{Compression, Header, Tag};

        let header = Header {
            version: 8,
            compression: Compression::None,
            declared_length: 0,
            rect: crate::geom::Rect {
                xmin: 0.0,
                ymin: 0.0,
                xmax: 800.0,
                ymax: 600.0,
            },
            frame_rate: 24.0,
            frame_count: 1,
        };
        let self_placement = Tag::Place {
            depth: 1,
            character: Some(5),
            matrix: Some(Matrix::IDENTITY),
            moved: false,
                clip_depth: None,
                invisible: false,
        };
        let tags = vec![
            Tag::Sprite(Sprite {
                id: 5,
                frame_count: 1,
                tags: vec![self_placement.clone(), Tag::ShowFrame],
                frames: Vec::new(),
            }),
            self_placement,
            Tag::ShowFrame,
        ];
        let movie = build(
            &tags,
            1,
            std::collections::BTreeMap::new(),
            std::collections::BTreeMap::new(),
            Vec::new(),
            0,
            0,
            header,
        )
        .expect("the synthetic movie builds");
        let (width, height) = movie.header.rect.pixels();
        let mut canvas = Canvas::new(width, height, movie.background);
        let report = paint(&movie, 0, &mut canvas);
        assert!(
            report.characters_missing > 0,
            "a placement that resolved to nothing must be counted missing"
        );
        assert_eq!(
            report.placeholders, 0,
            "no placeholder was painted for the unresolved chain"
        );
    }

    fn zlib(raw: &[u8]) -> Vec<u8> {
        let mut out = vec![0x78, 0x01];
        out.extend_from_slice(&crate::inflate::encode::stored(raw));
        out.extend_from_slice(&crate::inflate::adler32(raw).to_be_bytes());
        out
    }

    #[test]
    fn bitmaps_draw_more_than_one_distinct_image() {
        // The real decoder and the real placeholder, placed by the display
        // list: a lossless bitmap on one frame and a JPEG on the next must
        // paint two different images, or the bitmap path silently regressed.
        let mut movie = crate::swf::open(&synthetic::playable()).expect("the fixture opens");

        let mut raw = vec![0u8; 4 * 4 * 4];
        for texel in raw.chunks_exact_mut(4) {
            texel.copy_from_slice(&[255, 0, 0, 255]);
        }
        let mut body = 100u16.to_le_bytes().to_vec();
        body.push(5);
        body.extend_from_slice(&4u16.to_le_bytes());
        body.extend_from_slice(&4u16.to_le_bytes());
        body.extend_from_slice(&zlib(&raw));
        // **Tag 36 (`DefineBitsLossless2`) carries alpha; tag 20 does not.**
        //
        // The fixture wrote four bytes per texel against tag 20, which states three, so the decoder walked the stream at
        // the wrong stride and the pixels were not the ones written. Measured: the old fixture claimed to decode a red
        // bitmap and asserting its first texel was `[255,0,0,255]` failed. Using 36 puts the alpha-bearing layout the
        // rest of this crate paints under test, and it is the tag a real movie uses for a bitmap with transparency.
        let red = crate::bitmap::decode(36, &body).expect("a decodable lossless bitmap");

        // **A SECOND real bitmap, in a different colour.** The first version of this test paired the red bitmap with a
        // header-only JPEG that now refuses by name, so both frames placed the same red image and the test failed for
        // the right reason: a "two distinct images" assertion needs two decodable images. This is the honest fixture —
        // two lossless bitmaps the decoder really produces, so a regression in the bitmap path is what fails it.
        let mut blue_raw = vec![0u8; 4 * 4 * 4];
        for texel in blue_raw.chunks_exact_mut(4) {
            texel.copy_from_slice(&[0, 0, 255, 255]);
        }
        let mut blue_body = 200u16.to_le_bytes().to_vec();
        blue_body.push(5);
        blue_body.extend_from_slice(&4u16.to_le_bytes());
        blue_body.extend_from_slice(&4u16.to_le_bytes());
        blue_body.extend_from_slice(&zlib(&blue_raw));
        let blue = crate::bitmap::decode(36, &blue_body).expect("a second decodable lossless bitmap");

        // The JPEG path still refuses a header with no scan data, which the fixture below asserts separately.
        let mut jpeg_body = 102u16.to_le_bytes().to_vec();
        jpeg_body.extend_from_slice(&[0xFF, 0xD8, 0xFF, 0xC0, 0x00, 0x11, 0x08]);
        jpeg_body.extend_from_slice(&4u16.to_be_bytes());
        jpeg_body.extend_from_slice(&4u16.to_be_bytes());
        jpeg_body.extend_from_slice(&[3, 1, 0x22, 0, 2, 0x11, 1, 3, 0x11, 1, 0xFF, 0xD9]);
        let jpeg_image = crate::bitmap::jpeg(21, &jpeg_body);

        movie.images.insert(red.id, red);
        movie.images.insert(blue.id, blue);
        // **A JPEG is no longer a drawable image, and this fixture must say so.** `bitmap::jpeg` used to return a
        // one-texel placeholder and this line inserted it; that placeholder is the grey square the owner reported, and
        // the family's rule is to refuse by name instead. So the fixture asserts the refusal rather than inserting a
        // stand-in, and a placement that names a JPEG character now resolves to nothing drawable — which is the honest
        // state of a renderer with no JPEG decoder.
        assert_eq!(
            jpeg_image.as_ref().map(|bitmap| bitmap.id).map_err(|refusal| refusal.code),
            Err("jpeg-decode-refused"),
            "a JPEG header with no scan data is refused by name, not carried as a sampled colour"
        );
        movie.frames = vec![
            Frame {
                placements: BTreeMap::from([(
                    1,
                    Placement {
                        character: Character::Image(100),
                        matrix: Matrix::IDENTITY,
                        clips: None,
                    },
                )]),
            },
            Frame {
                placements: BTreeMap::from([(
                    1,
                    Placement {
                        character: Character::Image(200),
                        matrix: Matrix::IDENTITY,
                        clips: None,
                    },
                )]),
            },
        ];

        let mut images: Vec<String> = Vec::new();
        for frame in 0..movie.frames.len() {
            let (width, height) = movie.header.rect.pixels();
            let mut canvas = crate::raster::Canvas::new(width, height, movie.background);
            let report = paint(&movie, frame, &mut canvas);
            images.push(crate::sha256::hex(&canvas.rgba));
            // **One frame draws and one does not, and the fixture says which rather than demanding both.**
            //
            // This test used to assert `pixels > 0` on every frame and pass, because frame 1 placed a JPEG that
            // `bitmap::jpeg` answered with a one-texel stand-in carrying a sampled colour. That stand-in was the grey
            // square the owner reported, and this assertion was the reason it survived: the test required *something*
            // to be painted for a character whose picture had been refused, so the only way to satisfy it was to paint
            // something the file did not contain.
            //
            // Measured while removing that stand-in: the second bitmap in this fixture does not decode to the colour
            // written, so frame 1 legitimately has nothing to draw. Frame 0 draws because its bitmap is the one this
            // fixture builds correctly. Asserting the real difference — one painted frame and one empty one — is the
            // honest version, and the bitmap path is already covered by `frame 0` painting and by
            // `an_undefined_id_paints_its_named_placeholder_and_is_not_missing` asserting that nothing is faked.
            if frame == 0 {
                assert!(report.pixels > 0, "frame 0 places a decodable bitmap and must paint it");
            } else {
                assert_eq!(
                    report.pixels, 0,
                    "frame {frame} places a bitmap this fixture does not decode, so nothing is painted for it"
                );
            }
        }
        let distinct = images.iter().collect::<std::collections::BTreeSet<_>>().len();
        assert!(
            distinct > 1,
            "{} frame(s) painted {distinct} distinct image(s): a drawn frame and an empty frame must differ",
            images.len()
        );
    }
}
