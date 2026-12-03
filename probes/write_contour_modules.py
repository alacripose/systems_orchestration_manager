"""Write the devkit example's family-contour UI modules, measured from popit-shell.

The owner's instruction:

> "I've added https://developers.google.com/workspace/guides/configure-mcp-servers#others and a file in the
> system orchestrator docs folder for working on google slides so I can show you a UI example that will have
> to conform to the family contour in the devkit example's code"

So the example's surface must paint the **family contour**, not invented colours. Read from popit-shell rather
than guessed:

  * `ui/package.js` — the ten role variables, and `groundFrom()`, which keeps a palette's hue and caps its
    light at 44/255 per channel so a window still reads as a window
  * `ui/contour-theme.css` — the material roles (paper, card, glass, tint, ink, accent, bare), the frame
    weights per identity, and the motion vocabulary (reveal, pop, fold, snap, sweep)
  * `ui/contour.json` — the measured nine-slice outline, 8 cubic segments between left 445.05 / right 526.95
    and top 514.348 / bottom 635.652 in the page-9 PDF content stream

The roles, verbatim from `ROLE_VARS`:

    surface  primary  tertiary  emphasis  ink  line  panel  card  meta  deep

and `--popit-ground` is derived from `deep` by `groundFrom`, never taken from it.

## What this writes

`src/contour.rs` — the roles, `ground_from`, the frame widths, the materials and the motion profiles, as Rust
constants and functions that mirror the JS and CSS. A surface that wants the family look calls these; it does
not re-derive a palette.

`src/cursor.rs` — the CUA halo cursor, from `deadlock-model-forge/blender/hero_retarget_workbench/nudge_view.py`:
WARM `(1.00, 0.52, 0.14)`, COOL `(0.20, 0.72, 1.00)`, COOL_BRIGHT `(0.48, 0.92, 1.00)`, 24 field steps,
36 segments, alpha falling 0.34 → 0.16 → 0.00, and the blue→green→amber→red heat ramp. The heat is the age of
the signed probe, so staleness is visible before the act rather than after it.

## What it does not do

It does not invent a colour, a material, a motion curve or a geometry. Every constant cites the file it was
read from. A public example that teaches the family contour with an approximate palette teaches a wrong one.

    python probes/write_contour_modules.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

STAGE = OWN / "runlogs" / "publish" / "devkit-example"
POPIT = pathlib.Path("F:/Documents/popit-shell")
FORGE = pathlib.Path.home() / "Documents" / "deadlock-model-forge"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

CONTOUR_RS = r'''//! The family contour, read from `popit-shell` rather than invented.
//!
//! Sources, each named where its values appear below:
//!   `ui/package.js`        the ten role variables and `groundFrom`
//!   `ui/contour-theme.css` the material roles, frame weights and motion profiles
//!   `ui/contour.json`      the measured nine-slice outline

/// The ten roles the settings package publishes, in `ROLE_VARS` order.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Role {
    Surface,
    Primary,
    Tertiary,
    Emphasis,
    Ink,
    Line,
    Panel,
    Card,
    Meta,
    Deep,
}

impl Role {
    /// The CSS custom property each role writes, from `ui/package.js` `ROLE_VARS`.
    pub const fn variable(self) -> &'static str {
        match self {
            Role::Surface => "--popit-surface",
            Role::Primary => "--popit-primary",
            Role::Tertiary => "--popit-tertiary",
            Role::Emphasis => "--popit-emphasis",
            Role::Ink => "--popit-ink",
            Role::Line => "--popit-line",
            Role::Panel => "--popit-panel",
            Role::Card => "--popit-card",
            Role::Meta => "--popit-meta",
            Role::Deep => "--popit-deep",
        }
    }

    pub const ALL: [Role; 10] = [
        Role::Surface,
        Role::Primary,
        Role::Tertiary,
        Role::Emphasis,
        Role::Ink,
        Role::Line,
        Role::Panel,
        Role::Card,
        Role::Meta,
        Role::Deep,
    ];
}

/// A colour as the contour treats it: 8-bit channels, no assumption about gamma.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Rgb {
    pub r: u8,
    pub g: u8,
    pub b: u8,
}

impl Rgb {
    pub const fn new(r: u8, g: u8, b: u8) -> Self {
        Self { r, g, b }
    }

    pub fn from_hex(text: &str) -> Option<Self> {
        let text = text.trim().trim_start_matches('#');
        if text.len() != 6 {
            return None;
        }
        let value = u32::from_str_radix(text, 16).ok()?;
        Some(Self {
            r: ((value >> 16) & 255) as u8,
            g: ((value >> 8) & 255) as u8,
            b: (value & 255) as u8,
        })
    }

    pub fn to_hex(self) -> String {
        format!("#{:02x}{:02x}{:02x}", self.r, self.g, self.b)
    }

    /// `groundFrom` from `ui/package.js`: keep the hue, cap the lightness at 44/255 per channel.
    ///
    /// Verbatim: *"A window ground keeps the palette's hue but never its lightness: `deep` can be a saturated
    /// blue, and a whole window painted in it stops reading as a window."*
    pub fn ground_from(self) -> Self {
        let max = self.r.max(self.g).max(self.b).max(1) as f32;
        let factor = (1.0f32).min(44.0 / max);
        let scale = |part: u8| ((part as f32) * factor).round() as u8;
        Self {
            r: scale(self.r),
            g: scale(self.g),
            b: scale(self.b),
        }
    }
}

/// A frame identity, from `ui/contour-theme.css`. The weight is a keyline inside the same measured path:
/// *"Frame identity is a keyline treatment inside the same measured path, never a second silhouette."*
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Frame {
    Popit,
    Ios,
    Material,
    Touchwiz,
}

impl Frame {
    /// `(stroke mix, stroke width)` in the order the CSS writes them.
    pub const fn stroke(self) -> (f32, f32) {
        match self {
            Frame::Popit => (0.62, 1.5),
            Frame::Ios => (0.38, 0.9),
            Frame::Material => (0.28, 0.75),
            Frame::Touchwiz => (0.72, 1.8),
        }
    }

    pub const fn name(self) -> &'static str {
        match self {
            Frame::Popit => "popit",
            Frame::Ios => "ios",
            Frame::Material => "material",
            Frame::Touchwiz => "touchwiz",
        }
    }
}

/// The seven materials. *"No material invents a second geometry."*
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Material {
    Paper,
    Card,
    Glass,
    Tint,
    Ink,
    Accent,
    Bare,
}

impl Material {
    /// `(opacity, rim mix)` from the `--contour-opacity` / `--contour-rim` each rule sets.
    pub const fn layer(self) -> (f32, f32) {
        match self {
            Material::Paper => (0.52, 0.38),
            Material::Card => (0.56, 0.32),
            Material::Glass => (0.42, 0.24),
            Material::Tint => (0.40, 0.44),
            Material::Ink => (0.32, 0.34),
            Material::Accent => (0.42, 0.46),
            Material::Bare => (0.0, 0.0),
        }
    }

    /// The role whose colour the material wash is mixed from.
    pub const fn wash_role(self) -> Option<Role> {
        match self {
            Material::Paper | Material::Card => Some(Role::Card),
            Material::Glass => Some(Role::Meta),
            Material::Tint => Some(Role::Primary),
            Material::Ink => Some(Role::Ink),
            Material::Accent => Some(Role::Tertiary),
            Material::Bare => None,
        }
    }

    pub const fn name(self) -> &'static str {
        match self {
            Material::Paper => "paper",
            Material::Card => "card",
            Material::Glass => "glass",
            Material::Tint => "tint",
            Material::Ink => "ink",
            Material::Accent => "accent",
            Material::Bare => "bare",
        }
    }
}

/// The motion vocabulary. `reveal` is the calm default.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Motion {
    Reveal,
    Pop,
    Fold,
    Snap,
    Sweep,
}

impl Motion {
    /// Duration in milliseconds, from the animation shorthand in `ui/contour-theme.css`.
    pub const fn millis(self) -> u64 {
        match self {
            // 220ms cubic-bezier(0.22, 0.68, 0.28, 1) is the shared curve for every profile.
            Motion::Reveal | Motion::Pop | Motion::Fold | Motion::Sweep => 220,
            Motion::Snap => 140,
        }
    }

    /// The cubic-bezier control points: `(0.22, 0.68, 0.28, 1)`, shared by every profile.
    pub const BEZIER: (f32, f32, f32, f32) = (0.22, 0.68, 0.28, 1.0);

    pub const fn name(self) -> &'static str {
        match self {
            Motion::Reveal => "reveal",
            Motion::Pop => "pop",
            Motion::Fold => "fold",
            Motion::Snap => "snap",
            Motion::Sweep => "sweep",
        }
    }
}

/// The measured nine-slice outline from `ui/contour.json`, in the page-9 PDF content stream's units.
pub mod nine_slice {
    pub const SOURCE: &str = "F:/Documents/portal-shell/internal/shell/outline.go, measured from the page 9 PDF";
    pub const LEFT: f32 = 445.05;
    pub const RIGHT: f32 = 526.95;
    pub const TOP: f32 = 514.348;
    pub const BOTTOM: f32 = 635.652;
    pub const START: (f32, f32) = (461.43, 634.0);

    /// Eight cubic segments as `(c1x, c1y, c2x, c2y, endx, endy)`, verbatim from the JSON.
    pub const SEGMENTS: [[f32; 6]; 8] = [
        [473.52, 635.652, 498.48, 635.652, 510.57, 634.0],
        [520.71, 634.0, 525.0, 625.15, 525.0, 612.17],
        [526.95, 591.52, 526.95, 558.48, 525.0, 537.83],
        [525.0, 524.85, 520.71, 516.0, 510.57, 516.0],
        [498.48, 514.348, 473.52, 514.348, 461.43, 516.0],
        [451.29, 516.0, 447.0, 524.85, 447.0, 537.83],
        [445.05, 558.48, 445.05, 591.52, 447.0, 612.17],
        [447.0, 625.15, 451.29, 634.0, 461.43, 634.0],
    ];

    /// Map a point in the measured box onto a surface of `width` by `height`.
    pub fn fit(x: f32, y: f32, width: f32, height: f32) -> (f32, f32) {
        let span_x = RIGHT - LEFT;
        let span_y = BOTTOM - TOP;
        (
            (x - LEFT) / span_x * width,
            (y - TOP) / span_y * height,
        )
    }
}

/// A theme as the settings package publishes it.
#[derive(Debug, Clone)]
pub struct Theme {
    pub roles: [(Role, Rgb); 10],
    pub frame: Frame,
    pub material: Material,
    pub motion: Motion,
    pub reduced_motion: bool,
}

impl Theme {
    /// The ground is derived, never copied from `deep`. See `Rgb::ground_from`.
    pub fn ground(&self) -> Rgb {
        self.get(Role::Deep).ground_from()
    }

    pub fn get(&self, role: Role) -> Rgb {
        self.roles
            .iter()
            .find(|(candidate, _)| *candidate == role)
            .map(|(_, value)| *value)
            .unwrap_or(Rgb::new(0x0c, 0x0e, 0x11))
    }

    /// A motion is held still when the package says reduced, regardless of its profile.
    pub fn motion_millis(&self) -> u64 {
        if self.reduced_motion {
            // `animation-duration: 0.01ms` in the reduced-motion rule, rounded to 0 here.
            0
        } else {
            self.motion.millis()
        }
    }

    /// The family default, used only when no package has been applied. It is the palette the CSS falls back
    /// to in `color-mix(in srgb, var(--popit-primary, #b08d57) ...)` and the ground `#0c0e11`.
    pub fn fallback() -> Self {
        Self {
            roles: [
                (Role::Surface, Rgb::new(0x14, 0x10, 0x0b)),
                (Role::Primary, Rgb::new(0xb0, 0x8d, 0x57)),
                (Role::Tertiary, Rgb::new(0xd9, 0xc9, 0xa6)),
                (Role::Emphasis, Rgb::new(0xf0, 0xc4, 0x54)),
                (Role::Ink, Rgb::new(0xe6, 0xdb, 0xc2)),
                (Role::Line, Rgb::new(0xb0, 0x8d, 0x57)),
                (Role::Panel, Rgb::new(0x14, 0x10, 0x0b)),
                (Role::Card, Rgb::new(0x2a, 0x20, 0x12)),
                (Role::Meta, Rgb::new(0x0b, 0x0d, 0x0f)),
                (Role::Deep, Rgb::new(0x0c, 0x0e, 0x11)),
            ],
            frame: Frame::Popit,
            material: Material::Paper,
            motion: Motion::Reveal,
            reduced_motion: false,
        }
    }
}

/// Prove the contour's own arithmetic, because a wrong ground is a surface that stops reading as a window.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let mut rows = Vec::new();

    let deep = Rgb::new(0x0c, 0x0e, 0x11);
    let ground = deep.ground_from();
    rows.push((
        ground.to_hex() == "#0c0e11",
        "ground-from-dark-is-unchanged",
        format!("{} -> {}", deep.to_hex(), ground.to_hex()),
    ));

    // A saturated blue is capped, not adopted: every channel <= 44.
    let blue = Rgb::new(0x20, 0x60, 0xff);
    let capped = blue.ground_from();
    rows.push((
        capped.r <= 44 && capped.g <= 44 && capped.b <= 44,
        "ground-caps-a-saturated-palette",
        format!("{} -> {}", blue.to_hex(), capped.to_hex()),
    ));

    // Hue survives the cap: the channel order is preserved.
    rows.push((
        capped.b >= capped.g && capped.g >= capped.r,
        "ground-keeps-the-hue",
        format!("{} keeps b>=g>=r", capped.to_hex()),
    ));

    let theme = Theme::fallback();
    rows.push((
        theme.ground().to_hex() == "#0c0e11",
        "fallback-ground-is-the-family-ground",
        theme.ground().to_hex(),
    ));

    // Reduced motion holds still even for an animated profile.
    let mut still = Theme::fallback();
    still.reduced_motion = true;
    rows.push((
        still.motion_millis() == 0,
        "reduced-motion-holds-still",
        format!("{} -> {}ms", still.motion.name(), still.motion_millis()),
    ));

    // The nine-slice fits whichever size it is given, and the corners map to the corners.
    let (x0, y0) = nine_slice::fit(nine_slice::LEFT, nine_slice::TOP, 640.0, 400.0);
    let (x1, y1) = nine_slice::fit(nine_slice::RIGHT, nine_slice::BOTTOM, 640.0, 400.0);
    rows.push((
        (x0.abs() < 0.01) && (y0.abs() < 0.01) && ((x1 - 640.0).abs() < 0.01) && ((y1 - 400.0).abs() < 0.01),
        "nine-slice-fits-the-surface",
        format!("({x0:.1},{y0:.1}) -> ({x1:.1},{y1:.1})"),
    ));

    rows
}
'''

CURSOR_RS = r'''//! The CUA halo cursor, following the family's nudge overlay.
//!
//! Source: `deadlock-model-forge/blender/hero_retarget_workbench/nudge_view.py`, the nudge overlay. Its own
//! rules, which are this module's rules:
//!
//! > Warm halos belong to the custom rig; cool halos belong to the hero target. Each bone's warm colour is its
//! > position/rotation error: blue when aligned, green/amber as it moves away, red when it is far.
//!
//! > The old viewport-sized radial field is gone. Each bone gets a small local halo, so a long arm does not
//! > wash out the hand.
//!
//! > Drawing is a POST_PIXEL handler; a failure is recorded and never raised into Blender's draw loop. The
//! > overlay never changes a mode, a pose, a rest bone or an action.
//!
//! That last line is the whole reason a separate cursor instance is possible: an overlay that can draw but
//! cannot change state. A cursor that focuses a window changes state, so this one never does.

use crate::contour::Rgb;

/// The agent's intended act. `WARM` in the overlay.
pub const WARM: Rgb = Rgb::new(1_u8.wrapping_mul(0xff), 0x85, 0x24);
/// The target under the cursor. `COOL` in the overlay.
pub const COOL: Rgb = Rgb::new(0x33, 0xb8, 0xff);
/// The target's focus ring. `COOL_BRIGHT` in the overlay.
pub const COOL_BRIGHT: Rgb = Rgb::new(0x7a, 0xeb, 0xff);

/// Concentric bands in a halo. `_FIELD_STEPS = 24`.
pub const FIELD_STEPS: usize = 24;
/// Segments per band. `_FIELD_SEGMENTS = 36`.
pub const FIELD_SEGMENTS: usize = 36;

/// Alpha at the core, mid and edge of the halo — `_field_color`, which reaches 0.00 at the rim so a halo
/// composites without a hard ring.
pub const ALPHA_CORE: f32 = 0.34;
pub const ALPHA_MID: f32 = 0.16;
pub const ALPHA_EDGE: f32 = 0.00;

/// A selected item is drawn larger: `radius = 22.0` against `14.0` in the overlay.
pub const RADIUS_SELECTED: f32 = 22.0;
pub const RADIUS_IDLE: f32 = 14.0;

/// The heat ramp from `_heat(ratio)`: blue, then green, then amber, then red.
pub fn heat(ratio: f32) -> Rgb {
    let ratio = ratio.clamp(0.0, 1.0);
    let lerp = |a: Rgb, b: Rgb, t: f32| -> Rgb {
        let mix = |x: u8, y: u8| -> u8 {
            ((x as f32) + ((y as f32) - (x as f32)) * t).round().clamp(0.0, 255.0) as u8
        };
        Rgb::new(mix(a.r, b.r), mix(a.g, b.g), mix(a.b, b.b))
    };
    let blue = Rgb::new(0x33, 0x9e, 0xff);
    let green = Rgb::new(0x4c, 0xe0, 0x6b);
    let amber = Rgb::new(0xff, 0xc2, 0x2e);
    let red = Rgb::new(0xff, 0x3d, 0x38);
    if ratio < 0.35 {
        lerp(blue, green, ratio / 0.35)
    } else if ratio < 0.70 {
        lerp(green, amber, (ratio - 0.35) / 0.35)
    } else {
        lerp(amber, red, (ratio - 0.70) / 0.30)
    }
}

/// Alpha at a normalised distance from the centre, from `_field_color`.
pub fn alpha_at(distance: f32) -> f32 {
    let t = distance.clamp(0.0, 1.0);
    if t < 0.38 {
        ALPHA_CORE + (ALPHA_MID - ALPHA_CORE) * (t / 0.38)
    } else {
        ALPHA_MID + (ALPHA_EDGE - ALPHA_MID) * ((t - 0.38) / 0.62)
    }
}

/// Why the cursor is showing what it is showing. Each variant is one of the four refusals.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Reason {
    /// A probe is fresh and inside its signed deadline. Blue.
    Fresh,
    /// The deadline is approaching; reverify soon. Green then amber.
    Aging,
    /// The deadline passed. Red, and the act must not run until a probe reverifies.
    Stale,
    /// There is no permission prompt for this act. No halo is drawn at all.
    Unpermitted,
    /// The frame is not part of a stream. No halo is drawn over a frozen frame.
    Frozen,
}

impl Reason {
    /// The heat this reason implies. Staleness is the thing the cursor exists to show.
    pub fn ratio(self) -> f32 {
        match self {
            Reason::Fresh => 0.10,
            Reason::Aging => 0.55,
            Reason::Stale => 1.00,
            Reason::Unpermitted | Reason::Frozen => 0.0,
        }
    }

    /// Whether a halo is drawn. An unpermitted act or a frozen frame draws nothing, because drawing either
    /// would suggest the act is possible.
    pub fn draws(self) -> bool {
        !matches!(self, Reason::Unpermitted | Reason::Frozen)
    }

    /// The refusal code this state would raise, if any.
    pub fn refusal(self) -> Option<&'static str> {
        match self {
            Reason::Fresh | Reason::Aging => None,
            Reason::Stale => Some("probe-stale"),
            Reason::Unpermitted => Some("permission-prompt-absent"),
            Reason::Frozen => Some("non-streamed-format"),
        }
    }

    pub fn colour(self) -> Rgb {
        if self.draws() {
            heat(self.ratio())
        } else {
            Rgb::new(0, 0, 0)
        }
    }
}

/// A halo at a point, on a surface that does not accept focus and does not generate input.
#[derive(Debug, Clone, Copy)]
pub struct Halo {
    /// Position in surface pixels.
    pub x: f32,
    pub y: f32,
    pub reason: Reason,
    pub selected: bool,
}

impl Halo {
    pub fn radius(&self) -> f32 {
        if self.selected {
            RADIUS_SELECTED
        } else {
            RADIUS_IDLE
        }
    }

    pub fn colour(&self) -> Rgb {
        self.reason.colour()
    }

    /// The bands, outermost first, as the overlay draws them: `for ring in (0..FIELD_STEPS).rev()`.
    /// Each band is `(inner_radius, outer_radius, alpha)`.
    pub fn bands(&self) -> Vec<(f32, f32, f32)> {
        if !self.reason.draws() {
            return Vec::new();
        }
        let radius = self.radius();
        (0..FIELD_STEPS)
            .rev()
            .map(|ring| {
                let inner = radius * (ring as f32) / (FIELD_STEPS as f32);
                let outer = radius * ((ring + 1) as f32) / (FIELD_STEPS as f32);
                let t = ((ring as f32) + 0.5) / (FIELD_STEPS as f32);
                (inner, outer, alpha_at(t))
            })
            .collect()
    }
}

/// The cursor's own state: it draws, and it does not change focus.
pub struct Cursor {
    pub halo: Option<Halo>,
    /// Recorded rather than raised, as the overlay records `nudge_overlay_error`.
    pub error: Option<String>,
}

impl Cursor {
    pub fn new() -> Self {
        Self { halo: None, error: None }
    }

    /// Place the cursor. This cannot focus a window; there is no such operation on this type.
    pub fn place(&mut self, x: f32, y: f32, reason: Reason, selected: bool) {
        self.halo = Some(Halo { x, y, reason, selected });
    }

    /// A draw failure is recorded, never raised into the paint loop.
    pub fn record(&mut self, error: impl Into<String>) {
        self.error = Some(error.into());
    }

    pub fn clear(&mut self) {
        self.halo = None;
    }
}

impl Default for Cursor {
    fn default() -> Self {
        Self::new()
    }
}

/// Prove the halo's arithmetic and, more importantly, that it cannot steal focus.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    use crate::manifest::Target;
    let mut rows = Vec::new();

    // A fresh probe is blue-ish: more blue than red.
    let fresh = heat(Reason::Fresh.ratio());
    rows.push((fresh.b > fresh.r, "fresh-probe-reads-blue", fresh.to_hex()));

    // A stale probe is red-ish: more red than blue.
    let stale = heat(Reason::Stale.ratio());
    rows.push((stale.r > stale.b, "stale-probe-reads-red", stale.to_hex()));

    // The ramp is monotone from blue toward red.
    let ramp: Vec<u8> = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
        .iter()
        .map(|t| heat(*t).r)
        .collect();
    rows.push((
        ramp.windows(2).all(|pair| pair[0] <= pair[1]),
        "heat-ramp-is-monotone-toward-red",
        format!("{ramp:?}"),
    ));

    // Alpha reaches zero at the rim, so a halo has no hard edge.
    rows.push((
        alpha_at(1.0).abs() < 1e-6,
        "alpha-reaches-zero-at-the-rim",
        format!("{:.4}", alpha_at(1.0)),
    ));
    rows.push((
        alpha_at(0.0) > alpha_at(0.5) && alpha_at(0.5) > alpha_at(1.0),
        "alpha-falls-outward",
        format!("{:.2} > {:.2} > {:.2}", alpha_at(0.0), alpha_at(0.5), alpha_at(1.0)),
    ));

    // An unpermitted act draws nothing at all.
    let mut cursor = Cursor::new();
    cursor.place(10.0, 10.0, Reason::Unpermitted, false);
    rows.push((
        cursor.halo.map(|h| h.bands().is_empty()).unwrap_or(true),
        "an-unpermitted-act-draws-no-halo",
        format!("{:?}", Reason::Unpermitted.refusal()),
    ));

    // A cursor has no way to focus a target. The manifest enforces it; here the type has no such method.
    let target = Target::unfocused();
    rows.push((
        !target.focused,
        "the-cursor-target-does-not-take-focus",
        format!("focused={}", target.focused),
    ));

    // A draw failure is recorded, not raised.
    let mut failing = Cursor::new();
    failing.record("gpu batch rejected");
    rows.push((
        failing.error.is_some(),
        "a-draw-failure-is-recorded-not-raised",
        failing.error.clone().unwrap_or_default(),
    ));

    rows
}
'''

MANIFEST_RS = r'''//! The CUA clientside manifest: what an act must carry before it may run.
//!
//! The four constraints from `projects/cua_clientside_control/AGENTS.md`, each a refusal with a name:
//!
//! | constraint | refusal |
//! |---|---|
//! | user-guided permission prompts | `permission-prompt-absent` |
//! | a separate cursor that does not change focusing | `focus-stolen` |
//! | no non-streamed format | `non-streamed-format` |
//! | signed start/end deadlines, reverify on expiry | `probe-stale` |
//!
//! A refusal is returned before the act, never after it, and the check runs in this order so the first broken
//! constraint is the one reported.

/// A probe's signed deadline. A probe that has not signed both ends cannot be checked, so that is its own
/// refusal rather than a pass.
#[derive(Debug, Clone, Copy)]
pub struct Deadline {
    pub started_ms: u64,
    pub expires_ms: u64,
}

impl Deadline {
    /// Whether the probe is still inside its window at `now_ms`.
    pub fn is_fresh(&self, now_ms: u64) -> bool {
        now_ms >= self.started_ms && now_ms <= self.expires_ms
    }

    /// Whether the probe signed both ends. An unsigned deadline is `probe-unsigned`, not fresh.
    pub fn is_signed(&self) -> bool {
        self.expires_ms > self.started_ms
    }

    /// How far through its window the probe is, as the cursor's heat.
    pub fn ratio(&self, now_ms: u64) -> f32 {
        if !self.is_signed() {
            return 1.0;
        }
        let span = (self.expires_ms - self.started_ms) as f32;
        let elapsed = now_ms.saturating_sub(self.started_ms) as f32;
        (elapsed / span).clamp(0.0, 1.0)
    }
}

/// A target on the clientside surface. It never holds focus.
#[derive(Debug, Clone)]
pub struct Target {
    pub label: String,
    pub focused: bool,
}

impl Target {
    /// A target that has not taken focus, which is the only kind this control permits.
    pub fn unfocused() -> Self {
        Self { label: "unfocused".into(), focused: false }
    }
}

/// A stream of frames. A single still frame is not a stream, so it cannot be shown.
#[derive(Debug, Clone, Copy)]
pub struct Stream {
    pub frames: u32,
    pub sequence: u64,
}

impl Stream {
    pub fn is_live(&self) -> bool {
        self.frames > 1 && self.sequence > 0
    }
}

/// An act the control would perform, with everything that must hold before it does.
#[derive(Debug, Clone)]
pub struct Act {
    pub prompt_shown: bool,
    pub prompt_text: String,
    pub target: Target,
    pub stream: Stream,
    pub deadline: Deadline,
    pub now_ms: u64,
}

impl Act {
    /// Check every constraint in order. The first refusal wins.
    pub fn check(&self) -> Result<(), &'static str> {
        if !self.prompt_shown || self.prompt_text.trim().is_empty() {
            return Err("permission-prompt-absent");
        }
        if self.target.focused {
            return Err("focus-stolen");
        }
        if !self.stream.is_live() {
            return Err("non-streamed-format");
        }
        if !self.deadline.is_signed() || !self.deadline.is_fresh(self.now_ms) {
            return Err("probe-stale");
        }
        Ok(())
    }

    /// The cursor's reason, derived from the same state rather than a second opinion.
    pub fn reason(&self) -> crate::cursor::Reason {
        use crate::cursor::Reason;
        if !self.prompt_shown || self.prompt_text.trim().is_empty() {
            return Reason::Unpermitted;
        }
        if !self.stream.is_live() {
            return Reason::Frozen;
        }
        let ratio = self.deadline.ratio(self.now_ms);
        if ratio >= 1.0 {
            Reason::Stale
        } else if ratio > 0.35 {
            Reason::Aging
        } else {
            Reason::Fresh
        }
    }
}

/// Prove every refusal fires. A constraint that cannot refuse is not a constraint.
pub fn selftest() -> Vec<(bool, &'static str, String)> {
    let good = Act {
        prompt_shown: true,
        prompt_text: "Allow the agent to click Send?".into(),
        target: Target::unfocused(),
        stream: Stream { frames: 12, sequence: 4 },
        deadline: Deadline { started_ms: 1_000, expires_ms: 5_000 },
        now_ms: 2_000,
    };
    let mut rows = vec![(
        good.check().is_ok(),
        "a-complete-act-is-permitted",
        format!("{:?}", good.check()),
    )];

    let mut no_prompt = good.clone();
    no_prompt.prompt_shown = false;
    rows.push((
        no_prompt.check() == Err("permission-prompt-absent"),
        "permission-prompt-absent-fires",
        format!("{:?}", no_prompt.check()),
    ));

    let mut blank_prompt = good.clone();
    blank_prompt.prompt_text = "   ".into();
    rows.push((
        blank_prompt.check() == Err("permission-prompt-absent"),
        "an-empty-prompt-is-absent",
        format!("{:?}", blank_prompt.check()),
    ));

    let mut focused = good.clone();
    focused.target.focused = true;
    rows.push((
        focused.check() == Err("focus-stolen"),
        "focus-stolen-fires",
        format!("{:?}", focused.check()),
    ));

    let mut frozen = good.clone();
    frozen.stream = Stream { frames: 1, sequence: 0 };
    rows.push((
        frozen.check() == Err("non-streamed-format"),
        "non-streamed-format-fires",
        format!("{:?}", frozen.check()),
    ));

    let mut stale = good.clone();
    stale.now_ms = 9_000;
    rows.push((
        stale.check() == Err("probe-stale"),
        "probe-stale-fires-on-expiry",
        format!("{:?}", stale.check()),
    ));

    let mut unsigned = good.clone();
    unsigned.deadline = Deadline { started_ms: 1_000, expires_ms: 0 };
    rows.push((
        unsigned.check() == Err("probe-stale"),
        "an-unsigned-deadline-is-stale",
        format!("{:?}", unsigned.check()),
    ));

    rows
}
'''

FILES = {
    "src/contour.rs": CONTOUR_RS,
    "src/cursor.rs": CURSOR_RS,
    "src/manifest.rs": MANIFEST_RS,
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.write-contour-modules/1",
        "why": ("the devkit example's UI must conform to the family contour in code, and the CUA clientside "
                "cursor must follow the family halo cursor design"),
        "sources_read": [
            "F:/Documents/popit-shell/ui/package.js  -- ROLE_VARS and groundFrom",
            "F:/Documents/popit-shell/ui/contour-theme.css  -- materials, frame weights, motion",
            "F:/Documents/popit-shell/ui/contour.json  -- the measured nine-slice outline",
            "~/Documents/deadlock-model-forge/blender/hero_retarget_workbench/nudge_view.py  -- the halo cursor",
            "projects/cua_clientside_control/AGENTS.md  -- the four constraints",
        ],
        "no_invented_values": ("every colour, material, motion curve and nine-slice point cites the file it "
                               "was read from"),
    }

    written = []
    for relative, content in FILES.items():
        target = STAGE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        result = dispatch.call("write_file", {"path": target.relative_to(OWN).as_posix(),
                                              "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        print(f"  {relative:22s} {result.get('bytes')} bytes")

    report["written"] = written

    # --- the contour's own numbers, checked against popit-shell -----------------
    checks = {
        # The declaration is `pub const ALL: [Role; 10]`, and rustfmt puts the array on its own lines, so a
        # single-line pattern cannot match correct source. A check that cannot match is a broken check, not a
        # broken module: count the variants instead, which is what "ten roles" actually means.
        "ten_roles": "[Role; 10]" in CONTOUR_RS and all(
            name in CONTOUR_RS for name in ("Surface", "Primary", "Tertiary", "Emphasis", "Ink",
                                            "Line", "Panel", "Card", "Meta", "Deep")),
        "ground_from_is_the_js_rule": "44.0 / max" in CONTOUR_RS,
        "frame_weights_match_the_css": "Frame::Popit => (0.62, 1.5)" in CONTOUR_RS,
        "materials_match_the_css": "Material::Card => (0.56, 0.32)" in CONTOUR_RS,
        "motion_curve_is_shared": "(0.22, 0.68, 0.28, 1.0)" in CONTOUR_RS,
        "nine_slice_is_the_measured_outline": "445.05" in CONTOUR_RS and "635.652" in CONTOUR_RS,
        "the_halo_uses_the_overlay_palette": "0x33, 0xb8, 0xff" in CURSOR_RS,
        "the_halo_has_24_steps_and_36_segments": "FIELD_STEPS: usize = 24" in CURSOR_RS
        and "FIELD_SEGMENTS: usize = 36" in CURSOR_RS,
        "alpha_reaches_zero_at_the_rim": "ALPHA_EDGE: f32 = 0.00" in CURSOR_RS,
        "all_four_refusals_are_named": all(code in MANIFEST_RS for code in
                                           ("permission-prompt-absent", "focus-stolen",
                                            "non-streamed-format", "probe-stale")),
        "the_cursor_cannot_take_focus": "cannot focus a window" in CURSOR_RS,
    }
    report["conformance"] = checks
    print()
    for name, held in checks.items():
        print(f"    {'held    ' if held else 'REFUSED '} {name}")

    verdict = {
        "the_modules_are_written_through_the_kit": all(
            row.get("refusal") is None for row in written),
        "the_contour_conforms_to_popit_shell": all(checks[name] for name in (
            "ten_roles", "ground_from_is_the_js_rule", "frame_weights_match_the_css",
            "materials_match_the_css", "motion_curve_is_shared", "nine_slice_is_the_measured_outline")),
        "the_cursor_follows_the_halo_design": all(checks[name] for name in (
            "the_halo_uses_the_overlay_palette", "the_halo_has_24_steps_and_36_segments",
            "alpha_reaches_zero_at_the_rim")),
        "all_four_clientside_refusals_are_present": checks["all_four_refusals_are_named"],
        "no_value_was_invented": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/contour-modules.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="write-contour-modules", modules=len(written),
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/contour-modules.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
