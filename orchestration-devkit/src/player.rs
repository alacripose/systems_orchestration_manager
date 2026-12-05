//! A drawable window: the SWF playing in a gpui surface, driven by the live stage.
//!
//! The owner asked for this twice. First:
//!
//! > *"the next unit of work is a drawable window from the devkit so I can click and see the swf files run with as1
//! > scripting working"*
//!
//! then, after seeing it:
//!
//! > *"why is it playing through the 12 frames crudely instead of loading the games own scripting of the movie and
//! > timeline"*
//!
//! **This file is the answer to the second question, and the first version was the fault it names.** That version called
//! `player::play` while opening the file, which walked every tick up front and collected every frame into a `Vec<Vec<u8>>`.
//! The window then played that recording back on a wall clock. The movie's script had already finished before the first
//! pixel was shown, so nothing the movie did could affect what a person saw. That is what "crudely" meant.
//!
//! Now the window holds a `stage_live::Stage` and asks it for one frame at a time:
//!
//!   * each due tick runs the movie's records and its scripted sprites' records through the AVM1 runtime
//!   * the movie's own `stop` and `goto` decide where the playhead goes
//!   * exactly one frame is painted per due tick, and only when the playhead moved
//!
//! Nothing is precomputed, so nothing can disagree between what the receipt measures and what a person sees.
//!
//! ## Why this module is in the devkit
//!
//! The devkit already opens a gpui window and already depends on `gpui` and `image`. The renderer is deliberately
//! zero-dependency so it builds in a guest with no network. The window lives where the drawing library is; the renderer
//! stays a library of pixels.
//!
//! ## Keys
//!
//!   space  play or pause     right  step one frame     r  restart     n / p  next or previous file
//!
//! The bar states the file, the frame, the tick, the runtime's step count, and whether the movie held itself, so a
//! screenshot is self-describing.

use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::{Duration, Instant};

use gpui::{
    div, prelude::*, px, rgb, size, App, Application, Bounds, Context, ImageSource, Window,
    WindowBounds, WindowOptions,
};

use swf_cell_runtime::stage_live::Stage;

/// The clock: asks whether a frame is due rather than assuming one is.
///
/// Deliberately not called a scheduler. It answers one question, at the movie's own frame rate from its own header.
pub struct Due {
    last: Instant,
    pub opportunities: u64,
    pub dropped: u64,
    frame_nanos: u128,
}

impl Due {
    pub fn new(frame_rate: f32) -> Self {
        // A movie that states no rate, or a nonsense one, gets the SWF default of 12 fps rather than a guess. 12 is the
        // format's own default, so this is the file's convention and not an invented cadence.
        let rate = if frame_rate > 0.5 && frame_rate < 240.0 { frame_rate } else { 12.0 };
        Self {
            last: Instant::now(),
            opportunities: 0,
            dropped: 0,
            frame_nanos: (1_000_000_000.0 / f64::from(rate)) as u128,
        }
    }

    /// How many frames are due. Zero means nothing is due and the window must not advance.
    pub fn offer(&mut self, now: Instant) -> usize {
        self.opportunities += 1;
        let elapsed = now.duration_since(self.last).as_nanos();
        if elapsed < self.frame_nanos {
            return 0;
        }
        let due = (elapsed / self.frame_nanos) as usize;
        // A slow window drops frames rather than replaying them all at once, and the count is kept so a run reports what
        // it lost. Replaying would make the movie lag further behind the longer it ran.
        if due > 1 {
            self.dropped += (due - 1) as u64;
        }
        self.last += Duration::from_nanos((self.frame_nanos * due as u128) as u64);
        due
    }

    pub fn restart(&mut self) {
        self.last = Instant::now();
        self.dropped = 0;
        self.opportunities = 0;
    }
}

