//! Runs the kept probe `probes/first_playable_slice.rs` as an example, so the slice needs no `[[bin]]`
//! entry to be built and run: `cargo run --example first_playable_slice -- <file> <frames>`.
#[path = "../probes/first_playable_slice.rs"]
mod slice;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    std::process::exit(slice::run(args));
}
