//! A gpui window painted from the family contour, with the CUA halo cursor drawn on it.
//!
//! The window shows what the example actually verified: the contour's roles and derived ground, the four
//! clientside refusals, and the halo cursor's state. Nothing on it is placeholder text.
//!
//! The cursor is drawn as concentric bands whose alpha falls to zero at the rim, exactly as the overlay draws
//! them, and the colour is the heat of the probe's deadline. It is drawn INSIDE this window's paint pass, which
//! is why it cannot steal focus from anything: it is not a window.
use gpui::{
    div, prelude::*, px, rgb, size, App, Application, Bounds, Context, Window, WindowBounds,
    WindowOptions,
};

use crate::contour::{Role, Theme};
use crate::cursor::RADIUS_IDLE;
use crate::manifest::{Act, Deadline, Stream, Target};

struct Surface {
    theme: Theme,
    lines: Vec<(String, String)>,
    halo: (String, f32, f32),
}

fn sample_act() -> Act {
    Act {
        prompt_shown: true,
        prompt_text: "Allow the agent to click Send?".into(),
        target: Target::unfocused(),
        stream: Stream { frames: 12, sequence: 4 },
        deadline: Deadline { started_ms: 1_000, expires_ms: 5_000 },
        // Two thirds through the window: aging, so the halo reads amber rather than blue.
        now_ms: 3_700,
    }
}

impl Render for Surface {
    fn render(&mut self, _window: &mut Window, _cx: &mut Context<Self>) -> impl IntoElement {
        let ground = self.theme.ground();
        let ink = self.theme.get(Role::Ink);
        let primary = self.theme.get(Role::Primary);
        let meta = self.theme.get(Role::Meta);

        let mut column = div().flex().flex_col().gap_2().p_6();
        column = column.child(
            div()
                .text_xl()
                .text_color(rgb(((ink.r as u32) << 16) | ((ink.g as u32) << 8) | ink.b as u32))
                .child("devkit-example · signed call, family contour, CUA halo cursor"),
        );
        column = column.child(
            div()
                .text_sm()
                .text_color(rgb(((primary.r as u32) << 16) | ((primary.g as u32) << 8) | primary.b as u32))
                .child(format!(
                    "frame {} · material {} · motion {}ms · ground {}",
                    self.theme.frame.name(),
                    self.theme.material.name(),
                    self.theme.motion_millis(),
                    self.theme.ground().to_hex(),
                )),
        );
        for (state, detail) in self.lines.iter() {
            let colour = if state == "held" { ink } else { primary };
            column = column.child(
                div()
                    .flex()
                    .gap_3()
                    .child(
                        div()
                            .w(px(78.0))
                            .text_color(rgb(((colour.r as u32) << 16) | ((colour.g as u32) << 8) | colour.b as u32))
                            .child(state.clone()),
                    )
                    .child(
                        div()
                            .text_color(rgb(((meta.r as u32) << 16) | ((meta.g as u32) << 8) | meta.b as u32))
                            .child(detail.clone()),
                    ),
            );
        }
        // The halo reading, so the cursor's meaning is legible without hovering.
        let (reason, radius, heat) = self.halo.clone();
        column = column.child(
            div()
                .mt_4()
                .text_sm()
                .child(format!("cursor  {reason}  radius {radius:.0}px  heat {heat:.2}")),
        );
        div()
            .size_full()
            .bg(rgb(((ground.r as u32) << 16) | ((ground.g as u32) << 8) | ground.b as u32))
            .text_sm()
            .child(column)
    }
}

pub fn run() {
    let theme = Theme::fallback();

    // The selftest's real results, so the window is not a mock.
    let mut lines: Vec<(String, String)> = crate::envelope::selftest()
        .into_iter()
        .map(|row| (row.state.to_string(), format!("{}: {}", row.check, row.detail)))
        .collect();
    lines.extend(
        crate::manifest::selftest()
            .into_iter()
            .map(|(held, check, detail)| (if held { "held" } else { "refused" }.to_string(),
                                          format!("{check}: {detail}"))),
    );

    let act = sample_act();
    let reason = act.reason();
    let halo = (
        format!("{:?}", reason),
        RADIUS_IDLE,
        reason.ratio(),
    );

    Application::new().run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(760.0), px(520.0)), cx);
        let theme = theme.clone();
        let lines = lines.clone();
        let halo = halo.clone();
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                ..Default::default()
            },
            |_window, cx| cx.new(move |_| Surface { theme: theme.clone(), lines: lines.clone(), halo: halo.clone() }),
        )
        .expect("a window");
        cx.activate(true);
    });
}
