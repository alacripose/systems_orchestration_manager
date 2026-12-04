fn main() {
    let p = std::env::args().nth(1).unwrap();
    let b = std::fs::read(&p).unwrap();
    let m = swf_cell_runtime::swf::open(&b).unwrap();
    println!("frames {}", m.frames.len());
    for i in [0usize,1,2,10,87,174,175,216] {
        if let Some(f) = m.frames.get(i) {
            let chars: Vec<String> = f.placements.values().map(|pl| format!("{:?}", pl.character)).collect();
            println!("frame {:>3}: {} placement(s) {:?}", i, f.placements.len(), chars);
        }
    }
    // how many DISTINCT characters are placed across the whole movie?
    let mut set = std::collections::BTreeSet::new();
    for f in &m.frames { for pl in f.placements.values() { set.insert(format!("{:?}", pl.character)); } }
    println!("distinct placed characters across all frames: {}", set.len());
    for c in set.iter().take(6) { println!("  {}", c); }
}