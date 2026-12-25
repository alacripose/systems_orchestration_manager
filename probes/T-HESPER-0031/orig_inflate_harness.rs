#[path = "/mnt/c/Users/ala/Documents/testport1/src/inflate.rs"]
mod inflate;
#[path = "/mnt/c/Users/ala/Documents/testport1/src/geom.rs"]
mod geom;
#[path = "/mnt/c/Users/ala/Documents/testport1/src/synthetic.rs"]
mod synthetic;

use std::env;
use std::fs;

fn hex(bytes: &[u8]) -> String {
    let digits = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        out.push(digits[(b >> 4) as usize] as char);
        out.push(digits[(b & 15) as usize] as char);
    }
    out
}

fn unhex(text: &str) -> Vec<u8> {
    let bytes = text.as_bytes();
    let mut out = Vec::with_capacity(bytes.len() / 2);
    let mut i = 0;
    while i + 1 < bytes.len() {
        let hi = (bytes[i] as char).to_digit(16).unwrap_or(0) as u8;
        let lo = (bytes[i + 1] as char).to_digit(16).unwrap_or(0) as u8;
        out.push((hi << 4) | lo);
        i += 2;
    }
    out
}

fn wrap(data: &[u8], block: Vec<u8>) -> Vec<u8> {
    let mut out = vec![0x78, 0x01];
    out.extend_from_slice(&block);
    out.extend_from_slice(&inflate::adler32(data).to_be_bytes());
    out
}

fn gen() {
    let sample: &[u8] = b"the cell runtime plays a swf file, not a picture of one";
    let stored = wrap(sample, inflate::encode::stored(sample));
    let fixed = wrap(sample, inflate::encode::fixed_literals(sample));
    let dynamic = wrap(sample, inflate::encode::dynamic_literals(sample));
    let mut corrupt = stored.clone();
    let last = corrupt.len() - 1;
    corrupt[last] ^= 0xFF;
    println!("real-selftest-stored|zlib|1048576|{}", hex(&stored));
    println!("real-selftest-fixed|zlib|1048576|{}", hex(&fixed));
    println!("real-selftest-dynamic|zlib|1048576|{}", hex(&dynamic));
    println!("real-selftest-corrupt-adler|zlib|1048576|{}", hex(&corrupt));
    println!("real-selftest-header-check|zlib|1024|{}", hex(&[0x78, 0x00, 0, 0, 0, 0]));
    let playable_fixed = synthetic::playable_compressed(false);
    let playable_dynamic = synthetic::playable_compressed(true);
    println!("real-synthetic-fixed-cws|zlib|1048576|{}", hex(&playable_fixed[8..]));
    println!("real-synthetic-dynamic-cws|zlib|1048576|{}", hex(&playable_dynamic[8..]));
    let airloader = fs::read("/mnt/c/Users/ala/Documents/testport1/inputs/AirLoader.swf").expect("AirLoader.swf");
    println!("real-airloader-swf|zlib|1048576|{}", hex(&airloader[8..]));
    println!("real-selftest-raw-stored|raw|1048576|{}", hex(&inflate::encode::stored(sample)));
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        eprintln!("usage: harness gen | harness cases.txt");
        std::process::exit(2);
    }
    if args[1] == "gen" {
        gen();
        return;
    }
    let text = fs::read_to_string(&args[1]).expect("cases file");
    for line in text.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split('|').collect();
        if parts.len() != 4 {
            eprintln!("bad case line: {line}");
            std::process::exit(2);
        }
        let label = parts[0];
        let mode = parts[1];
        let limit: usize = parts[2].parse().expect("limit");
        let data = unhex(parts[3]);
        if mode == "zlib" {
            match inflate::zlib(&data, limit) {
                Ok(out) => println!("row {} ok mode zlib outlen {} outhex {}", label, out.len(), hex(&out)),
                Err(code) => println!("row {} refused mode zlib error {}", label, code),
            }
        } else if mode == "raw" {
            match inflate::inflate_raw(&data, limit) {
                Ok((out, consumed)) => println!(
                    "row {} ok mode raw outlen {} consumed {} outhex {}",
                    label,
                    out.len(),
                    consumed,
                    hex(&out)
                ),
                Err(code) => println!("row {} refused mode raw error {}", label, code),
            }
        } else {
            eprintln!("bad mode: {mode}");
            std::process::exit(2);
        }
    }
}
