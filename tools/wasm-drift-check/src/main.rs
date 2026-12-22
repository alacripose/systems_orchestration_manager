use std::fs;
use std::path::Path;
use std::process::ExitCode;

fn sha1(data: &[u8]) -> [u8; 20] {
    let mut h: [u32; 5] = [0x6745_2301, 0xEFCD_AB89, 0x98BA_DCFE, 0x1032_5476, 0xC3D2_E1F0];
    let bit_len = (data.len() as u64).wrapping_mul(8);
    let mut msg = Vec::with_capacity(data.len() + 72);
    msg.extend_from_slice(data);
    msg.push(0x80);
    while msg.len() % 64 != 56 {
        msg.push(0);
    }
    msg.extend_from_slice(&bit_len.to_be_bytes());
    for chunk in msg.chunks(64) {
        let mut w = [0u32; 80];
        for i in 0..16 {
            w[i] = u32::from_be_bytes([chunk[4 * i], chunk[4 * i + 1], chunk[4 * i + 2], chunk[4 * i + 3]]);
        }
        for i in 16..80 {
            w[i] = (w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16]).rotate_left(1);
        }
        let mut a = h[0];
        let mut b = h[1];
        let mut c = h[2];
        let mut d = h[3];
        let mut e = h[4];
        for i in 0..80 {
            let (f, k) = if i < 20 {
                ((b & c) | ((!b) & d), 0x5A82_7999u32)
            } else if i < 40 {
                (b ^ c ^ d, 0x6ED9_EBA1u32)
            } else if i < 60 {
                ((b & c) | (b & d) | (c & d), 0x8F1B_BCDCu32)
            } else {
                (b ^ c ^ d, 0xCA62_C1D6u32)
            };
            let temp = a
                .rotate_left(5)
                .wrapping_add(f)
                .wrapping_add(e)
                .wrapping_add(k)
                .wrapping_add(w[i]);
            e = d;
            d = c;
            c = b.rotate_left(30);
            b = a;
            a = temp;
        }
        h[0] = h[0].wrapping_add(a);
        h[1] = h[1].wrapping_add(b);
        h[2] = h[2].wrapping_add(c);
        h[3] = h[3].wrapping_add(d);
        h[4] = h[4].wrapping_add(e);
    }
    let mut out = [0u8; 20];
    for (i, word) in h.iter().enumerate() {
        out[4 * i..4 * i + 4].copy_from_slice(&word.to_be_bytes());
    }
    out
}

fn hex(bytes: &[u8]) -> String {
    let mut out = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        out.push_str(&format!("{:02x}", byte));
    }
    out
}

fn blob_id(bytes: &[u8]) -> String {
    let mut payload = format!("blob {}\0", bytes.len()).into_bytes();
    payload.extend_from_slice(bytes);
    hex(&sha1(&payload))
}

fn recorded(record: &str, label: &str) -> Option<String> {
    for line in record.lines() {
        let lowered = line.to_lowercase();
        if lowered.contains(label) {
            let start = line.find('`')? + 1;
            let rest = &line[start..];
            let end = rest.find('`')?;
            return Some(rest[..end].trim().to_string());
        }
    }
    None
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let wasm = args.get(0).cloned().unwrap_or_else(|| "public/civilians_core.wasm".to_string());
    let record_path = args
        .get(1)
        .cloned()
        .unwrap_or_else(|| "probes/T-MIRA-0003/wasm-drift-record.md".to_string());
    let bytes = match fs::read(Path::new(&wasm)) {
        Ok(bytes) => bytes,
        Err(error) => {
            println!("wasm-drift: FAIL");
            println!("file: {}", wasm);
            println!("error: cannot read wasm file: {}", error);
            return ExitCode::from(2);
        }
    };
    let record = match fs::read_to_string(Path::new(&record_path)) {
        Ok(text) => text,
        Err(error) => {
            println!("wasm-drift: FAIL");
            println!("file: {}", wasm);
            println!("error: cannot read record {}: {}", record_path, error);
            return ExitCode::from(2);
        }
    };
    let Some(recorded_id) = recorded(&record, "recorded blob id") else {
        println!("wasm-drift: FAIL");
        println!("file: {}", wasm);
        println!("error: record {} has no recorded blob id", record_path);
        return ExitCode::from(2);
    };
    let Some(recorded_size_text) = recorded(&record, "recorded size") else {
        println!("wasm-drift: FAIL");
        println!("file: {}", wasm);
        println!("error: record {} has no recorded size", record_path);
        return ExitCode::from(2);
    };
    let recorded_size: u64 = match recorded_size_text.replace(',', "").parse() {
        Ok(value) => value,
        Err(_) => {
            println!("wasm-drift: FAIL");
            println!("file: {}", wasm);
            println!("error: recorded size is not a number: {}", recorded_size_text);
            return ExitCode::from(2);
        }
    };
    let size = bytes.len() as u64;
    let file_id = blob_id(&bytes);
    println!("wasm-drift-check");
    println!("file: {}", wasm);
    println!("file size: {} bytes", size);
    println!("file blob id: {}", file_id);
    println!("recorded blob id: {}", recorded_id);
    println!("recorded size: {} bytes", recorded_size);
    if file_id == recorded_id && size == recorded_size {
        println!(
            "wasm-drift: PASS (file blob id {} and size {} bytes match recorded blob id {} and recorded size {} bytes)",
            file_id, size, recorded_id, recorded_size
        );
        ExitCode::SUCCESS
    } else {
        println!(
            "wasm-drift: FAIL (file blob id {} and size {} bytes do not match recorded blob id {} and recorded size {} bytes)",
            file_id, size, recorded_id, recorded_size
        );
        ExitCode::from(1)
    }
}
