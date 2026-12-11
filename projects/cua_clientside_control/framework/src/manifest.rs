//! (adapted for the framework)
//!
//! The CUA clientside manifest: what an act must carry before it may run.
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

/// The halo surface's requested behaviour. Every field must be false: the surface may not take focus, may not
/// receive a click, and may not appear in the taskbar.
#[derive(Debug, Clone, Copy)]
pub struct Halo {
    pub focusable: bool,
    pub clickable: bool,
    pub taskbar: bool,
}

impl Default for Halo {
    fn default() -> Self {
        Self { focusable: false, clickable: false, taskbar: false }
    }
}

impl Halo {
    /// The first forbidden property, or none. The surface's fixed styles are the other half of the refusal.
    pub fn requested(&self) -> Option<&'static str> {
        if self.focusable {
            Some("focusable")
        } else if self.clickable {
            Some("clickable")
        } else if self.taskbar {
            Some("taskbar")
        } else {
            None
        }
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
    pub halo: Halo,
}

impl Act {
    /// Check the constraints a source write carries. A source write produces no frames, so the stream constraint
    /// does not apply; the prompt, the unfocused target and the signed deadline still do, in the same order.
    pub fn check_source(&self) -> Result<(), &'static str> {
        if !self.prompt_shown || self.prompt_text.trim().is_empty() {
            return Err("permission-prompt-absent");
        }
        if self.target.focused {
            return Err("focus-stolen");
        }
        if !self.deadline.is_signed() || !self.deadline.is_fresh(self.now_ms) {
            return Err("probe-stale");
        }
        Ok(())
    }

    /// Check every constraint in order. The first refusal wins.
    pub fn check(&self) -> Result<(), &'static str> {
        self.check_source()?;
        if !self.stream.is_live() {
            return Err("non-streamed-format");
        }
        Ok(())
    }

    /// A halo request that would make the surface focusable, clickable or taskbar-visible is refused. The page
    /// act's fixed styles cannot satisfy such a request, so it is refused before a surface exists.
    pub fn check_halo(&self) -> Result<(), &'static str> {
        if self.halo.requested().is_some() {
            return Err("halo-surface-refused");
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
pub fn selftest() -> Vec<crate::adapt::Row> {
    let good = Act {
        prompt_shown: true,
        prompt_text: "Allow the agent to click Send?".into(),
        target: Target::unfocused(),
        stream: Stream { frames: 12, sequence: 4 },
        deadline: Deadline { started_ms: 1_000, expires_ms: 5_000 },
        now_ms: 2_000,
        halo: Halo::default(),
    };
    let mut rows = vec![require(
        good.check().is_ok(),
        "a-complete-act-is-permitted",
        format!("{:?}", good.check()),
    )];

    let mut no_prompt = good.clone();
    no_prompt.prompt_shown = false;
    rows.push(require(
        no_prompt.check() == Err("permission-prompt-absent"),
        "permission-prompt-absent-fires",
        format!("{:?}", no_prompt.check()),
    ));

    let mut blank_prompt = good.clone();
    blank_prompt.prompt_text = "   ".into();
    rows.push(require(
        blank_prompt.check() == Err("permission-prompt-absent"),
        "an-empty-prompt-is-absent",
        format!("{:?}", blank_prompt.check()),
    ));

    let mut focused = good.clone();
    focused.target.focused = true;
    rows.push(require(
        focused.check() == Err("focus-stolen"),
        "focus-stolen-fires",
        format!("{:?}", focused.check()),
    ));

    let mut frozen = good.clone();
    frozen.stream = Stream { frames: 1, sequence: 0 };
    rows.push(require(
        frozen.check() == Err("non-streamed-format"),
        "non-streamed-format-fires",
        format!("{:?}", frozen.check()),
    ));

    let mut stale = good.clone();
    stale.now_ms = 9_000;
    rows.push(require(
        stale.check() == Err("probe-stale"),
        "probe-stale-fires-on-expiry",
        format!("{:?}", stale.check()),
    ));

    let mut unsigned = good.clone();
    unsigned.deadline = Deadline { started_ms: 1_000, expires_ms: 0 };
    rows.push(require(
        unsigned.check() == Err("probe-stale"),
        "an-unsigned-deadline-is-stale",
        format!("{:?}", unsigned.check()),
    ));

    // A halo request may not make the surface focusable, clickable or taskbar-visible.
    let mut halo = good.clone();
    halo.halo.focusable = true;
    rows.push(require(
        halo.check_halo() == Err("halo-surface-refused"),
        "a-focusable-halo-is-refused",
        format!("{:?}", halo.check_halo()),
    ));
    let mut clickable = good.clone();
    clickable.halo.clickable = true;
    rows.push(require(
        clickable.check_halo() == Err("halo-surface-refused"),
        "a-clickable-halo-is-refused",
        format!("{:?}", clickable.check_halo()),
    ));
    let mut taskbar = good.clone();
    taskbar.halo.taskbar = true;
    rows.push(require(
        taskbar.check_halo() == Err("halo-surface-refused"),
        "a-taskbar-halo-is-refused",
        format!("{:?}", taskbar.check_halo()),
    ));

    // A source write carries no stream, so the stream constraint is not applied to it. The deadline is.
    let mut source = good.clone();
    source.stream = Stream { frames: 0, sequence: 0 };
    rows.push(require(
        source.check_source().is_ok(),
        "a-source-write-needs-no-stream",
        format!("{:?}", source.check_source()),
    ));
    source.now_ms = 9_000;
    rows.push(require(
        source.check_source() == Err("probe-stale"),
        "a-source-write-still-refuses-a-stale-probe",
        format!("{:?}", source.check_source()),
    ));

    rows
}

use crate::adapt::require;
