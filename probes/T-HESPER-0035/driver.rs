//! Oracle driver for the real voxel-work budget.rs module bytes.
//! Reads a cases file of pipe-separated rows and prints one result row per input.
use std::fs;

#[path = "budget.rs"]
mod budget;

use budget::Budget;
use voxel_model::Refusal;

fn show_refused(label: &str, op: &str, r: &Refusal) {
    println!("row {} refused op {} code {} detail {}", label, op, r.kind().name(), r.detail());
}

fn malformed(label: &str, op: &str, detail: &str) {
    println!("row {} refused op {} code malformed-input detail {}", label, op, detail);
}

fn arg(parts: &[&str], index: usize) -> Result<u64, String> {
    let n = index - 1;
    if index >= parts.len() {
        return Err(format!("missing field arg {}", n));
    }
    let text = parts[index];
    if text.is_empty() {
        return Err(format!("empty field arg {}", n));
    }
    text.parse::<u64>()
        .map_err(|_| format!("bad number arg {}: {}", n, text))
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 2 {
        eprintln!("usage: oracle-budget <cases-file>");
        std::process::exit(2);
    }
    let text = fs::read_to_string(&args[1]).expect("cases file readable");
    for raw in text.split('\n') {
        let line = raw.trim_end_matches('\r');
        if line.is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split('|').collect();
        let label = parts[0];
        let op = if parts.len() > 1 { parts[1] } else { "" };
        if op == "" {
            malformed(label, op, "missing field arg 1");
            continue;
        }
        match op {
            "new" => {
                let ceiling = match arg(&parts, 2) {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                match Budget::new(ceiling as usize) {
                    Err(r) => show_refused(label, op, &r),
                    Ok(b) => println!(
                        "row {} ok op new ceiling {} charged {} free {}",
                        label, b.ceiling(), b.charged(), b.free()
                    ),
                }
            }
            "charge" => {
                let vals = arg(&parts, 2).and_then(|a| arg(&parts, 3).map(|b| (a, b)));
                let (ceiling, amount) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(amount as usize) {
                    Err(r) => show_refused(label, op, &r),
                    Ok(()) => println!(
                        "row {} ok op charge charged {} free {}",
                        label, b.charged(), b.free()
                    ),
                }
            }
            "charge2" => {
                let vals = arg(&parts, 2)
                    .and_then(|a| arg(&parts, 3).map(|b| (a, b)))
                    .and_then(|(a, b)| arg(&parts, 4).map(|c| (a, b, c)));
                let (ceiling, first, second) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(first as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(()) => {}
                }
                match b.charge(second as usize) {
                    Err(r) => show_refused(label, op, &r),
                    Ok(()) => println!(
                        "row {} ok op charge2 charged {} free {}",
                        label, b.charged(), b.free()
                    ),
                }
            }
            "release" => {
                let vals = arg(&parts, 2)
                    .and_then(|a| arg(&parts, 3).map(|b| (a, b)))
                    .and_then(|(a, b)| arg(&parts, 4).map(|c| (a, b, c)));
                let (ceiling, charged, released) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(charged as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(()) => {}
                }
                b.release(released as usize);
                println!("row {} ok op release charged {} free {}", label, b.charged(), b.free());
            }
            "release2" => {
                let vals = arg(&parts, 2)
                    .and_then(|a| arg(&parts, 3).map(|b| (a, b)))
                    .and_then(|(a, b)| arg(&parts, 4).map(|c| (a, b, c)))
                    .and_then(|(a, b, c)| arg(&parts, 5).map(|d| (a, b, c, d)));
                let (ceiling, charged, first, second) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(charged as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(()) => {}
                }
                b.release(first as usize);
                b.release(second as usize);
                println!("row {} ok op release2 charged {} free {}", label, b.charged(), b.free());
            }
            "fits" => {
                let vals = arg(&parts, 2)
                    .and_then(|a| arg(&parts, 3).map(|b| (a, b)))
                    .and_then(|(a, b)| arg(&parts, 4).map(|c| (a, b, c)));
                let (ceiling, charged, probe) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(charged as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(()) => {}
                }
                println!(
                    "row {} ok op fits fits {} free {}",
                    label,
                    b.fits(probe as usize),
                    b.free()
                );
            }
            "fill" => {
                let vals = arg(&parts, 2).and_then(|a| arg(&parts, 3).map(|b| (a, b)));
                let (ceiling, charged) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(charged as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(()) => {}
                }
                println!("row {} ok op fill fill {:?}", label, b.fill());
            }
            "howmany" => {
                let vals = arg(&parts, 2)
                    .and_then(|a| arg(&parts, 3).map(|b| (a, b)))
                    .and_then(|(a, b)| arg(&parts, 4).map(|c| (a, b, c)))
                    .and_then(|(a, b, c)| arg(&parts, 5).map(|d| (a, b, c, d)));
                let (ceiling, charged, each, reserve) = match vals {
                    Ok(v) => v,
                    Err(d) => { malformed(label, op, &d); continue; }
                };
                let mut b = match Budget::new(ceiling as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(v) => v,
                };
                match b.charge(charged as usize) {
                    Err(r) => { show_refused(label, op, &r); continue; }
                    Ok(()) => {}
                }
                println!(
                    "row {} ok op howmany workers {}",
                    label,
                    b.how_many_fit(each as usize, reserve as usize)
                );
            }
            other => malformed(label, op, &format!("unknown op {}", other)),
        }
    }
}
