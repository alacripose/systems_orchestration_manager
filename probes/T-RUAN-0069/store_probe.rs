use chromium_storage_indexeddb::{read_dir, IdbKey, RecordValue};
fn hex(data: &[u8]) -> String { data.iter().map(|b| format!("{:02x}", b)).collect::<Vec<String>>().join(" ") }
fn ascii(data: &[u8]) -> String { data.iter().map(|b| if *b >= 32 && *b < 127 { *b as char } else { 46 as char }).collect::<String>() }
fn main() {
    let dir = std::env::args().nth(1).expect("store dir");
    let raw_records = leveldb_core::read_dir(std::path::Path::new(&dir)).expect("raw");
    let wanted = ["run:13add54f", "runs:d58ab9b6", "run:db68ced6", "run:39dabbb4", "run:304e28ae", "run:090014b9"];
    for rec in &raw_records {
        let key = ascii(&rec.key);
        if wanted.iter().any(|w| key.contains(w)) {
            let value = &rec.value;
            println!("RAWKEY {} value_len={} head=[{}] ascii=[{}]", key.chars().take(90).collect::<String>(), value.len(), hex(&value[..value.len().min(32)]), ascii(&value[..value.len().min(32)]));
        }
    }
    let records = read_dir(std::path::Path::new(&dir)).expect("read");
    for rec in &records {
        let ks = match &rec.key { IdbKey::String(s) => s.clone(), other => format!("{:?}", other) };
        if ["39dabbb4", "db68ced6", "13add54f", "304e28ae", "090014b9"].iter().any(|n| ks.contains(n)) {
            if let RecordValue::Undecoded { raw, error } = &rec.value {
                println!("DECODED_KEY {} UNDECODED {} raw_len={}", ks, error, raw.len());
                if ks.contains("39dabbb4") && raw.len() > 17840 {
                    let a = 17760usize;
                    let b = (a + 96).min(raw.len());
                    println!("AROUND [{}-{}] hex=[{}] ascii=[{}]", a, b, hex(&raw[a..b]), ascii(&raw[a..b]));
                }
            } else {
                println!("DECODED_KEY {} OK", ks);
            }
        }
    }
}