/// One RGBA buffer as a gpui image, or `None` if the buffer does not match its stated size.
///
/// **gpui's `RenderImage` wants BGRA, and passing RGBA swapped red and blue on every movie.**
///
/// `gpui/src/assets.rs:41` states it: *"A cached and processed image, in BGRA format"*, and `gpui::color` carries
/// `swap_rgba_pa_to_bgra` for exactly this conversion. This function fed it RGBA, so what reached the screen had its red
/// and blue channels exchanged. Measured on the owner's title screen, in the same window, at the same pixel count:
///
///     the family path's raster   #ee6d2e   192851 px   (warm orange, matching the legacy screenshot)
///     what the window showed     #2e6dee   192851 px   (the same pixels, red and blue swapped)
///
/// The count being identical while the colour is not is what makes this a channel-order fault rather than a colour or
/// decode fault, and it is why the picture looked wrong in a way no receipt could name: every other measurement in this
/// project reads the RGBA buffer, which was always correct. The swap happened on the last line before the screen.
///
/// A movie whose palette happens to be grey looks fine; one with a strong hue looks wrong. That is why it survived this
/// long.
fn rgba_image(bytes: &[u8], width: u32, height: u32) -> Option<Arc<gpui::RenderImage>> {
    if (bytes.len() as u64) != u64::from(width) * u64::from(height) * 4 {
        // Refused rather than painted: gpui would read past the buffer or show a skewed image and neither says so.
        return None;
    }
    let mut pixels = bytes.to_vec();
    for pixel in pixels.chunks_exact_mut(4) {
        // RGBA -> BGRA, and alpha forced opaque because a movie's own transparency is composited by the rasterizer, not
        // by the window. Swapping in place is safe: the two channels are read before either is written.
        pixel.swap(0, 2);
        pixel[3] = 255;
    }
    let frame = image::Frame::new(image::RgbaImage::from_raw(width, height, pixels)?);
    Some(Arc::new(gpui::RenderImage::new(smallvec::smallvec![frame])))
}

/// The window's state: one stage, one clock, one picture.
pub struct Player {
    stage: Stage,
    clock: Due,
    playing: bool,
    /// The picture on screen, replaced when the stage shows a different frame.
    picture: Option<Arc<gpui::RenderImage>>,
    /// Which stage frame `picture` was made from, so identical frames are not re-uploaded.
    painted_from: Option<usize>,
    /// For the bar.
    status: String,
    /// Where the reel started, so `r` can reload it.
    path: PathBuf,
    /// **The focus handle, without which no key reaches this window.**
    ///
    /// gpui dispatches a keystroke through the *active* dispatch node, and `active_node_id()` is `None` until something
    /// holds focus (`gpui-0.2.2/src/key_dispatch.rs:594` — that `unwrap()` is what panics). So the root div tracks this
    /// handle and the window focuses it on open, which is what gives a key somewhere to be delivered.
    ///
    /// **`cx.bind_keys` is deliberately NOT used.** It was the first approach and it panicked the window at OPEN time,
    /// before any key was pressed: the keymap resolves bindings against a dispatch tree that does not exist yet. Measured
    /// by comparing against the previous binary, which stays open — so the bindings, not the window, were the fault. The
    /// element handler below is dispatch-order based and needs only focus, which is now present.
    focus: gpui::FocusHandle,
}

impl gpui::Focusable for Player {
    fn focus_handle(&self, _cx: &App) -> gpui::FocusHandle {
        self.focus.clone()
    }
}

impl Player {
    fn reload(&mut self) {
        match std::fs::read(&self.path).ok().and_then(|bytes| Stage::open(&bytes).ok()) {
            Some(stage) => {
                self.clock = Due::new(stage.frame_rate);
                self.stage = stage;
                self.painted_from = None;
                self.picture = None;
                self.playing = true;
                self.status = String::new();
            }
            None => {
                self.status = format!("could not reload {}", self.path.display());
                self.playing = false;
            }
        }
    }

    /// Move to the next or previous `.swf` in the folder this one came from.
    ///
    /// A pass over a forty-one file corpus should be one window and two keys, not forty launches. Sorted by name, so the
    /// order stepped through is the order a file manager shows. It refuses at the ends rather than wrapping: a window that
    /// silently jumped back to the first reel would leave a person believing they had seen everything.
    fn step_file(&mut self, direction: i32) {
        let Some(folder) = self.path.parent() else {
            self.status = "no folder to step through".to_string();
            return;
        };
        let mut reels: Vec<PathBuf> = std::fs::read_dir(folder)
            .map(|entries| {
                entries
                    .flatten()
                    .map(|entry| entry.path())
                    .filter(|path| {
                        path.extension()
                            .and_then(|value| value.to_str())
                            .map(|extension| extension.eq_ignore_ascii_case("swf"))
                            .unwrap_or(false)
                    })
                    .collect()
            })
            .unwrap_or_default();
        reels.sort();
        if reels.is_empty() {
            self.status = "no .swf in this folder".to_string();
            return;
        }
        let next = match reels.iter().position(|reel| reel == &self.path) {
            Some(at) => {
                let wanted = at as i32 + direction;
                if wanted < 0 || wanted >= reels.len() as i32 {
                    self.status = if direction > 0 {
                        format!("last file: {} of {}", at + 1, reels.len())
                    } else {
                        format!("first file: 1 of {}", reels.len())
                    };
                    return;
                }
                wanted as usize
            }
            // Not in this folder (moved or renamed): start from the first reel rather than refusing.
            None => 0,
        };
        self.path = reels[next].clone();
        self.reload();
        self.status = format!("{} of {}", next + 1, reels.len());
    }

