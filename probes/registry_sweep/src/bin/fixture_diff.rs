// Scratch mode: compare two fixture blocks and report the block bytes and a line diff.
// Usage: fixture_diff <file-a> <file-b>
use std::fs;

fn block(text: &str) -> Option<(String, usize)> {
    let begin = "**family-permanent-fixture:begin**";
    let end = "**family-permanent-fixture:end**";
    let start = text.find(begin)?;
    let stop = text.find(end)? + end.len();
    Some((text[start..stop].to_string(), start))
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.len() != 2 {
        eprintln!("usage: fixture_diff <file-a> <file-b>");
        std::process::exit(2);
    }
    let a = fs::read_to_string(&args[0]).unwrap().replace("\r\n", "\n");
    let b = fs::read_to_string(&args[1]).unwrap().replace("\r\n", "\n");
    let (a_block, a_at) = block(&a).expect("no block in a");
    let (b_block, b_at) = block(&b).expect("no block in b");
    println!("A {} block {} bytes at {}", args[0], a_block.len(), a_at);
    println!("B {} block {} bytes at {}", args[1], b_block.len(), b_at);
    println!("A computed {}", digest(&a_block));
    println!("B computed {}", digest(&b_block));
    let a_bytes = a_block.as_bytes();
    let b_bytes = b_block.as_bytes();
    let mut prefix = 0usize;
    while prefix < a_bytes.len() && prefix < b_bytes.len() && a_bytes[prefix] == b_bytes[prefix] {
        prefix += 1;
    }
    let mut suffix = 0usize;
    while suffix < a_bytes.len() - prefix
        && suffix < b_bytes.len() - prefix
        && a_bytes[a_bytes.len() - 1 - suffix] == b_bytes[b_bytes.len() - 1 - suffix]
    {
        suffix += 1;
    }
    println!("common prefix {prefix} bytes, common suffix {suffix} bytes");
    println!("A middle ({} bytes):", a_bytes.len() - prefix - suffix);
    println!("{}", String::from_utf8_lossy(&a_bytes[prefix..a_bytes.len() - suffix]).chars().take(2500).collect::<String>());
    println!("B middle ({} bytes):", b_bytes.len() - prefix - suffix);
    println!("{}", String::from_utf8_lossy(&b_bytes[prefix..b_bytes.len() - suffix]).chars().take(2500).collect::<String>());
    let a_line_at = a_block[..prefix].lines().count();
    println!("A difference begins at block line {a_line_at}");

    let a_set: std::collections::HashSet<&str> = a_block.lines().collect();
    let b_set: std::collections::HashSet<&str> = b_block.lines().collect();
    let only_b: Vec<&str> = b_block
        .lines()
        .filter(|line| !line.trim().is_empty() && !a_set.contains(line))
        .collect();
    let only_a: Vec<&str> = a_block
        .lines()
        .filter(|line| !line.trim().is_empty() && !b_set.contains(line))
        .collect();
    println!("--- non-empty lines only in A: {}", only_a.len());
    for line in &only_a {
        println!("A: {}", line.chars().take(400).collect::<String>());
    }
    println!("--- non-empty lines only in B: {}", only_b.len());
    for line in &only_b {
        println!("B: {}", line.chars().take(400).collect::<String>());
    }
}

fn digest(block: &str) -> String {
    let line = block
        .lines()
        .find(|line| line.starts_with("**Header digest:**"))
        .unwrap_or("");
    let without = block.replace(line, "**Header digest:**");
    format!("blake3:{}", blake3::hash(without.as_bytes()).to_hex())
}
