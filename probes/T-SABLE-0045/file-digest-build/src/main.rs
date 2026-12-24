// file_digest — BLAKE3 of each path given on the command line.
//
// Kept so a claim about a base file carries the digest of the exact bytes it read, rather than a
// remembered value. Prints one row per path: bytes and digest, or a named refusal.

use std::fs;

fn main() {
    let mut bad = 0;
    for path in std::env::args().skip(1) {
        match fs::read(&path) {
            Ok(bytes) => println!("{} {} blake3:{}", path, bytes.len(), blake3::hash(&bytes).to_hex()),
            Err(error) => {
                bad += 1;
                println!("{} REFUSED file-unreadable: {}", path, error);
            }
        }
    }
    std::process::exit(if bad == 0 { 0 } else { 1 });
}