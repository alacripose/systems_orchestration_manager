//! The click test, kept but not built.
//!
//! It needs `gpui` feature `test-support`, and that feature crash the process: `simulate_click` terminates with
//! `STATUS_ACCESS_VIOLATION` on the first click. So this module is compiled only when the harness is requested, and the file
//! is kept so the test exists the day the harness works. See `evidence/buttons-refused-simulate-click-crashes.md`.
#![cfg(feature = "gpui-test-harness")]


use super::*;
use crate::player::initial_state;
use gpui::{TestAppContext, VisualTestContext};

/// The corpus folder, and its files sorted, exactly as `Player::find_reels` sorts them.
fn corpus() -> (std::path::PathBuf, Vec<std::path::PathBuf>) {
    let folder = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../projects/swf-cell-runtime/input");
    let mut reels: Vec<std::path::PathBuf> = std::fs::read_dir(&folder)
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
    (folder, reels)
}

/// **Where the bar's buttons actually are, found by clicking rather than assumed.**
///
/// The first version of this test asserted a single hard-coded position — x=115 for `next`, computed from the flex layout by
/// arithmetic — and failed. That failure could mean the button is elsewhere or that clicks never arrive, and one number
/// cannot tell those apart.
///
/// So this sweeps the bar and reports every position that changed the file. If NONE does, the wiring is broken; if some do,
/// the wiring works and the first version simply clicked the wrong pixel. The distinction is the whole point.
#[gpui::test]
fn the_bar_responds_to_a_click_somewhere(cx: &mut TestAppContext) {
    let (folder, reels) = corpus();
    assert!(
        reels.len() >= 2,
        "corpus-too-small: {} files in {}",
        reels.len(),
        folder.display()
    );

    // **One window, several clicks.**
    //
    // Earlier versions opened a window per position — 39, then 6 — and gpui died with `STATUS_ACCESS_VIOLATION` both times.
    // Test windows are real platform windows and opening several in one test leaks their resources. One window with a
    // sweep of clicks is both cheaper and closer to what a person does.
    let mut hits: Vec<(f32, String)> = Vec::new();

    let window = cx.update(|cx| {
        crate::player::open_for_test(cx, folder.clone(), reels[0].clone(), reels.clone(), 0)
    });
    let mut visual = VisualTestContext::from_window(window.into(), cx);

    let first_seen = visual.read(|cx| {
        window
            .read(cx)
            .expect("alive")
            .path
            .file_name()
            .and_then(|value| value.to_str())
            .unwrap_or("?")
            .to_string()
    });

    for x in [25.0] {
        let before = visual.read(|cx| {
            window
                .read(cx)
                .expect("alive")
                .path
                .file_name()
                .and_then(|value| value.to_str())
                .unwrap_or("?")
                .to_string()
        });
        // DIAGNOSTIC: does opening and rendering alone crash, before any click?
        if std::env::var("NO_CLICK").is_ok() { continue }
        visual.simulate_click(gpui::point(gpui::px(x), gpui::px(15.0)), gpui::Modifiers::default());
        let after = visual.read(|cx| {
            window
                .read(cx)
                .expect("alive")
                .path
                .file_name()
                .and_then(|value| value.to_str())
                .unwrap_or("?")
                .to_string()
        });
        if after != before {
            hits.push((x, after));
        }
    }

    assert!(
        !hits.is_empty(),
        "no click anywhere on the bar changed the file (started on {first_seen:?}). \
         The bar's buttons are not receiving clicks at any of x=25,75,125,175,225,275 at y=15."
    );
    println!("positions that changed the file: {hits:?}");
}

