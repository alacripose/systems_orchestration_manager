//! The stage: one movie, one display list, one playhead. Frames are rendered when they are DUE, not in advance.
//!
//! **This replaces a player that pre-rendered the whole movie before its window opened.** The previous version called
//! `player::play` during `Reel::open`, which walked every tick up front and collected a `Vec<Vec<u8>>` of frames, and
//! the window then played that recording back on a wall clock. The owner named the symptom exactly:
//!
//! > *"why is it playing through the 12 frames crudely instead of loading the games own scripting of the movie and
//! > timeline"*
//!
//! Both halves of that sentence are the defect. It was CRUDE because the frames were not being rendered live: the
//! script had already finished before the window existed, so nothing the movie did could affect what was on screen. And
//! it played twelve frames because the pre-render walked the declared range rather than letting the movie's own
//! timeline decide.
//!
//! ## What a live stage does instead
//!
//!     load        open the file, stage its tags, decode its bitmaps and shapes
//!     each due tick
//!       run the action records for the current frame, including the ones inside sprites
//!       ask the movie where the playhead goes: stop, play, or a named frame
//!       paint exactly one frame, and only if the playhead moved
//!
//! The movie's script now runs between frames, so a loader that builds its game on frame 2 builds it while the window
//! is open. A `stop` holds the picture. A `goto` shows the frame it names. Nothing is precomputed, so nothing can
//! disagree between the receipt and the screen.
//!
//! ## The sprites, which is where swf1's loader lives
//!
//! Measured: swf1 carries **93 action records inside 39 of its 129 sprites**, and `display.rs` dropped them with
//! `Tag::Actions { .. } => {}`. A sprite has its own timeline and its own scripts; a loader is classically a sprite
//! placed on the main timeline that runs itself. So this stage keeps a playhead per sprite, advances it when the sprite
//! is shown, and runs its action records on its own frames.
//!
//! That is the thing the owner has been saying all session, and it is the piece that makes "the game's own scripting"
//! rather than "twelve frames".

use std::collections::BTreeMap;

use crate::display;
use crate::raster::Canvas;
use crate::swf::Movie;
use crate::display::Sprite;
use crate::swf::Tag;
use crate::script;

/// A sprite's own clock and its own programs, frame by frame.
#[derive(Debug, Default)]
pub struct SpriteLane {
    /// The action record that fires as each sprite frame is shown, by sprite frame index.
    pub programs: BTreeMap<usize, Vec<crate::action::Instruction>>,
    /// The sprite's own playhead.
    pub tick: usize,
    /// Whether the sprite advances on its own.
    pub playing: bool,
    /// The frame the sprite shows.
    pub showing: usize,
}

impl SpriteLane {
    /// Stage one sprite's action records from its own tag list.
    ///
    /// A sprite's tags are the same stream shape as the movie's: `ShowFrame` closes a frame, and an `Actions` record
    /// belongs to the frame that the NEXT `ShowFrame` closes. Reading them any other way attributes a `stop` to the
    /// wrong frame of the sprite, which is the fault `swf.rs` already documents for the main timeline.
    pub fn stage(sprite: &Sprite) -> Self {
        let mut programs: BTreeMap<usize, Vec<crate::action::Instruction>> = BTreeMap::new();
        let mut frame = 0usize;
        for tag in &sprite.tags {
            match tag {
                Tag::ShowFrame => frame += 1,
                Tag::Actions { init, instructions } => {
                    // `DoInitAction` inside a sprite belongs to the sprite's first frame, the same rule as the movie's.
                    let at = if *init { 0 } else { frame };
                    programs
                        .entry(at)
                        .or_default()
                        .extend(instructions.iter().cloned());
                }
                _ => {}
            }
        }
        Self { programs, tick: 0, playing: true, showing: 0 }
    }

