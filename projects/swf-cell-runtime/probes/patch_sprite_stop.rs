//! Patch probe: a sprite's `stop` holds the sprite, not the movie.
//!
//! Measured on swf2: 77 scripted sprites, and playback stopped after its first frame with
//! `held (the movie stopped itself)` before anything but the background was painted. The lane returned
//! `StopMovie` for its own `Timeline::Stop`, so one loader sprite stopping itself took the whole movie
//! down. Flash's `stop()` stops the clip it runs in; only `_root.stop()` or `stopAll` reaches the
//! movie, and neither is modelled, so the decision stays in the lane and the movie keeps playing.

use std::fs;

fn main() {
    let root = std::env::args().nth(1).unwrap_or_else(|| ".".to_string());
    let path = format!("{root}/src/stage_live.rs");
    let mut text = fs::read_to_string(&path).expect("stage_live.rs unreadable");
    let from = concat!(
        "                script::Timeline::Stop => {\n",
        "                    self.playing = false;\n",
        "                    // The sprite speaks to the movie. A loader stopping IS the movie stopping.\n",
        "                    return LaneDecision::StopMovie;\n",
    );
    let to = concat!(
        "                script::Timeline::Stop => {\n",
        "                    self.playing = false;\n",
        "                    // A `stop` in a sprite holds the SPRITE, and the movie keeps playing. Measured on\n",
        "                    // swf2: 77 scripted sprites and one of them stopped itself on frame 0, which took\n",
        "                    // the movie down before it painted anything but the background. Flash's `stop()`\n",
        "                    // stops the clip it runs in; only `_root.stop()` or `stopAll` reaches the movie,\n",
        "                    // and neither is modelled yet, so the decision stays in its lane.\n",
        "                    return LaneDecision::Nothing;\n",
    );
    assert_eq!(text.matches(from).count(), 1, "lane stop anchor");
    text = text.replace(from, to);
    fs::write(&path, &text).expect("stage_live.rs unwritable");
    println!("stage_live.rs {} bytes: a sprite's stop stays in its lane", text.len());
}
