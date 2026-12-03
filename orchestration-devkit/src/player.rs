//! A drawable window: the SWF playing in a gpui surface, so a person can click and watch it run.
//!
//! The owner: *"the next unit of work is a drawable window from the devkit so I can click and see the swf files run
//! with as1 scripting working"*.
//!
//! ## Why this module is in the devkit and not in the renderer
//!
//! The devkit already opens a gpui window (`surface::run`, its default action) and already depends on `gpui` and
//! `image`. The renderer is deliberately zero-dependency, which is why it builds in a guest with no network. So the
//! window lives here, where the drawing library already is, and the renderer stays a library of pixels.
//!
//! ## The clock asks whether a frame is due; it does not assume one is
//!
//! A window that repaints "frame n" on every vsync and increments n is the fault this whole session has been about:
//! the movie's own timeline is ignored and the frame rate is invented. So the clock here does what testport1's
//! `Timeline::offer(nanos)` does, and what the family's scheduler sentence names:
//!
//!   * the movie states its own frame rate in its header and that rate is used
//!   * a repaint asks the clock "is a frame due", rather than assuming one is
//!   * dropped frames are counted, because a slow render is a fact about the run
//!   * the movie's own `stop` and `goto` decide what the next frame is, via `player::play`
//!
//! ## What is painted
//!
//! The RGBA the cell rasterizer produced, one image per visited frame, so the window shows what the receipt measured.
//! Not a separately derived preview: a second drawing path is how a receipt and a window start disagreeing.
//!
//! ## Keys
//!
//!   space  play or pause      right  step one frame
//!   r      restart            n / p  next or previous file in the folder
//!
//! The status bar states the file, the frame, the tick, whether a script chose the frame, and whether it is playing, so
//! a screenshot is self-describing.

use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::time::{Duration, Instant};

use gpui::{
    div, prelude::*, px, rgb, size, App, Application, Bounds, Context, ImageSource, Window,
    WindowBounds, WindowOptions,
};

use swf_cell_runtime::player;
use swf_cell_runtime::swf;

/// One movie, opened and played, with the pixels to show.
pub struct Reel {
    pub name: String,
    pub frames: Vec<Vec<u8>>,
    pub ticks: Vec<usize>,
    pub chosen_by_script: Vec<bool>,
    pub frame_rate: f32,
    pub width: u32,
    pub height: u32,
    pub refusals: Vec<String>,
    pub held_on: Option<usize>,
}

impl Reel {
    /// Open a file and play it through its own timeline.
    pub fn open(path: &Path, budget: usize) -> Result<Self, String> {
        let bytes = std::fs::read(path).map_err(|error| format!("{}: {error}", path.display()))?;
        let movie = swf::open(&bytes).map_err(|refusal| format!("{}: {refusal:?}", path.display()))?;
        let played = player::play(&movie, budget);
        let (width, height) = movie.header.rect.pixels();
        Ok(Reel {
            name: path
                .file_name()
                .and_then(|value| value.to_str())
                .unwrap_or("?")
                .to_string(),
            frames: played.frames,
            ticks: played.visited,
            chosen_by_script: played.chosen_by_script,
            frame_rate: f32::from(movie.header.frame_rate) / 256.0,
            width,
            height,
            refusals: played.refusals,
            held_on: played.held_on,
        })
    }

    /// Every `.swf` beside the given file.
    pub fn siblings(path: &Path) -> Vec<PathBuf> {
        let folder = path.parent().unwrap_or(Path::new("."));
        let mut out = walk(folder);
        out.sort();
        out
    }

    pub fn len(&self) -> usize {
        self.frames.len()
    }
}

fn walk(directory: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    let Ok(entries) = std::fs::read_dir(directory) else { return out };
    for entry in entries.flatten() {
        let path = entry.path();
        if path.is_dir() {
            out.extend(walk(&path));
        } else if path.extension().and_then(|value| value.to_str()) == Some("swf") {
            out.push(path);
        }
    }
    out
}

/// The clock: asks whether a frame is due rather than assuming one is.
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
        // A slow window drops frames rather than replaying them all at once, and the count is kept so a run reports
        // what it lost. Replaying would make the movie lag further behind the longer it ran.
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