    /// Advance the sprite by its own records.
    ///
    /// **It answers what the sprite's script decided, not merely whether the picture changed.** The previous version
    /// returned a `bool` for "the picture changed" and threw the `Timeline` away, so a loader sprite that called
    /// `stop()` stopped only ITSELF and the main timeline walked on. That is why swf1 advanced through all twelve
    /// frames with a loader that was trying to hold it.
    ///
    /// A sprite's decision has to reach the movie, because a loader's whole job is to stop the movie while it loads and
    /// then send it somewhere. So this returns the decision and lets the stage act on it.
    pub fn advance(&mut self, frames: usize) -> LaneDecision {
        if frames == 0 || !self.playing {
            return LaneDecision::Nothing;
        }
        if let Some(record) = self.programs.get(&self.tick) {
            let decided = script::run(record, self.tick, frames);
            match decided.timeline {
                script::Timeline::Stop => {
                    self.playing = false;
                    // The sprite speaks to the movie. A loader stopping IS the movie stopping.
                    return LaneDecision::StopMovie;
                }
                script::Timeline::Play => {
                    self.playing = true;
                }
                script::Timeline::Frame(target) => {
                    self.tick = target.min(frames.saturating_sub(1));
                    self.showing = self.tick;
                    return LaneDecision::MovieTo(target);
                }
                script::Timeline::Unstated => {}
            }
        }
        self.tick += 1;
        if self.tick >= frames {
            // A sprite that runs past its end loops, which is what a sprite does: its frames repeat while it is placed.
            self.tick = 0;
        }
        self.showing = self.tick;
        LaneDecision::Nothing
    }
}

/// What a sprite's own script decided about the movie.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum LaneDecision {
    /// The sprite advanced and said nothing about the movie.
    Nothing,
    /// The sprite called `stop`. The movie holds.
    StopMovie,
    /// The sprite sent the movie to a frame.
    MovieTo(usize),
}

/// One movie, live, with a playhead that the movie itself moves.
pub struct Stage {
    pub movie: Movie,
    /// The movie's own playhead.
    pub tick: usize,
    /// Whether the movie advances on its own, as its records say.
    pub playing: bool,
    /// A sprite's lane, by character id, for every sprite that carries its own script.
    pub lanes: BTreeMap<u16, SpriteLane>,
    /// The tick this stage is currently showing, so a repaint with no change can skip.
    pub showing: usize,
    /// Named refusals, so a movie that stops for a reason says which.
    pub refusals: Vec<String>,
    /// Whether the movie has held itself.
    pub held: bool,
    /// The movie's own frame rate in frames a second.
    pub frame_rate: f32,
}

impl Stage {
    pub fn open(bytes: &[u8]) -> Result<Self, String> {
        let movie = crate::swf::open(bytes).map_err(|refusal| format!("{refusal:?}"))?;
        // Stage every sprite lane ONCE. A sprite's records do not change while the movie runs, so re-reading them per
        // frame would be work that cannot produce a different answer.
        let mut lanes = BTreeMap::new();
        for (id, sprite) in movie.sprites.iter() {
            let lane = SpriteLane::stage(sprite);
            if !lane.programs.is_empty() {
                lanes.insert(*id, lane);
            }
        }
        let frame_rate = f32::from(movie.header.frame_rate) / 256.0;
        Ok(Self {
            movie,
            tick: 0,
            playing: true,
            lanes,
            showing: 0,
            refusals: Vec::new(),
            held: false,
            frame_rate: if frame_rate > 0.5 && frame_rate < 240.0 { frame_rate } else { 12.0 },
        })
    }

    pub fn frame_count(&self) -> usize {
        self.movie.frames.len()
    }

    pub fn width(&self) -> u32 {
        self.movie.header.rect.pixels().0
    }

    pub fn height(&self) -> u32 {
        self.movie.header.rect.pixels().1
    }

    /// How many sprites carry their own scripts.
    pub fn scripted_sprites(&self) -> usize {
        self.lanes.len()
    }

