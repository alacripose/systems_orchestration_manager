// Scratch: the LF-normalised convention the Python fix probes use.
use std::fs;

fn main() {
    let bytes = fs::read("F:/Documents/systems_orchestration_manager/AGENTS.md").unwrap();
    let text = String::from_utf8_lossy(&bytes).replace("\r\n", "\n");
    let begin = "**family-permanent-fixture:begin**";
    let end = "**family-permanent-fixture:end**";
    let start = text.find(begin).unwrap();
    let stop = text.find(end).unwrap() + end.len();
    let block = &text[start..stop];
    let line = block
        .lines()
        .find(|line| line.starts_with("**Header digest:**"))
        .unwrap()
        .to_string();
    let stated = line.split('`').nth(1).unwrap_or("").to_string();
    println!("stated: {stated}");
    let without = block.replace(&line, "**Header digest:**");
    println!("lf-normalised without line: blake3:{}", blake3::hash(without.as_bytes()).to_hex());
    let whole = blake3::hash(block.as_bytes()).to_hex();
    println!("lf-normalised whole block: blake3:{whole}");
    let crlf = String::from_utf8_lossy(&bytes).to_string();
    let b2 = &crlf[crlf.find(begin).unwrap()..crlf.find(end).unwrap() + end.len()];
    let without2 = b2.replace(&line.replace('\n', "\r\n"), "**Header digest:**");
    println!("crlf without line (eol kept): blake3:{}", blake3::hash(without2.as_bytes()).to_hex());
}