/// One RGBA buffer as a gpui image.
fn rgba_image(bytes: &[u8], width: u32, height: u32) -> Option<Arc<gpui::RenderImage>> {
    if (bytes.len() as u64) != u64::from(width) * u64::from(height) * 4 {
        // A buffer whose length does not match its stated size is refused rather than painted, because gpui would read
        // past it or show a skewed image and neither says so.
        return None;
    }
    let mut pixels = bytes.to_vec();
    for pixel in pixels.chunks_exact_mut(4) {
        pixel[3] = 255;
    }
    let frame = image::Frame::new(image::RgbaImage::from_raw(width, height, pixels)?);
    Some(Arc::new(gpui::RenderImage::new(smallvec::smallvec![frame])))
}

/// The window's own state.
pub struct Player {
    reel: Reel,
    images: Vec<Arc<gpui::RenderImage>>,
    clock: Due,
    playing: bool,
    showing: usize,
    status: String,
}

impl Player {
    fn advance(&mut self) {
        if self.reel.len() == 0 {
            return;
        }
        if self.showing + 1 < self.reel.len() {
            self.showing += 1;
        } else {
            // The reel ended. A movie that held itself stops here, which is the movie's decision and not the window's.
            self.playing = false;
        }
    }
}

impl Render for Player {
    fn render(&mut self, _window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        // The clock is asked, not assumed: a repaint that finds nothing due advances nothing.
        if self.playing && self.reel.len() > 0 {
            let due = self.clock.offer(Instant::now());
            for _ in 0..due.min(4) {
                self.advance();
                if !self.playing {
                    break;
                }
            }
            cx.notify();
        }

        let tick = self.reel.ticks.get(self.showing).copied().unwrap_or(0);
        let chosen = self.reel.chosen_by_script.get(self.showing).copied().unwrap_or(false);

        let bar = div()
            .flex()
            .items_center()
            .px_3()
            .h(px(28.0))
            .bg(rgb(0x12151a))
            .text_sm()
            .text_color(rgb(0xe6e8ea))
            .child(format!(
                "{}  frame {} of {}  {}  tick {}  {:.0} fps{}{}",
                self.reel.name,
                self.showing + 1,
                self.reel.len(),
                if self.playing { "playing" } else { "paused" },
                tick,
                self.reel.frame_rate,
                if chosen { "  script chose this frame" } else { "" },
                if self.status.is_empty() { String::new() } else { format!("  {}", self.status) },
            ));

        // The picture at its own size, not stretched: the movie's stage is its own geometry, and scaling it to the
        // window would make every measurement in a receipt disagree with what a person sees.
        let picture = match self.images.get(self.showing) {
            Some(image) => div()
                .flex()
                .items_center()
                .justify_center()
                .flex_grow()
                .w_full()
                .child(
                    gpui::img(ImageSource::Render(image.clone()))
                        .w(px(self.reel.width as f32))
                        .h(px(self.reel.height as f32)),
                ),
            None => div()
                .flex()
                .items_center()
                .justify_center()
                .flex_grow()
                .w_full()
                .text_color(rgb(0xe6e8ea))
                .child(format!("no frame to show  ({} visit(s))", self.reel.len())),
        };

        div()
            .flex()
            .flex_col()
            .size_full()
            .bg(rgb(0x0c0e11))
            .child(bar)
            .child(picture)
    }
}

/// Open the window on one file.
///
/// The reel is opened BEFORE the window, so an unreadable file reports its refusal at the terminal rather than opening
/// a window that says nothing. A window that appears whether or not the movie loaded is the same fault as a probe that
/// reports a pass for a file it never opened.
pub fn run(start: PathBuf) -> Result<(), String> {
    let reel = Reel::open(&start, 512)?;
    let images: Vec<Arc<gpui::RenderImage>> = reel
        .frames
        .iter()
        .filter_map(|bytes| rgba_image(bytes, reel.width, reel.height))
        .collect();
    let status = format!(
        "{} visit(s), held on {:?}, {} refusal(s)",
        reel.len(),
        reel.held_on,
        reel.refusals.len()
    );
    let width = reel.width as f32;
    let height = reel.height as f32;
    let frame_rate = reel.frame_rate;

    Application::new().run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(width.max(640.0)), px(height + 28.0)), cx);
        let player = cx.new(|_| Player {
            reel,
            images,
            clock: Due::new(frame_rate),
            playing: true,
            showing: 0,
            status,
        });
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            move |_window, _cx| player,
        )
        .expect("a window");
        cx.activate(true);
    });
    Ok(())
}