    /// Paint the stage's current frame into an image, unless it is already on screen.
    fn repaint(&mut self) {
        let showing = self.stage.showing();
        if self.painted_from == Some(showing) && self.picture.is_some() {
            // The same frame is already up. Re-rasterizing it would produce the same bytes, so this is the one place a
            // live stage can legitimately skip work.
            return;
        }
        let bytes = self.stage.paint();
        self.picture = rgba_image(&bytes, self.stage.width(), self.stage.height());
        self.painted_from = Some(showing);
        self.status = self.stage.status();
        // The window states its own frame in the launch log, so a per-file reading is the window's
        // word rather than a receipt nobody on screen wrote.
        println!("{} {}", self.path.display(), self.status);
    }
}

impl Render for Player {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        // **The first paint is not a clock event, and requiring one is why the window opened blank.**
        //
        // `repaint()` used to be called only from inside `if due > 0` — that is, only when the movie's clock said a
        // frame was owed. The window opens with `picture: None`, so until the first tick arrived it drew the "paint
        // pending" line over the window's own `#0c0e11` background. Measured: `reports/window-0f-live3.png` is **90.8%
        // `#0c0e11`** — the background colour `player.rs` sets on its root div — while `probes/player_sequence.rs` shows
        // `Stage::paint()` returning exactly 2340000 bytes (650x900x4) from the family path. The picture existed and the
        // window never asked for it.
        //
        // A stage opened before the window has a frame to show from the first moment. Painting it here also means a
        // HELD movie (one that stops itself) still shows its frame, which is the case the `!self.stage.held` guard would
        // otherwise hide.
        if self.picture.is_none() {
            self.repaint();
            cx.notify();
        }
        // The clock is asked, not assumed. A repaint that finds nothing due advances nothing, which is what stops the
        // window from counting frames on its own.
        if self.playing && !self.stage.held {
            // **A render that asks for no next frame stops being called, and then the clock is never consulted again.**
            //
            // `Due::offer` returns 0 when no frame is owed, and this render then schedules nothing — so the window sat on
            // frame 0 forever. Measured: `reports/window-0f-menu.png` taken **10 seconds** into a 24 fps movie still shows
            // frame 0 (91.4% of the movie's own black background, where the menu frame is 519 colours of orange and plum),
            // while `probes/player_sequence.rs` proves `advance()` returns `true` and moves `showing` whenever it is called.
            // The stage was never broken; nothing was asking it to move.
            //
            // Asking for the next frame unconditionally is what makes the clock a clock. `Due::offer` still decides how
            // many frames are owed, so this does not advance the movie faster than its rate — it only guarantees the
            // question keeps being asked.
            cx.on_next_frame(window, |_, _, cx| cx.notify());
            let due = self.clock.offer(Instant::now());
            if due > 0 {
                // One advance per due frame, capped, so a long pause does not run the movie away in one repaint.
                for _ in 0..due.min(4) {
                    if !self.stage.advance() {
                        break;
                    }
                    self.repaint();
                }
                self.status = self.stage.status();
                cx.notify();
            }
        }

        let name = self
            .path
            .file_name()
            .and_then(|value| value.to_str())
            .unwrap_or("?")
            .to_string();

        let bar = div()
            .flex()
            .items_center()
            .px_3()
            .h(px(28.0))
            .bg(rgb(0x12151a))
            .text_sm()
            .text_color(rgb(0xe6e8ea))
            .child(format!(
                "{}  {}  steps {}  dropped {}",
                name,
                if self.status.is_empty() { "staged".to_string() } else { self.status.clone() },
                self.stage.machine.steps,
                self.clock.dropped,
            ));

        // The picture at the movie's own stage size, not stretched: scaling it to the window would make every
        // measurement in a receipt disagree with what a person sees.
        let picture = match &self.picture {
            Some(image) => div()
                .flex()
                .items_center()
                .justify_center()
                .flex_grow()
                .w_full()
                .child(
                    gpui::img(ImageSource::Render(image.clone()))
                        .w(px(self.stage.width() as f32))
                        .h(px(self.stage.height() as f32)),
                ),
            None => div()
                .flex()
                .items_center()
                .justify_center()
                .flex_grow()
                .w_full()
                .text_color(rgb(0xe6e8ea))
                .child("paint pending"),
        };

