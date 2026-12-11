// Scratch: which header-digest convention does the office AGENTS.md use?
use std::fs;

fn find(haystack: &[u8], needle: &[u8]) -> Option<usize> {
    haystack.windows(needle.len()).position(|window| window == needle)
}

fn main() {
    let bytes = fs::read("F:/Documents/systems_orchestration_manager/AGENTS.md").unwrap();
    let begin = b"**family-permanent-fixture:begin**";
    let end = b"**family-permanent-fixture:end**";
    let start = find(&bytes, begin).unwrap();
    let stop = find(&bytes[start..], end).unwrap() + start + end.len();
    let block = &bytes[start..stop];
    let marker = b"**Header digest:**";
    let at = find(block, marker).unwrap();
    let line_end = block[at..].iter().position(|b| *b == b'\n').map(|o| at + o + 1).unwrap_or(block.len());
    let line = String::from_utf8_lossy(&block[at..line_end]).to_string();
    println!("stated line: {:?}", line);
    let stated = line.split('`').nth(1).unwrap_or("").to_string();
    println!("stated: {stated}");

    let mut v1 = Vec::new();
    v1.extend_from_slice(&block[..at]);
    v1.extend_from_slice(&block[line_end..]);
    println!("v1 remove line+newline: blake3:{}", blake3::hash(&v1).to_hex());

    let mut v2 = Vec::new();
    v2.extend_from_slice(&block[..at]);
    v2.extend_from_slice(marker);
    v2.extend_from_slice(&block[line_end..]);
    println!("v2 marker no newline: blake3:{}", blake3::hash(&v2).to_hex());

    let mut v3 = Vec::new();
    v3.extend_from_slice(&block[..at]);
    v3.extend_from_slice(b"**Header digest:** `blake3:recomputed`");
    v3.extend_from_slice(&block[line_end - 1..]);
    println!("v3 recomputed marker: blake3:{}", blake3::hash(&v3).to_hex());

    let mut v4 = Vec::new();
    v4.extend_from_slice(&block[..at]);
    v4.extend_from_slice(marker);
    v4.extend_from_slice(&block[line_end - 1..]);
    println!("v4 marker keep eol: blake3:{}", blake3::hash(&v4).to_hex());

    let replaced = String::from_utf8_lossy(block)
        .replace(&format!("**Header digest:** `{stated}`"), "**Header digest:** `blake3:recomputed`");
    println!("v5 agents.rs style: blake3:{}", blake3::hash(replaced.as_bytes()).to_hex());
    println!("block bytes: {}", block.len());
}