    /// Advance by one due tick, running the movie's own records.
    ///
    /// Returns whether the picture changed, so a repaint with no change does nothing. This is the whole point of a live
    /// stage: the answer comes from the movie, not from a counter.
    pub fn advance(&mut self) -> bool {
        if self.held || self.movie.frames.is_empty() {
            return false;
        }

        // 1. The movie's own record for this frame.
        if let Some(record) = self.movie.scripts.get(&self.tick) {
            let decided = script::run(record, self.tick, self.movie.frames.len());
            if let Some(refusal) = decided.refused {
                self.refusals.push(format!("tick {}: {refusal}", self.tick));
            }
            match decided.timeline {
                script::Timeline::Stop => {
                    self.playing = false;
                    self.held = true;
                    return false;
                }
                script::Timeline::Play => self.playing = true,
                script::Timeline::Frame(target) => {
                    self.showing = target.min(self.movie.frames.len().saturating_sub(1));
                    self.tick = self.showing;
                    return true;
                }
                script::Timeline::Unstated => {}
            }
        }

        // 2. The sprites that carry their own scripts, which is where a loader lives.
        //
        //    This happens after the movie's record and before the advance, because a sprite's decision is about where the
        //    MOVIE goes next. A loader that says `stop` holds the movie; one that says `gotoAndPlay(n)` sends it. The
        //    previous version advanced the lanes and discarded their answer, so a loader could only ever stop itself.
        let mut movie_goto: Option<usize> = None;
        let mut movie_stop = false;
        for lane in self.lanes.values_mut() {
            let frames = lane.programs.keys().copied().max().unwrap_or(0) + 1;
            match lane.advance(frames) {
                LaneDecision::Nothing => {}
                LaneDecision::StopMovie => movie_stop = true,
                LaneDecision::MovieTo(target) => movie_goto = Some(target),
            }
        }
        if movie_stop {
            // The loader stopped the movie. The picture stays on this frame, which is what a loading screen does.
            self.playing = false;
            self.held = true;
            return false;
        }
        if let Some(target) = movie_goto {
            self.showing = target.min(self.movie.frames.len().saturating_sub(1));
            self.tick = self.showing;
            return true;
        }

        // 3. Advance the movie, or hold.
        if !self.playing {
            return false;
        }
        self.tick += 1;
        if self.tick >= self.movie.frames.len() {
            // A movie whose frames run out has finished, which is a fact about the file and not a decision.
            self.held = true;
            self.tick = self.movie.frames.len().saturating_sub(1);
            return false;
        }
        self.showing = self.tick;
        true
    }

    /// Paint the frame being shown.
    ///
    /// The sprite lanes are handed to the painter, so a sprite is drawn at ITS OWN frame rather than at the movie's.
    /// That is the fix for `display.rs`'s `index.min(len - 1)`: a loader's bar advances because the sprite advances, and
    /// clamping a short sprite to its last frame is what made every frame look the same for a whole run.
    pub fn paint(&self) -> Vec<u8> {
        let (width, height) = self.movie.header.rect.pixels();
        let mut canvas = Canvas::new(width, height, self.movie.background);
        let showing: BTreeMap<u16, usize> = self
            .lanes
            .iter()
            .map(|(id, lane)| (*id, lane.showing))
            .collect();
        display::paint_with_sprites(&self.movie, self.showing, &mut canvas, &showing);
        canvas.rgba.clone()
    }

    /// The frame index being shown, for a status line.
    pub fn showing(&self) -> usize {
        self.showing
    }

    /// A one-line description of where the movie is, so a screenshot explains itself.
    pub fn status(&self) -> String {
        let mut row = format!(
            "frame {} of {}  tick {}  {}{}",
            self.showing + 1,
            self.movie.frames.len(),
            self.tick,
            if self.playing { "playing" } else { "held" },
            if self.held { " (the movie stopped itself)" } else { "" },
        );
        if !self.lanes.is_empty() {
            row.push_str(&format!("  {} scripted sprite(s)", self.lanes.len()));
        }
        if !self.refusals.is_empty() {
            row.push_str(&format!("  {} refusal(s): {}", self.refusals.len(), self.refusals[0]));
        }
        row
    }
}

/// A sprite frame the painter should use, for one character id.
pub fn sprite_showing(stage: &Stage, id: u16) -> Option<usize> {
    stage.lanes.get(&id).map(|lane| lane.showing)
}

/// Which characters are sprites, so a caller can build the map without knowing the movie's shape.
pub fn sprite_lanes(stage: &Stage) -> BTreeMap<u16, usize> {
    stage.lanes.iter().map(|(id, lane)| (*id, lane.showing)).collect()
}