        div()
            .flex()
            .flex_col()
            .size_full()
            // **The controls the module header has promised since it was written, and which did not exist.**
            //
            // The header says `space` play or pause, `right` step one frame, `r` restart, `n` / `p` next or previous
            // file. Measured, there was no key handler in this file at all, so a person watching a movie could not pause
            // it, step it, restart it, or move on. That matters more than convenience: judging a film means stopping on
            // the frame where something looks wrong, so a window that cannot stop cannot be used to read a verdict from.
            //
            // The handler needs focus, which the root now tracks and the window sets on open — without that, gpui has no
            // active dispatch node and panics at `active_node_id().unwrap()`.
            .track_focus(&self.focus)
            .on_key_down(cx.listener(|this, event: &gpui::KeyDownEvent, _, cx| {
                match event.keystroke.key.as_str() {
                    "space" => {
                        this.playing = !this.playing;
                        this.status = if this.playing { "playing" } else { "paused" }.to_string();
                    }
                    "right" => {
                        this.playing = false;
                        if this.stage.advance() {
                            this.repaint();
                        }
                        this.status = this.stage.status();
                    }
                    "r" => {
                        this.reload();
                        this.status = "restarted".to_string();
                    }
                    "n" => this.step_file(1),
                    "p" => this.step_file(-1),
                    _ => {}
                }
                cx.notify();
            }))
            .bg(rgb(0x0c0e11))
            .child(bar)
            .child(picture)
    }
}

/// Open the window on one file.
///
/// Render every frame of a movie to a PNG, with no window and no screen capture.
///
/// **Why this exists.** The owner named the fault in the previous instrument: *"swf1 when you capture it you are too slow
/// and don't capture the starting frames, you need to stop using crude frame grabbers"*. A screen grab costs a process
/// launch, a window settle and a `CopyFromScreen`, so by the time it fires the movie has moved past the frame that was
/// wanted. Any comparison built on it silently compares two different moments — which is exactly what happened when
/// Ruffle's frame 0 was compared against a later frame of this renderer and the difference was read as a geometry fault.
///
/// This renders frame N as frame N, through the same `Stage::paint` the window uses, and writes it directly. It is
/// deterministic, needs no window, and cannot race anything.
pub fn stills(start: PathBuf, out_dir: PathBuf, limit: usize) -> Result<usize, String> {
    let bytes = std::fs::read(&start).map_err(|error| format!("{}: {error}", start.display()))?;
    let mut stage = Stage::open(&bytes)?;
    std::fs::create_dir_all(&out_dir).map_err(|error| format!("{}: {error}", out_dir.display()))?;

    let frames = stage.family_frames.len().min(limit);
    let width = stage.width();
    let height = stage.height();
    let mut written = 0usize;
    for index in 0..frames {
        stage.showing = index;
        let painted = stage.paint();
        // **`Stage::paint` hands back RGBA, and a PNG is written from RGBA — so nothing is swapped here.**
        //
        // The first version called `rgba_image` (which copies the buffer and swaps ITS OWN copy to BGRA for gpui) and
        // then swapped this copy too, "to swap back". There was nothing to swap back from: `painted` was never touched,
        // so every still this function wrote had red and blue exchanged — a `#ee6d2e` menu came out `#2e6dee`, the same
        // fault already fixed once in `rgba_image` and reintroduced here in the reverse direction.
        //
        // The window needs BGRA and converts inside `rgba_image`; a still needs RGBA and is written directly. The two
        // destinations want different channel orders and only the destination converts.
        let expected = u64::from(width) * u64::from(height) * 4;
        if painted.len() as u64 != expected {
            return Err(format!(
                "frame {index}: Stage::paint returned {} bytes, {width}x{height}x4 is {expected}",
                painted.len()
            ));
        }
        let Some(frame) = image::RgbaImage::from_raw(width, height, painted) else {
            return Err(format!("frame {index} does not fill {width}x{height}"));
        };
        let path = out_dir.join(format!("frame-{index:04}.png"));
        frame
            .save(&path)
            .map_err(|error| format!("{}: {error}", path.display()))?;
        written += 1;
    }
    Ok(written)
}

/// The stage is opened BEFORE the window, so an unreadable file reports its refusal at the terminal rather than opening
/// a window that says nothing. A window that appears whether or not the movie loaded is the same fault as a probe that
/// reports a pass for a file it never opened.
pub fn run(start: PathBuf) -> Result<(), String> {
    let bytes = std::fs::read(&start).map_err(|error| format!("{}: {error}", start.display()))?;
    let stage = Stage::open(&bytes)?;
    let frame_rate = stage.frame_rate;
    let width = stage.width() as f32;
    let height = stage.height() as f32;
    let path = start.clone();

    Application::new().run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(width.max(480.0)), px(height + 28.0)), cx);
        let player = cx.new(|cx| Player {
            stage,
            clock: Due::new(frame_rate),
            playing: true,
            picture: None,
            painted_from: None,
            status: String::new(),
            path,
            focus: cx.focus_handle(),
        });
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            move |window, cx| {
                // **Focus the player before the window is shown, so keys have an active dispatch node.**
                let handle = player.read(cx).focus.clone();
                window.focus(&handle);
                player
            },
        )
        .expect("a window");
        cx.activate(true);
    });
    Ok(())
}
